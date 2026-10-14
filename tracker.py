import os
import json
import datetime

import requests

ROBLOX_ID = 9119008945
DISCORD_USER_ID = "845540756529348619"

ROBLOX_URL = "https://presence.roblox.com/v1/presence/users"
DISCORD_API = "https://discord.com/api/v10"
STATUS_FILE = "zyro_status.json"


def get_roblox_status():
    """Return 'online' or 'offline', or None if the check fails."""
    try:
        resp = requests.post(
            ROBLOX_URL,
            json={"userIds": [ROBLOX_ID]},
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        presence = data["userPresences"][0]["userPresenceType"]
        return "online" if presence >= 1 else "offline"
    except Exception as e:
        print(f"ERROR checking Roblox status: {e}")
        return None


def load_state():
    if not os.path.exists(STATUS_FILE):
        return None
    try:
        with open(STATUS_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def save_state(state):
    with open(STATUS_FILE, "w") as f:
        json.dump(state, f)


def send_dm(content):
    """Send a DM to the user. Returns True on success, False on failure."""
    token = os.environ.get("discord")
    if not token:
        print("WARNING: DISCORD secret not set - skipping DM.")
        return False
    headers = {
        "Authorization": f"Bot {token}",
        "Content-Type": "application/json",
    }
    try:
        dm = requests.post(
            f"{DISCORD_API}/users/@me/channels",
            headers=headers,
            json={"recipient_id": DISCORD_USER_ID},
            timeout=20,
        )
        dm.raise_for_status()
        channel_id = dm.json()["id"]

        msg = requests.post(
            f"{DISCORD_API}/channels/{channel_id}/messages",
            headers=headers,
            json={"content": content},
            timeout=20,
        )
        msg.raise_for_status()
        return True
    except Exception as e:
        print(f"ERROR sending DM: {e}")
        return False


def format_duration(seconds):
    seconds = max(0, int(seconds))
    if seconds < 60:
        return f"{seconds}s"
    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m" if sec == 0 else f"{minutes}m {sec}s"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}h" if minutes == 0 else f"{hours}h {minutes}m"
    days, hours = divmod(hours, 24)
    return f"{days}d" if hours == 0 else f"{days}d {hours}h"


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    current_status = get_roblox_status()
    if current_status is None:
        print("Roblox check failed - skipping this run.")
        return
    print(f"Current status: {current_status}")

    state = load_state() or {}
    previous_status = state.get("status")
    online_since = state.get("online_since")

    print(f"Previous status: {previous_status}")

    # First ever check: just save state, no DM.
    if previous_status is None:
        print("First run - saving state without DM.")
        save_state({"status": current_status})
        return

    # No transition: nothing to report.
    if previous_status == current_status:
        print("Status unchanged - no DM.")
        return

    # Status changed: send exactly one DM.
    print("STATUS CHANGED!")

    if current_status == "online":
        message = "\U0001f7e2 Zyro is online!"
        new_state = {"status": "online", "online_since": now_iso()}
    else:
        duration = ""
        if online_since:
            try:
                start = datetime.datetime.fromisoformat(online_since)
                if start.tzinfo is None:
                    start = start.replace(tzinfo=datetime.timezone.utc)
                elapsed = (
                    datetime.datetime.now(datetime.timezone.utc) - start
                ).total_seconds()
                duration = f" Online for {format_duration(elapsed)}."
            except (ValueError, TypeError):
                pass
        message = f"\U0001f534 Zyro is offline.{duration}"
        new_state = {"status": "offline"}

    if send_dm(message):
        save_state(new_state)
        print(f"Sent: {message}")
    else:
        # State NOT saved so the same transition retries on the next run.
        print("DM send failed - state NOT saved, will retry next run.")


if __name__ == "__main__":
    main()

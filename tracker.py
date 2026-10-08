import os
import requests

ROBLOX_ID = 9119008945
DISCORD_USER_ID = "845540756529348619"

DISCORD_TOKEN = os.environ["DISCORD"]
ROBLOX_URL = "https://presence.roblox.com/v1/presence/users"
DISCORD_API = "https://discord.com/api/v10"
STATUS_FILE = "zyro_status.txt"

def get_roblox_status():
    params = {"userIds": ROBLOX_ID}
    resp = requests.get(ROBLOX_URL, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    presence = data["userPresences"][0]["userPresenceType"]
    return "online" if presence >= 1 else "offline"

current_status = get_roblox_status()
message = "🟢 Zyro is online!" if current_status == "online" else "🔴 Zyro is offline!"
print(f"Current status: {current_status}")

previous_status = None
if os.path.exists(STATUS_FILE):
    with open(STATUS_FILE, "r") as f:
        previous_status = f.read().strip()

print(f"Previous status: {previous_status}")

if previous_status is None:
    print("First run — saving status without DM.")
elif previous_status != current_status:
    print("STATUS CHANGED!")
    headers = {
        "Authorization": f"Bot {DISCORD_TOKEN}",
        "Content-Type": "application/json"
    }
    # Create DM channel
    dm = requests.post(
        f"{DISCORD_API}/users/@me/channels",
        headers=headers,
        json={"recipient_id": DISCORD_USER_ID},
        timeout=20
    )
    dm.raise_for_status()
    channel_id = dm.json()["id"]

    # Send DM
    msg = requests.post(
        f"{DISCORD_API}/channels/{channel_id}/messages",
        headers=headers,
        json={"content": message},
        timeout=20
    )
    msg.raise_for_status()
    print(f"✅ Sent: {message}")
else:
    print("Status unchanged — no DM.")

with open(STATUS_FILE, "w") as f:
    f.write(current_status)

print(f"Saved status: {current_status}")

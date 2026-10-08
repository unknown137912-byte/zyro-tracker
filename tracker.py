import os
import requests

ROBLOX_ID = 9119008945
DISCORD_USER_ID = "845540756529348619"

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]

ROBLOX_URL = "https://presence.roblox.com/v1/presence/users"
DISCORD_API = "https://discord.com/api/v10"

# Get Zyro's Roblox status
response = requests.post(
    ROBLOX_URL,
    json={"userIds": [ROBLOX_ID]},
    timeout=20
)
response.raise_for_status()

presence = response.json()["userPresences"][0]["userPresenceType"]

status = "Online" if presence >= 1 else "Offline"

print("Zyro:", status)

# Get previous status from GitHub Actions cache file
state_file = "last_status.txt"

try:
    with open(state_file, "r") as f:
        old_status = f.read().strip()
except FileNotFoundError:
    old_status = ""

# Only notify when the status changes.
if old_status and old_status != status:

    headers = {
        "Authorization": f"Bot {DISCORD_TOKEN}",
        "Content-Type": "application/json"
    }

    # Create/open DM channel
    dm = requests.post(
        f"{DISCORD_API}/users/@me/channels",
        headers=headers,
        json={"recipient_id": DISCORD_USER_ID},
        timeout=20
    )
    dm.raise_for_status()

    channel_id = dm.json()["id"]

    message = (
        "🟢 Zyro is online"
        if status == "Online"
        else "🔴 Zyro is offline"
    )

    # Send DM
    msg = requests.post(
        f"{DISCORD_API}/channels/{channel_id}/messages",
        headers=headers,
        json={"content": message},
        timeout=20
    )
    msg.raise_for_status()

    print("Discord DM sent:", message)

# Save current status
with open(state_file, "w") as f:
    f.write(status)

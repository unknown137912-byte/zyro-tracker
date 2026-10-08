import os
import requests

# Roblox user
ROBLOX_ID = 9119008945

# Your Discord user ID
DISCORD_USER_ID = "845540756529348619"

# This comes from the DISCORD secret in zyro.yml
DISCORD_TOKEN = os.environ.get("DISCORD")

if not DISCORD_TOKEN:
    raise RuntimeError("DISCORD secret was not provided by GitHub Actions.")

ROBLOX_URL = "https://presence.roblox.com/v1/presence/users"
DISCORD_API = "https://discord.com/api/v10"

# Check Zyro
response = requests.post(
    ROBLOX_URL,
    json={"userIds": [ROBLOX_ID]},
    timeout=20
)

response.raise_for_status()

data = response.json()
presence = data["userPresences"][0]["userPresenceType"]

status = "Online" if presence >= 1 else "Offline"

print(f"Zyro is: {status}")

# Previous status
try:
    with open("last_status.txt", "r") as f:
        old_status = f.read().strip()
except FileNotFoundError:
    old_status = ""

print(f"Previous status: {old_status or 'None'}")

# Send DM only when status changes
if old_status and old_status != status:

    headers = {
        "Authorization": f"Bot {DISCORD_TOKEN}",
        "Content-Type": "application/json"
    }

    # Create DM
    dm = requests.post(
        f"{DISCORD_API}/users/@me/channels",
        headers=headers,
        json={"recipient_id": DISCORD_USER_ID},
        timeout=20
    )

    print(f"Discord DM channel: {dm.status_code}")
    dm.raise_for_status()

    channel_id = dm.json()["id"]

    # Message
    if status == "Online":
        message = "🟢 Zyro is online!"
    else:
        message = "🔴 Zyro is offline!"

    msg = requests.post(
        f"{DISCORD_API}/channels/{channel_id}/messages",
        headers=headers,
        json={"content": message},
        timeout=20
    )

    print(f"Discord message: {msg.status_code}")
    msg.raise_for_status()

    print("✅ Discord DM sent!")

else:
    print("No notification needed.")

# Save current status
with open("last_status.txt", "w") as f:
    f.write(status)

print(f"Saved status: {status}")

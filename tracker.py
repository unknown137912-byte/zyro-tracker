import os
import requests

ROBLOX_ID = 9119008945
DISCORD_USER_ID = "845540756529348619"

DISCORD_TOKEN = os.environ["DISCORD"]

ROBLOX_URL = "https://presence.roblox.com/v1/presence/users"
DISCORD_API = "https://discord.com/api/v10"

STATUS_FILE = "zyro_status.txt"

# Check Roblox status
response = requests.post(
    ROBLOX_URL,
    json={"userIds": [ROBLOX_ID]},
    timeout=20
)

response.raise_for_status()

data = response.json()
presence = data["userPresences"][0]["userPresenceType"]

if presence >= 1:
    current_status = "online"
    message = "🟢 Zyro is online!"
else:
    current_status = "offline"
    message = "🔴 Zyro is offline!"

print(f"Current status: {current_status}")

# Get previous status
previous_status = None

if os.path.exists(STATUS_FILE):
    with open(STATUS_FILE, "r") as f:
        previous_status = f.read().strip()

print(f"Previous status: {previous_status}")

# First ever check: save status, don't send DM
if previous_status is None:
    print("First run — saving status without DM.")

# Status changed: send DM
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

# Save current status
with open(STATUS_FILE, "w") as f:
    f.write(current_status)

print(f"Saved status: {current_status}")

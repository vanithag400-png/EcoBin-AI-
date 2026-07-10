from pathlib import Path
from twilio.rest import Client


# =====================================
# LOCATE PROJECT AND .env FILE
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"


# =====================================
# READ .env FILE
# =====================================

env_data = {}

with open(ENV_PATH, "r", encoding="utf-8-sig") as file:

    for line in file:

        line = line.strip()

        if line and "=" in line:

            key, value = line.split("=", 1)

            env_data[key.strip()] = value.strip()


# =====================================
# GET TWILIO DETAILS
# =====================================

account_sid = env_data["TWILIO_ACCOUNT_SID"]

auth_token = env_data["TWILIO_AUTH_TOKEN"]

twilio_whatsapp_number = env_data["TWILIO_WHATSAPP_NUMBER"]

your_whatsapp_number = env_data["YOUR_WHATSAPP_NUMBER"]


# =====================================
# CREATE TWILIO CLIENT
# =====================================

client = Client(
    account_sid,
    auth_token
)


# =====================================
# ECOBIN LOCATION
# =====================================

BIN_LOCATION_NAME = "Sri Venkateshwara College of Engineering"

GOOGLE_MAPS_LINK = (
    "https://www.google.com/maps/search/"
    "?api=1&query=Sri+Venkateshwara+College+of+Engineering"
)


# =====================================
# SEND WHATSAPP ALERT FUNCTION
# =====================================

def send_whatsapp_alert(
    bin_type,
    fill_level,
    urgency,
    decision_reason,
    recommended_action
):

    alert_message = (
        "🚨 ECOBIN COLLECTION ALERT 🚨\n\n"

        f"🗑️ Bin Type: {bin_type}\n"

        f"📊 Fill Level: {fill_level}%\n"

        f"⚠️ Urgency: {urgency}\n\n"

        f"🧠 Decision Reason:\n"
        f"{decision_reason}\n\n"

        f"✅ Recommended Action:\n"
        f"{recommended_action}\n\n"

        f"📍 Bin Location:\n"
        f"{BIN_LOCATION_NAME}\n\n"

        f"🗺️ Open Google Maps:\n"
        f"{GOOGLE_MAPS_LINK}\n\n"

        "♻️ EcoBin AI Smart Waste Management System"
    )


    try:

        message = client.messages.create(

            body=alert_message,

            from_=twilio_whatsapp_number,

            to=your_whatsapp_number

        )


        print("======================================")

        print("ECOBIN WHATSAPP ALERT SENT")

        print("======================================")

        print("Message SID:", message.sid)


        return True


    except Exception as error:

        print("======================================")

        print("WHATSAPP ALERT FAILED")

        print("======================================")

        print("Error:", error)


        return False
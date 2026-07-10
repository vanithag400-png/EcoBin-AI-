from pathlib import Path
from google import genai
import csv
import json
from datetime import datetime
from notifications.whatsapp_alert import send_whatsapp_alert
from firebase_config import update_firebase


# =====================================
# PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

ENV_PATH = BASE_DIR / ".env"

DATA_FILE = BASE_DIR / "data" / "ecobin_data.csv"

ALERT_STATE_FILE = BASE_DIR / "data" / "alert_state.json"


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


api_key = env_data["GEMINI_API_KEY"]


# =====================================
# CONNECT TO GEMINI
# =====================================

client = genai.Client(api_key=api_key)


print("======================================")
print("       EcoBin AI Agent Started")
print("======================================")


# =====================================
# PART 1: WASTE CLASSIFICATION
# =====================================

waste_item = input(
    "\nEnter a waste item: "
).strip()


try:

    response = client.models.generate_content(

        model="gemini-2.5-flash",

        contents=f"""
You are the waste classification module of EcoBin AI Agent.

Classify this waste item as WET or DRY.

Waste item: {waste_item}

Reply with only one word: WET or DRY.
"""
    )


    classification = response.text.strip().upper()


except Exception:

    print("\nGemini unavailable.")

    print("Using backup waste classification system.")


    wet_items = [

        "banana",
        "apple",
        "food",
        "vegetable",
        "fruit",
        "peel",
        "rice",
        "bread",
        "egg",
        "tea",
        "coffee",
        "flower",
        "leaves"

    ]


    if any(
        item in waste_item.lower()
        for item in wet_items
    ):

        classification = "WET"

    else:

        classification = "DRY"


print("\nAI Classification:", classification)


if classification == "WET":

    print("Action: Send waste to WET bin")


elif classification == "DRY":

    print("Action: Send waste to DRY bin")


else:

    print("Action: Unable to classify waste")


# =====================================
# PART 2: CURRENT BIN LEVEL MONITORING
# =====================================

print("\n======================================")
print("         BIN LEVEL MONITORING")
print("======================================")


wet_level = float(

    input(
        "\nEnter Current Wet Bin Level (%): "
    )

)


dry_level = float(

    input(
        "Enter Current Dry Bin Level (%): "
    )

)


# =====================================
# PART 3: CURRENT BIN ANALYSIS
# =====================================

if wet_level >= dry_level:

    current_priority_bin = "Wet Bin"

    highest_level = wet_level


else:

    current_priority_bin = "Dry Bin"

    highest_level = dry_level


if highest_level >= 90:

    current_priority = "CRITICAL"


elif highest_level >= 75:

    current_priority = "HIGH"


elif highest_level >= 50:

    current_priority = "MEDIUM"


else:

    current_priority = "LOW"


print("\n======================================")
print("         CURRENT BIN ANALYSIS")
print("======================================")


print(
    "Bin Requiring Attention:",
    current_priority_bin
)


print(
    "Current Priority:",
    current_priority
)


# =====================================
# PART 4: OVERFLOW PREDICTION INPUT
# =====================================

print("\n======================================")
print("         OVERFLOW PREDICTION")
print("======================================")


previous_wet_level = float(

    input(
        "\nEnter Previous Wet Bin Level (%): "
    )

)


previous_dry_level = float(

    input(
        "Enter Previous Dry Bin Level (%): "
    )

)


time_difference = float(

    input(
        "Enter Time Difference in Hours: "
    )

)


# =====================================
# CALCULATE FILLING RATES
# =====================================

if time_difference > 0:

    wet_filling_rate = (

        wet_level - previous_wet_level

    ) / time_difference


    dry_filling_rate = (

        dry_level - previous_dry_level

    ) / time_difference


else:

    print(
        "\nTime difference must be greater than 0."
    )

    wet_filling_rate = 0

    dry_filling_rate = 0


print(

    "\nWet Bin Filling Rate:",

    round(wet_filling_rate, 2),

    "% per hour"

)


print(

    "Dry Bin Filling Rate:",

    round(dry_filling_rate, 2),

    "% per hour"

)


# =====================================
# WET BIN OVERFLOW PREDICTION
# =====================================

if wet_filling_rate > 0:

    wet_hours_remaining = (

        100 - wet_level

    ) / wet_filling_rate


    print(

        "Wet Bin Estimated Overflow Time:",

        round(wet_hours_remaining, 2),

        "hours"

    )


else:

    wet_hours_remaining = None


    print(

        "Wet Bin Estimated Overflow Time: "
        "Cannot predict because bin is not filling."

    )


# =====================================
# DRY BIN OVERFLOW PREDICTION
# =====================================

if dry_filling_rate > 0:

    dry_hours_remaining = (

        100 - dry_level

    ) / dry_filling_rate


    print(

        "Dry Bin Estimated Overflow Time:",

        round(dry_hours_remaining, 2),

        "hours"

    )


else:

    dry_hours_remaining = None


    print(

        "Dry Bin Estimated Overflow Time: "
        "Cannot predict because bin is not filling."

    )


# =====================================
# PART 5: DECIDE COLLECTION PRIORITY
# =====================================

if (

    wet_hours_remaining is not None

    and

    dry_hours_remaining is not None

):


    if wet_hours_remaining <= dry_hours_remaining:

        collection_priority = "Wet Bin"

        overflow_time = wet_hours_remaining

        selected_fill_level = wet_level


    else:

        collection_priority = "Dry Bin"

        overflow_time = dry_hours_remaining

        selected_fill_level = dry_level



elif wet_hours_remaining is not None:

    collection_priority = "Wet Bin"

    overflow_time = wet_hours_remaining

    selected_fill_level = wet_level



elif dry_hours_remaining is not None:

    collection_priority = "Dry Bin"

    overflow_time = dry_hours_remaining

    selected_fill_level = dry_level



else:


    if wet_level >= dry_level:

        collection_priority = "Wet Bin"

        selected_fill_level = wet_level


    else:

        collection_priority = "Dry Bin"

        selected_fill_level = dry_level


    overflow_time = None


# =====================================
# PART 6: DECIDE URGENCY
# =====================================

if selected_fill_level >= 90:

    urgency = "CRITICAL"


elif overflow_time is not None:


    if overflow_time <= 2:

        urgency = "CRITICAL"


    elif overflow_time <= 6:

        urgency = "HIGH"


    elif overflow_time <= 12:

        urgency = "MEDIUM"


    else:

        urgency = "LOW"


else:


    if selected_fill_level >= 75:

        urgency = "HIGH"


    elif selected_fill_level >= 50:

        urgency = "MEDIUM"


    else:

        urgency = "LOW"


# =====================================
# CREATE PREDICTED SITUATION
# =====================================

if overflow_time is not None:

    predicted_situation = (

        f"{collection_priority} may overflow "
        f"in approximately "
        f"{round(overflow_time, 2)} hours."

    )


else:

    predicted_situation = (

        f"{collection_priority} currently has "
        f"a fill level of "
        f"{selected_fill_level}%."

    )


# =====================================
# CREATE RECOMMENDED ACTION
# =====================================

if urgency == "CRITICAL":

    recommended_action = (

        f"Dispatch the waste collection team "
        f"immediately to empty the "
        f"{collection_priority}."

    )


elif urgency == "HIGH":

    recommended_action = (

        f"Schedule urgent collection of the "
        f"{collection_priority}."

    )


elif urgency == "MEDIUM":

    recommended_action = (

        f"Continue monitoring and prepare "
        f"collection for the "
        f"{collection_priority}."

    )


else:

    recommended_action = (

        f"No immediate collection required. "
        f"Continue monitoring the "
        f"{collection_priority}."

    )


# =====================================
# FINAL DECISION OUTPUT
# =====================================

print("\n======================================")
print("       FINAL ECOBIN AI DECISION")
print("======================================")


print(
    "COLLECTION PRIORITY:",
    collection_priority
)


print(
    "URGENCY:",
    urgency
)


print(
    "PREDICTED SITUATION:",
    predicted_situation
)


print(
    "RECOMMENDED ACTION:",
    recommended_action
)


# =====================================
# PART 7: WHATSAPP ALERT STATE
# =====================================

DATA_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)


alert_state = {

    "Wet Bin": False,

    "Dry Bin": False

}


if ALERT_STATE_FILE.exists():

    try:

        with open(
            ALERT_STATE_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            saved_state = json.load(file)


        alert_state.update(saved_state)


    except Exception:

        print(
            "\nCould not read previous alert state."
        )


# =====================================
# PART 8: SEND WHATSAPP ALERT
# =====================================

CRITICAL_LEVEL = 90

RESET_LEVEL = 70


# -------------------------------------
# WET BIN ALERT
# -------------------------------------

if wet_level >= CRITICAL_LEVEL:

    if alert_state["Wet Bin"] is False:

        print(
            "\nWet Bin reached critical level."
        )


        alert_sent = send_whatsapp_alert(

            bin_type="Wet Bin",

            fill_level=wet_level,

            urgency="CRITICAL",

            decision_reason=(

                f"Wet Bin is {wet_level}% full "
                f"and requires immediate collection."

            ),

            recommended_action=(

                "Dispatch the waste collection "
                "team immediately to empty "
                "the Wet Bin."

            )

        )


        if alert_sent:

            alert_state["Wet Bin"] = True


            print(

                "WhatsApp alert sent successfully."

            )


    else:

        print(

            "\nWet Bin alert was already sent."

        )


elif wet_level <= RESET_LEVEL:

    if alert_state["Wet Bin"] is True:

        alert_state["Wet Bin"] = False


        print(

            "\nWet Bin emptied."

        )


        print(

            "Wet Bin alert system reset."

        )


# -------------------------------------
# DRY BIN ALERT
# -------------------------------------

if dry_level >= CRITICAL_LEVEL:

    if alert_state["Dry Bin"] is False:

        print(

            "\nDry Bin reached critical level."

        )


        alert_sent = send_whatsapp_alert(

            bin_type="Dry Bin",

            fill_level=dry_level,

            urgency="CRITICAL",

            decision_reason=(

                f"Dry Bin is {dry_level}% full "
                f"and requires immediate collection."

            ),

            recommended_action=(

                "Dispatch the waste collection "
                "team immediately to empty "
                "the Dry Bin."

            )

        )


        if alert_sent:

            alert_state["Dry Bin"] = True


            print(

                "WhatsApp alert sent successfully."

            )


    else:

        print(

            "\nDry Bin alert was already sent."

        )


elif dry_level <= RESET_LEVEL:

    if alert_state["Dry Bin"] is True:

        alert_state["Dry Bin"] = False


        print(

            "\nDry Bin emptied."

        )


        print(

            "Dry Bin alert system reset."

        )


# =====================================
# SAVE ALERT STATE
# =====================================

with open(

    ALERT_STATE_FILE,

    "w",

    encoding="utf-8"

) as file:

    json.dump(
        alert_state,
        file,
        indent=4
    )


# =====================================
# PART 9: SAVE DATA TO CSV
# =====================================

file_exists = DATA_FILE.exists()


with open(

    DATA_FILE,

    "a",

    newline="",

    encoding="utf-8"

) as file:


    writer = csv.writer(file)


    if not file_exists:

        writer.writerow([

            "Date and Time",

            "Waste Item",

            "Classification",

            "Current Wet Level",

            "Current Dry Level",

            "Wet Filling Rate",

            "Dry Filling Rate",

            "Wet Overflow Time",

            "Dry Overflow Time",

            "Collection Priority",

            "Urgency",

            "Predicted Situation",

            "Recommended Action"

        ])


    writer.writerow([

        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        waste_item,

        classification,

        wet_level,

        dry_level,

        round(wet_filling_rate, 2),

        round(dry_filling_rate, 2),

        wet_hours_remaining,

        dry_hours_remaining,

        collection_priority,

        urgency,

        predicted_situation,

        recommended_action

    ])


# =====================================
# PART 10: UPDATE FIREBASE
# =====================================

firebase_data = {

    "waste_item": waste_item,

    "classification": classification,

    "wet_level": wet_level,

    "dry_level": dry_level,

    "wet_filling_rate": round(
        wet_filling_rate,
        2
    ),

    "dry_filling_rate": round(
        dry_filling_rate,
        2
    ),

    "wet_overflow_time": wet_hours_remaining,

    "dry_overflow_time": dry_hours_remaining,

    "collection_priority": collection_priority,

    "urgency": urgency,

    "predicted_situation": predicted_situation,

    "recommended_action": recommended_action,

    "timestamp": datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

}


update_firebase(firebase_data)


# =====================================
# SUCCESS MESSAGE
# =====================================

print("\n======================================")
print("              DATA SAVED")
print("======================================")


print(
    "EcoBin data saved successfully!"
)


print(
    "File location:",
    DATA_FILE
)


print(
    "Latest EcoBin data sent to Firebase successfully!"
)
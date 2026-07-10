import streamlit as st
import sys
from pathlib import Path
from datetime import datetime


# ============================================================
# PROJECT PATH SETUP
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))

from firebase_config import update_firebase, get_firebase_data


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="EcoBin Collection",
    page_icon="♻️",
    layout="centered"
)


# ============================================================
# ECOBIN INFORMATION
# ============================================================

BIN_ID = "ECOBIN-001"

BIN_NAME = "EcoBin Smart Waste Unit"

BIN_LOCATION = "Sri Venkateshwara College of Engineering"


# ============================================================
# LOAD LIVE DATA FROM FIREBASE
# ============================================================

firebase_data = get_firebase_data()


if firebase_data:

    wet_level = float(
        firebase_data.get(
            "wet_level",
            0.0
        )
    )

    dry_level = float(
        firebase_data.get(
            "dry_level",
            0.0
        )
    )

    collection_completed = firebase_data.get(
        "collection_completed",
        False
    )

    last_collection_time = firebase_data.get(
        "last_collection_time",
        ""
    )

else:

    wet_level = 0.0

    dry_level = 0.0

    collection_completed = False

    last_collection_time = ""


# ============================================================
# DETERMINE BIN STATUS
# ============================================================

highest_level = max(
    wet_level,
    dry_level
)


if collection_completed:

    bin_status = "✅ COLLECTION COMPLETED"

elif highest_level >= 90:

    bin_status = "🔴 CRITICAL"

elif highest_level >= 75:

    bin_status = "🟠 COLLECTION REQUIRED"

else:

    bin_status = "🟢 NORMAL"


# ============================================================
# WORKER PAGE
# ============================================================

st.title("♻️ EcoBin Collection")

st.caption(
    "Municipal Waste Collection Portal"
)

st.divider()


# ============================================================
# BIN INFORMATION
# ============================================================

st.metric(
    "🆔 Bin ID",
    BIN_ID
)


st.write(
    f"♻️ **Bin Name:** {BIN_NAME}"
)


st.write(
    f"📍 **Location:** {BIN_LOCATION}"
)


st.divider()


# ============================================================
# CURRENT BIN INFORMATION
# ============================================================

st.header("📊 Current Bin Status")


col1, col2 = st.columns(2)


with col1:

    st.metric(
        "💧 Wet Bin",
        f"{wet_level:.1f}%"
    )


with col2:

    st.metric(
        "📦 Dry Bin",
        f"{dry_level:.1f}%"
    )


st.metric(
    "🚨 Status",
    bin_status
)


st.divider()


# ============================================================
# COLLECTION COMPLETION
# ============================================================

if collection_completed:

    st.success(
        "✅ Bin Emptied Successfully!"
    )

    st.success(
        "🟢 Firebase updated successfully."
    )

    st.info(
        "♻️ EcoBin monitoring has resumed."
    )


else:

    st.warning(
        "🚛 Empty the EcoBin and click the button below."
    )


    if st.button(
        "✅ BIN EMPTIED SUCCESSFULLY",
        use_container_width=True,
        type="primary"
    ):

        current_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


        # ====================================================
        # RESET FIREBASE BIN LEVELS
        # ====================================================

        firebase_reset_data = {

            "wet_level": 0.0,

            "dry_level": 0.0,

            "classification": "NONE",

            "waste_item": "Bin Emptied",

            "urgency": "LOW",

            "collection_priority": "None",

            "predicted_situation":
                "Bin has been emptied successfully.",

            "recommended_action":
                "Continue EcoBin monitoring.",

            "collection_completed": True,

            "last_collection_time":
                current_time,

            "timestamp":
                current_time
        }


        update_firebase(
            firebase_reset_data
        )


        st.rerun()


# ============================================================
# LAST COLLECTION
# ============================================================

if last_collection_time:

    st.divider()

    st.caption(
        f"🕒 Last Collection: "
        f"{last_collection_time}"
    )
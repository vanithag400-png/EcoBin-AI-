# ============================================================
# ECOBIN AI DASHBOARD
# PART 1 OF 4
# Configuration, Firebase, CSV fallback and status functions
# ============================================================

import streamlit as st
import pandas as pd
import requests
from pathlib import Path
import time
import json
from datetime import datetime


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="EcoBin AI Dashboard",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "ecobin_data.csv"

STATUS_FILE = BASE_DIR / "data" / "collection_status.json"

ALERT_STATE_FILE = BASE_DIR / "data" / "alert_state.json"


# ============================================================
# FIREBASE CONFIGURATION
# ============================================================

FIREBASE_DATABASE_URL = (
    "https://ecobin-ai-e5f59-default-rtdb."
    "asia-southeast1.firebasedatabase.app"
)

FIREBASE_CURRENT_STATUS_URL = (
    FIREBASE_DATABASE_URL.rstrip("/")
    + "/ecobin/current_status.json"
)


# ============================================================
# ECOBIN INFORMATION
# ============================================================

BIN_ID = "ECOBIN-001"

BIN_NAME = "EcoBin Smart Waste Unit"

BIN_LOCATION = "Sri Venkateshwara College of Engineering"

GOOGLE_MAPS_LINK = (
    "https://www.google.com/maps/search/"
    "?api=1&query=Sri+Venkateshwara+College+of+Engineering"
)


# ============================================================
# CHECK WHETHER APP WAS OPENED THROUGH QR CODE
# ============================================================

worker_bin_id = st.query_params.get(
    "worker",
    ""
)

worker_mode = worker_bin_id == BIN_ID


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 18px;
        border-radius: 12px;
    }

    .ecobin-card {
        padding: 20px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.10);
        background-color: rgba(255, 255, 255, 0.04);
        margin-bottom: 15px;
    }

    .workflow-card {
        padding: 18px;
        border-radius: 12px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.10);
        background-color: rgba(255, 255, 255, 0.04);
        min-height: 135px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# LOAD CSV DATA
# CSV IS KEPT FOR HISTORY AND ANALYTICS
# ============================================================

def load_data():

    if not DATA_FILE.exists():

        return pd.DataFrame()

    try:

        data = pd.read_csv(
            DATA_FILE
        )

        if "Date and Time" in data.columns:

            data["Date and Time"] = pd.to_datetime(
                data["Date and Time"],
                errors="coerce"
            )

        return data

    except Exception as error:

        st.error(
            f"Unable to load CSV data: {error}"
        )

        return pd.DataFrame()


# ============================================================
# LOAD LIVE DATA FROM FIREBASE
# ============================================================

def load_firebase_data():

    try:

        response = requests.get(
            FIREBASE_CURRENT_STATUS_URL,
            timeout=10
        )

        if response.status_code == 200:

            firebase_data = response.json()

            if firebase_data is not None:

                return firebase_data

        return None

    except Exception as error:

        st.warning(
            f"Unable to connect to Firebase: {error}"
        )

        return None


# ============================================================
# UPDATE FIREBASE
# Used when worker confirms collection
# ============================================================

def update_firebase_data(data):

    try:

        response = requests.patch(
            FIREBASE_CURRENT_STATUS_URL,
            json=data,
            timeout=10
        )

        return response.status_code == 200

    except Exception as error:

        st.error(
            f"Unable to update Firebase: {error}"
        )

        return False


# ============================================================
# LOAD COLLECTION STATUS
# ============================================================

def load_collection_status():

    default_status = {

        "collection_completed": False,

        "last_collection_time": "",

        "bin_status": "Awaiting Collection"

    }

    if not STATUS_FILE.exists():

        return default_status

    try:

        with open(
            STATUS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            saved_status = json.load(file)

        default_status.update(
            saved_status
        )

        return default_status

    except Exception:

        return default_status


# ============================================================
# SAVE COLLECTION STATUS
# ============================================================

def save_collection_status(status):

    STATUS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        STATUS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            status,
            file,
            indent=4
        )


# ============================================================
# LOAD ALL DATA SOURCES
# ============================================================

df = load_data()

firebase_data = load_firebase_data()

saved_status = load_collection_status()

if firebase_data:

    saved_status["collection_completed"] = firebase_data.get(
        "collection_completed",
        False
    )

    saved_status["last_collection_time"] = firebase_data.get(
        "last_collection_time",
        ""
    )
# ============================================================
# CHECK WHETHER DATA EXISTS
# ============================================================

if df.empty and firebase_data is None:

    st.title(
        "♻️ EcoBin AI Dashboard"
    )

    st.warning(
        "No EcoBin data is currently available. "
        "Run the EcoBin AI Agent first."
    )

    st.stop()


# ============================================================
# DEFAULT VALUES
# ============================================================

waste_item = "No Data"

classification = "UNKNOWN"

sensor_wet_level = 0.0

sensor_dry_level = 0.0

wet_filling_rate = 0.0

dry_filling_rate = 0.0

wet_overflow_time = None

dry_overflow_time = None


# ============================================================
# LOAD CSV VALUES AS FALLBACK
# ============================================================

if not df.empty:

    latest = df.iloc[-1]

    waste_item = str(
        latest["Waste Item"]
    )

    classification = str(
        latest["Classification"]
    )

    sensor_wet_level = float(
        latest["Current Wet Level"]
    )

    sensor_dry_level = float(
        latest["Current Dry Level"]
    )

    wet_filling_rate = float(
        latest["Wet Filling Rate"]
    )

    dry_filling_rate = float(
        latest["Dry Filling Rate"]
    )

    wet_overflow_time = latest[
        "Wet Overflow Time"
    ]

    dry_overflow_time = latest[
        "Dry Overflow Time"
    ]


# ============================================================
# FIREBASE LIVE DATA OVERRIDES CSV VALUES
# ============================================================

if firebase_data:

    waste_item = str(
        firebase_data.get(
            "waste_item",
            waste_item
        )
    )

    classification = str(
        firebase_data.get(
            "classification",
            classification
        )
    )

    sensor_wet_level = float(
        firebase_data.get(
            "wet_level",
            sensor_wet_level
        )
    )

    sensor_dry_level = float(
        firebase_data.get(
            "dry_level",
            sensor_dry_level
        )
    )

    wet_filling_rate = float(
        firebase_data.get(
            "wet_filling_rate",
            wet_filling_rate
        )
    )

    dry_filling_rate = float(
        firebase_data.get(
            "dry_filling_rate",
            dry_filling_rate
        )
    )

    wet_overflow_time = firebase_data.get(
        "wet_overflow_time",
        wet_overflow_time
    )

    dry_overflow_time = firebase_data.get(
        "dry_overflow_time",
        dry_overflow_time
    )


# ============================================================
# DETERMINE DISPLAYED BIN LEVELS
# ============================================================

if saved_status.get(
    "collection_completed",
    False
):

    wet_level = 0.0

    dry_level = 0.0

else:

    wet_level = sensor_wet_level

    dry_level = sensor_dry_level


# ============================================================
# COLLECTION DECISION LOGIC
# ============================================================

highest_level = max(
    wet_level,
    dry_level
)


if wet_level >= dry_level:

    collection_priority = "Wet Bin"

else:

    collection_priority = "Dry Bin"


if highest_level >= 90:

    urgency = "CRITICAL"

    decision_reason = (
        f"{collection_priority} has reached "
        f"{highest_level:.1f}% capacity and requires "
        f"immediate collection."
    )

    recommended_action = (
        f"Dispatch the municipal collection team "
        f"immediately to empty the {collection_priority}."
    )


elif highest_level >= 75:

    urgency = "HIGH"

    decision_reason = (
        f"{collection_priority} is currently "
        f"{highest_level:.1f}% full and is approaching "
        f"maximum capacity."
    )

    recommended_action = (
        f"Schedule urgent collection of the "
        f"{collection_priority}."
    )


elif highest_level >= 50:

    urgency = "MEDIUM"

    decision_reason = (
        f"{collection_priority} is currently "
        f"{highest_level:.1f}% full."
    )

    recommended_action = (
        "Continue monitoring and prepare for collection."
    )


else:

    urgency = "LOW"

    decision_reason = (
        "Both bin sections are operating "
        "within safe capacity."
    )

    recommended_action = (
        "No immediate collection is required."
    )


# ============================================================
# COLLECTION REQUIRED
# ============================================================

collection_required = highest_level >= 90

# ============================================================
# ECOBIN AI DASHBOARD
# PART 2 OF 4
# Alert status, worker QR page, sidebar and auto refresh
# ============================================================


# ============================================================
# LOAD WHATSAPP ALERT STATE
# ============================================================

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

            saved_alert_state = json.load(file)

        alert_state.update(
            saved_alert_state
        )

    except Exception as error:

        st.warning(
            f"Unable to read alert status: {error}"
        )


wet_alert_sent = alert_state.get(
    "Wet Bin",
    False
)

dry_alert_sent = alert_state.get(
    "Dry Bin",
    False
)


if collection_priority == "Wet Bin":

    whatsapp_alert_sent = wet_alert_sent

else:

    whatsapp_alert_sent = dry_alert_sent


# ============================================================
# COLLECTION AND NOTIFICATION STATUS
# ============================================================

if saved_status.get(
    "collection_completed",
    False
):

    notification_status = "Collection Completed"

    collection_status = "Collection Completed"

    location_status = "Collection Completed"


elif whatsapp_alert_sent:

    notification_status = "WhatsApp Alert Sent"

    collection_status = "Awaiting Collection"

    location_status = "Location Shared"


elif collection_required:

    notification_status = "Alert Pending"

    collection_status = "Collection Required"

    location_status = "Location Ready"


else:

    notification_status = "No Alert Required"

    collection_status = "Monitoring"

    location_status = "Standby"


# ============================================================
# QR WORKER PAGE
# ============================================================

if worker_mode:

    # Hide sidebar for municipal worker.

    st.markdown(
        """
        <style>

        [data-testid="stSidebar"] {
            display: none;
        }

        [data-testid="collapsedControl"] {
            display: none;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


    st.title(
        "♻️ EcoBin Collection"
    )

    st.caption(
        "Municipal Waste Collection Portal"
    )

    st.divider()


    # ========================================================
    # BIN INFORMATION
    # ========================================================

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


    st.markdown(
        f"[🗺️ Open Location in Google Maps]"
        f"({GOOGLE_MAPS_LINK})"
    )


    st.divider()


    # ========================================================
    # CURRENT BIN STATUS
    # ========================================================

    st.header(
        "📊 Current Bin Status"
    )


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


    if saved_status.get(
        "collection_completed",
        False
    ):

        worker_status = (
            "✅ COLLECTION COMPLETED"
        )


    elif highest_level >= 90:

        worker_status = (
            "🔴 CRITICAL"
        )


    elif highest_level >= 75:

        worker_status = (
            "🟠 COLLECTION REQUIRED"
        )


    else:

        worker_status = (
            "🟢 NORMAL"
        )


    st.metric(
        "🚨 Status",
        worker_status
    )


    st.divider()


    # ========================================================
    # FIREBASE CONNECTION STATUS
    # ========================================================

    if firebase_data:

        st.success(
            "🔥 Connected to Firebase Realtime Database"
        )

    else:

        st.warning(
            "⚠️ Firebase unavailable. "
            "Using local CSV data."
        )


    st.divider()


    # ========================================================
    # COLLECTION COMPLETION
    # ========================================================

    st.header(
        "🚛 Collection Action"
    )


    if saved_status.get(
        "collection_completed",
        False
    ):

        st.success(
            "✅ Bin Emptied Successfully!"
        )


        st.success(
            "🟢 Collection status has been updated."
        )


        st.info(
            "♻️ EcoBin monitoring can now continue."
        )


        if saved_status.get(
            "last_collection_time",
            ""
        ):

            st.caption(
                f"🕒 Last Collection: "
                f"{saved_status['last_collection_time']}"
            )


    elif collection_required or whatsapp_alert_sent:

        st.warning(
            "🚛 Empty the EcoBin and then "
            "press the button below."
        )


        if st.button(
            "✅ BIN EMPTIED SUCCESSFULLY",
            use_container_width=True,
            type="primary"
        ):

            collection_time = (
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )


            # =================================================
            # SAVE LOCAL COLLECTION STATUS
            # =================================================

            new_status = {

                "collection_completed": True,

                "last_collection_time":
                    collection_time,

                "bin_status":
                    "Collection Completed",

                "bin_id":
                    BIN_ID

            }


            save_collection_status(
                new_status
            )


            # =================================================
            # UPDATE FIREBASE AFTER COLLECTION
            # =================================================

            firebase_collection_update = {

                "wet_level": 0.0,

                "dry_level": 0.0,

                "wet_filling_rate": 0.0,

                "dry_filling_rate": 0.0,

                "wet_overflow_time": None,

                "dry_overflow_time": None,

                "collection_priority": "None",

                "urgency": "LOW",

                "predicted_situation":
                    "EcoBin has been emptied successfully.",

                "recommended_action":
                    "Continue monitoring the EcoBin.",

                "collection_completed": True,

                "collection_status":
                    "Collection Completed",

                "last_collection_time":
                    collection_time

            }


            firebase_updated = update_firebase_data(
                firebase_collection_update
            )


            if firebase_updated:

                st.success(
                    "🔥 Firebase collection status updated."
                )

            else:

                st.warning(
                    "⚠️ Local collection status was saved, "
                    "but Firebase could not be updated."
                )


            st.rerun()


    else:

        st.success(
            "🟢 This EcoBin does not currently "
            "require collection."
        )


    # Stop here so QR users do not see main dashboard.

    st.stop()


# ============================================================
# NORMAL DASHBOARD SIDEBAR
# ============================================================

with st.sidebar:

    st.title(
        "♻️ EcoBin AI"
    )


    st.caption(
        "Smart AI-Powered Waste Management Agent"
    )


    st.divider()


    st.subheader(
        "Navigation"
    )


    selected_page = st.radio(
        "Select Page",
        [
            "🏠 Overview",
            "📊 Analytics",
            "📋 Data History",
            "🚛 Collection Management",
            "⚙️ System Status"
        ],
        label_visibility="collapsed"
    )


    st.divider()


    # ========================================================
    # REFRESH DASHBOARD
    # ========================================================

    if st.button(
        "🔄 Refresh Dashboard",
        use_container_width=True
    ):

        st.cache_data.clear()

        st.rerun()


    # ========================================================
    # AUTO REFRESH
    # ========================================================

    auto_refresh = st.toggle(
        "⚡ Live Auto Refresh",
        value=False
    )


    if auto_refresh:

        refresh_seconds = st.selectbox(
            "Refresh Interval",
            [
                5,
                10,
                30,
                60
            ],
            index=1,
            format_func=lambda value:
                f"{value} seconds"
        )


        st.success(
            f"🟢 Auto Refresh Active\n\n"
            f"Interval: {refresh_seconds} seconds"
        )


    else:

        st.info(
            "⚪ Auto Refresh Disabled"
        )


    st.divider()


    # ========================================================
    # DATA SOURCE STATUS
    # ========================================================

    st.subheader(
        "Live Data Source"
    )


    if firebase_data:

        st.success(
            "🔥 Firebase Connected"
        )

    else:

        st.warning(
            "⚠️ CSV Fallback Mode"
        )


    st.divider()


    # ========================================================
    # SYSTEM MODE
    # ========================================================

    st.subheader(
        "System Mode"
    )


    st.info(
        "🧪 Simulation Mode\n\n"
        "Waste and sensor values are currently "
        "provided through the EcoBin AI Agent."
    )


    st.success(
        "● Dashboard Online"
    )


# ============================================================
# AUTO REFRESH EXECUTION
# ============================================================

if auto_refresh:

    time.sleep(
        refresh_seconds
    )

    st.rerun()
    
# ============================================================
# ECOBIN AI DASHBOARD
# PART 3 OF 4
# Overview, Analytics and Data History
# ============================================================


# ============================================================
# OVERVIEW PAGE
# ============================================================

if selected_page == "🏠 Overview":

    st.title("♻️ EcoBin AI Dashboard")

    st.caption(
        "Smart AI-Powered Waste Management "
        "and Collection Monitoring System"
    )


    if firebase_data:

        st.success(
            "🔥 Live EcoBin data loaded from "
            "Firebase Realtime Database!"
        )

    else:

        st.warning(
            "⚠️ Firebase unavailable. "
            "Displaying local CSV data."
        )


    st.divider()


    # ========================================================
    # CURRENT BIN STATUS
    # ========================================================

    st.header("📊 Current Bin Status")


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "💧 Wet Bin Level",
            f"{wet_level:.1f}%"
        )

        st.progress(
            min(
                max(
                    int(wet_level),
                    0
                ),
                100
            )
        )


    with col2:

        st.metric(
            "📦 Dry Bin Level",
            f"{dry_level:.1f}%"
        )

        st.progress(
            min(
                max(
                    int(dry_level),
                    0
                ),
                100
            )
        )


    with col3:

        st.metric(
            "♻️ Waste Classification",
            classification
        )

        st.caption(
            f"Latest detected item: {waste_item}"
        )


    st.divider()


    # ========================================================
    # SMART ALERT SYSTEM
    # ========================================================

    st.header("🚨 Smart Alert System")


    if saved_status.get(
        "collection_completed",
        False
    ):

        st.success(
            "✅ COLLECTION COMPLETED: "
            "The EcoBin has been emptied successfully."
        )

        st.info(
            "♻️ Monitoring is ready to continue."
        )


    elif urgency == "CRITICAL":

        st.error(
            f"🔴 CRITICAL: {collection_priority} is "
            f"{highest_level:.1f}% full. "
            f"Immediate collection required!"
        )


    elif urgency == "HIGH":

        st.warning(
            f"🟠 HIGH: {collection_priority} is "
            f"{highest_level:.1f}% full."
        )


    elif urgency == "MEDIUM":

        st.info(
            f"🟡 MEDIUM: {collection_priority} is "
            f"{highest_level:.1f}% full."
        )


    else:

        st.success(
            "🟢 NORMAL: EcoBin is operating safely."
        )


    st.divider()


    # ========================================================
    # AI DECISION
    # ========================================================

    st.header(
        "🤖 Collection Priority & Recommendation"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "🚚 Collection Priority",
            collection_priority
        )


    with col2:

        st.metric(
            "⚠️ Urgency",
            urgency
        )


    st.subheader(
        "🧠 Decision Reason"
    )


    st.info(
        decision_reason
    )


    st.subheader(
        "✅ Recommended Action"
    )


    if urgency in [
        "CRITICAL",
        "HIGH"
    ]:

        st.warning(
            recommended_action
        )


    else:

        st.success(
            recommended_action
        )


    st.divider()


    # ========================================================
    # MUNICIPAL OFFICER NOTIFICATION
    # ========================================================

    st.header(
        "📱 Municipal Officer Notification"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "📨 Notification",
            notification_status
        )


    with col2:

        st.metric(
            "🚛 Collection Status",
            collection_status
        )


    with col3:

        st.metric(
            "📍 Location",
            location_status
        )


    if saved_status.get(
        "collection_completed",
        False
    ):

        st.success(
            "✅ Municipal waste collection "
            "has been completed."
        )


        if saved_status.get(
            "last_collection_time",
            ""
        ):

            st.info(
                f"🕒 Last Collection: "
                f"{saved_status['last_collection_time']}"
            )


    elif whatsapp_alert_sent:

        st.success(
            "✅ WhatsApp collection alert has been "
            "successfully sent to the registered "
            "municipal officer test number."
        )

        st.info(
            "🚛 The EcoBin is now awaiting collection."
        )


    elif collection_required:

        st.warning(
            "⚠️ Collection is required, but the "
            "WhatsApp alert is currently pending."
        )


    else:

        st.success(
            "🟢 No municipal notification is "
            "currently required."
        )


    st.divider()


    # ========================================================
    # ECOBIN LOCATION
    # ========================================================

    st.header(
        "📍 EcoBin Location"
    )


    st.subheader(
        BIN_NAME
    )


    st.write(
        f"**Location:** {BIN_LOCATION}"
    )


    if saved_status.get(
        "collection_completed",
        False
    ):

        st.success(
            "✅ Collection at this EcoBin "
            "has been completed."
        )


    elif whatsapp_alert_sent:

        st.success(
            "📡 EcoBin location has been included "
            "in the WhatsApp collection alert."
        )


    elif collection_required:

        st.warning(
            "📍 Location is ready to be shared."
        )


    else:

        st.info(
            "📡 Location sharing is on standby."
        )


    st.markdown(
        f"[🗺️ Open EcoBin Location in Google Maps]"
        f"({GOOGLE_MAPS_LINK})"
    )


    st.divider()


    # ========================================================
    # SMART COLLECTION WORKFLOW
    # ========================================================

    st.header(
        "🔄 Smart Collection Workflow"
    )


    workflow_col1, workflow_col2, workflow_col3 = (
        st.columns(3)
    )


    with workflow_col1:

        st.markdown(
            """
            <div class="workflow-card">
                <h3>1️⃣ Bin Monitoring</h3>
                <p>
                EcoBin monitors wet and dry waste levels.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


    with workflow_col2:

        st.markdown(
            """
            <div class="workflow-card">
                <h3>2️⃣ Smart Analysis</h3>
                <p>
                The system analyses bin levels
                and overflow risk.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


    with workflow_col3:

        st.markdown(
            """
            <div class="workflow-card">
                <h3>3️⃣ WhatsApp Alert</h3>
                <p>
                A collection alert is automatically
                sent when required.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


    st.write("")


    workflow_col4, workflow_col5, workflow_col6 = (
        st.columns(3)
    )


    with workflow_col4:

        st.markdown(
            """
            <div class="workflow-card">
                <h3>4️⃣ Location Sharing</h3>
                <p>
                The EcoBin Google Maps location
                is shared with the officer.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


    with workflow_col5:

        st.markdown(
            """
            <div class="workflow-card">
                <h3>5️⃣ Waste Collection</h3>
                <p>
                The collection team empties
                or replaces the full bin.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


    with workflow_col6:

        st.markdown(
            """
            <div class="workflow-card">
                <h3>6️⃣ Monitoring Resumes</h3>
                <p>
                EcoBin resumes monitoring
                after collection completion.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


    st.divider()


    # ========================================================
    # BIN FILLING RATES
    # ========================================================

    st.header(
        "📈 Bin Filling Rates"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "💧 Wet Bin Filling Rate",
            f"{wet_filling_rate:.2f}% per hour"
        )


    with col2:

        st.metric(
            "📦 Dry Bin Filling Rate",
            f"{dry_filling_rate:.2f}% per hour"
        )


    st.divider()


    # ========================================================
    # OVERFLOW PREDICTION
    # ========================================================

    st.header(
        "⏳ Overflow Prediction"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.subheader(
            "💧 Wet Bin"
        )


        if saved_status.get(
            "collection_completed",
            False
        ):

            st.success(
                "Bin serviced. Monitoring resumed."
            )


        elif wet_overflow_time is not None:

            st.metric(
                "Estimated Time Until Overflow",
                f"{float(wet_overflow_time):.2f} hours"
            )


        else:

            st.info(
                "Overflow prediction is "
                "currently unavailable."
            )


    with col2:

        st.subheader(
            "📦 Dry Bin"
        )


        if saved_status.get(
            "collection_completed",
            False
        ):

            st.success(
                "Bin serviced. Monitoring resumed."
            )


        elif dry_overflow_time is not None:

            st.metric(
                "Estimated Time Until Overflow",
                f"{float(dry_overflow_time):.2f} hours"
            )


        else:

            st.info(
                "Overflow prediction is "
                "currently unavailable."
            )


# ============================================================
# ANALYTICS PAGE
# ============================================================

elif selected_page == "📊 Analytics":

    st.title(
        "📊 EcoBin Analytics"
    )


    st.caption(
        "Historical waste monitoring trends "
        "and latest Firebase analysis"
    )


    st.divider()


    # ========================================================
    # LIVE FIREBASE STATUS
    # ========================================================

    st.header(
        "🔥 Latest Live EcoBin Status"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "💧 Current Wet Level",
            f"{wet_level:.1f}%"
        )


    with col2:

        st.metric(
            "📦 Current Dry Level",
            f"{dry_level:.1f}%"
        )


    with col3:

        st.metric(
            "⚠️ Current Urgency",
            urgency
        )


    st.divider()


    # ========================================================
    # HISTORICAL CSV ANALYTICS
    # ========================================================

    if not df.empty:

        chart_data = df.copy()


        chart_data = chart_data.sort_values(
            by="Date and Time"
        )


        chart_data = chart_data.set_index(
            "Date and Time"
        )


        st.header(
            "📈 Historical Bin Level Trends"
        )


        st.line_chart(
            chart_data[
                [
                    "Current Wet Level",
                    "Current Dry Level"
                ]
            ],
            use_container_width=True
        )


        st.divider()


        st.header(
            "📉 Historical Filling Rate Analysis"
        )


        st.line_chart(
            chart_data[
                [
                    "Wet Filling Rate",
                    "Dry Filling Rate"
                ]
            ],
            use_container_width=True
        )


        st.divider()


        # ====================================================
        # WASTE STATISTICS
        # ====================================================

        st.header(
            "♻️ Waste Statistics"
        )


        classification_counts = (
            df["Classification"]
            .astype(str)
            .str.upper()
            .value_counts()
        )


        total_items = len(df)


        wet_items = classification_counts.get(
            "WET",
            0
        )


        dry_items = classification_counts.get(
            "DRY",
            0
        )


        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "🗑️ Total Waste Items",
                total_items
            )


        with col2:

            st.metric(
                "💧 Wet Waste Items",
                wet_items
            )


        with col3:

            st.metric(
                "📦 Dry Waste Items",
                dry_items
            )


        st.subheader(
            "📊 Waste Classification Distribution"
        )


        st.bar_chart(
            classification_counts,
            use_container_width=True
        )


    else:

        st.info(
            "No historical CSV records are "
            "currently available."
        )


    st.divider()


    # ========================================================
    # LATEST FIREBASE ANALYSIS
    # ========================================================

    st.header(
        "🤖 Latest EcoBin Analysis"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "Latest Waste Item",
            waste_item.title()
        )


        st.metric(
            "Waste Classification",
            classification
        )


    with col2:

        st.metric(
            "Collection Priority",
            collection_priority
        )


        st.metric(
            "Urgency",
            urgency
        )


    st.subheader(
        "🧠 Decision Reason"
    )


    st.info(
        decision_reason
    )


    st.subheader(
        "✅ Recommended Action"
    )


    if urgency in [
        "CRITICAL",
        "HIGH"
    ]:

        st.warning(
            recommended_action
        )


    else:

        st.success(
            recommended_action
        )


    st.divider()


    # ========================================================
    # LATEST NOTIFICATION STATUS
    # ========================================================

    st.header(
        "📱 Latest Notification Status"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "WhatsApp Notification",
            notification_status
        )


    with col2:

        st.metric(
            "Collection Status",
            collection_status
        )


    with col3:

        st.metric(
            "Location Status",
            location_status
        )


# ============================================================
# DATA HISTORY PAGE
# ============================================================

elif selected_page == "📋 Data History":

    st.title(
        "📋 EcoBin Data History"
    )


    st.caption(
        "Historical records generated "
        "by the EcoBin AI Agent"
    )


    st.divider()


    if df.empty:

        st.info(
            "No historical CSV records "
            "are currently available."
        )


    else:

        # ====================================================
        # DATA SUMMARY
        # ====================================================

        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "📊 Total Records",
                len(df)
            )


        with col2:

            wet_records = len(
                df[
                    df["Classification"]
                    .astype(str)
                    .str.upper() == "WET"
                ]
            )


            st.metric(
                "💧 Wet Waste Records",
                wet_records
            )


        with col3:

            dry_records = len(
                df[
                    df["Classification"]
                    .astype(str)
                    .str.upper() == "DRY"
                ]
            )


            st.metric(
                "📦 Dry Waste Records",
                dry_records
            )


        st.divider()


        # ====================================================
        # FILTER RECORDS
        # ====================================================

        st.header(
            "🔍 Filter Records"
        )


        filter_option = st.selectbox(
            "Select Waste Classification",
            [
                "ALL",
                "WET",
                "DRY"
            ]
        )


        if filter_option == "ALL":

            filtered_data = df.copy()


        else:

            filtered_data = df[
                df["Classification"]
                .astype(str)
                .str.upper() == filter_option
            ].copy()


        filtered_data = filtered_data.sort_values(
            by="Date and Time",
            ascending=False
        )


        # ====================================================
        # DISPLAY DATA
        # ====================================================

        st.header(
            "📋 EcoBin Records"
        )


        st.dataframe(
            filtered_data,
            use_container_width=True,
            hide_index=True
        )


        st.divider()


        # ====================================================
        # EXPORT DATA
        # ====================================================

        st.header(
            "⬇️ Export EcoBin Data"
        )


        csv_data = filtered_data.to_csv(
            index=False
        ).encode(
            "utf-8"
        )


        st.download_button(
            label="⬇️ Download EcoBin Data as CSV",
            data=csv_data,
            file_name="ecobin_dashboard_data.csv",
            mime="text/csv",
            use_container_width=True
        )
        
# ============================================================
# ECOBIN AI DASHBOARD
# PART 4 OF 4
# Collection Management, System Status and Footer
# ============================================================


# ============================================================
# COLLECTION MANAGEMENT PAGE
# ============================================================

elif selected_page == "🚛 Collection Management":

    st.title(
        "🚛 EcoBin Collection Management"
    )

    st.caption(
        "Live Firebase monitoring, WhatsApp alerts, "
        "location sharing and collection workflow"
    )

    st.divider()


    # ========================================================
    # FIREBASE STATUS
    # ========================================================

    if firebase_data:

        st.success(
            "🔥 Live data connected through "
            "Firebase Realtime Database"
        )

    else:

        st.warning(
            "⚠️ Firebase unavailable. "
            "Using local CSV fallback data."
        )


    st.divider()


    # ========================================================
    # CURRENT COLLECTION STATUS
    # ========================================================

    st.header(
        "📊 Current Collection Status"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "🚚 Collection Priority",
            collection_priority
        )


    with col2:

        st.metric(
            "⚠️ Urgency",
            urgency
        )


    with col3:

        st.metric(
            "🗑️ Highest Bin Level",
            f"{highest_level:.1f}%"
        )


    st.divider()


    # ========================================================
    # MUNICIPAL OFFICER NOTIFICATION
    # ========================================================

    st.header(
        "📱 Municipal Officer Notification"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "📨 Notification",
            notification_status
        )


    with col2:

        st.metric(
            "🚛 Collection",
            collection_status
        )


    with col3:

        st.metric(
            "📍 Location",
            location_status
        )


    if saved_status.get(
        "collection_completed",
        False
    ):

        st.success(
            "✅ Waste collection has been "
            "completed successfully."
        )


        if saved_status.get(
            "last_collection_time",
            ""
        ):

            st.info(
                f"🕒 Last Collection Time: "
                f"{saved_status['last_collection_time']}"
            )


        st.success(
            "🟢 EcoBin monitoring is ready "
            "to continue."
        )


    elif whatsapp_alert_sent:

        st.success(
            "✅ The WhatsApp collection alert "
            "was successfully sent."
        )


        st.info(
            "📍 The Google Maps location was "
            "included in the WhatsApp message."
        )


        st.warning(
            "🚛 Current Status: Awaiting Collection"
        )


    elif collection_required:

        st.warning(
            "⚠️ The bin requires collection and "
            "the WhatsApp alert is pending."
        )


    else:

        st.success(
            "🟢 No collection notification is "
            "currently required."
        )


    st.divider()


    # ========================================================
    # COLLECTION LOCATION
    # ========================================================

    st.header(
        "📍 Collection Location"
    )


    st.markdown(
        f"""
        <div class="ecobin-card">

        <h3>♻️ {BIN_NAME}</h3>

        <p>
        <b>Bin ID:</b>
        {BIN_ID}
        </p>

        <p>
        <b>Location:</b>
        {BIN_LOCATION}
        </p>

        <p>
        <b>Collection Priority:</b>
        {collection_priority}
        </p>

        <p>
        <b>Urgency:</b>
        {urgency}
        </p>

        <p>
        <b>Notification:</b>
        {notification_status}
        </p>

        <p>
        <b>Collection Status:</b>
        {collection_status}
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )


    st.markdown(
        f"[🗺️ Open EcoBin Location in Google Maps]"
        f"({GOOGLE_MAPS_LINK})"
    )


    st.divider()


    # ========================================================
    # COLLECTION WORKFLOW STATUS
    # ========================================================

    st.header(
        "🔄 Collection Workflow Status"
    )


    if saved_status.get(
        "collection_completed",
        False
    ):

        current_stage = (
            "✅ Collection Completed"
        )


    elif whatsapp_alert_sent:

        current_stage = (
            "🚛 Awaiting Municipal Collection"
        )


    elif urgency == "CRITICAL":

        current_stage = (
            "🚨 Immediate Collection Required"
        )


    elif urgency == "HIGH":

        current_stage = (
            "📨 Collection Should Be Scheduled"
        )


    elif urgency == "MEDIUM":

        current_stage = (
            "👁️ Monitoring Bin Levels"
        )


    else:

        current_stage = (
            "🟢 Normal Operation"
        )


    st.metric(
        "Current Workflow Stage",
        current_stage
    )


    st.divider()


    # ========================================================
    # SMART COLLECTION PROCESS
    # ========================================================

    st.header(
        "🚛 Smart Collection Process"
    )


    st.markdown(
        """
        **1️⃣ EcoBin Monitors Waste Levels**

        ⬇️

        **2️⃣ Live Data is Sent to Firebase**

        ⬇️

        **3️⃣ Dashboard Reads the Latest Firebase Data**

        ⬇️

        **4️⃣ Bin Reaches Critical Level**

        ⬇️

        **5️⃣ WhatsApp Alert is Automatically Sent**

        ⬇️

        **6️⃣ Municipal Officer Receives Alert and Location**

        ⬇️

        **7️⃣ Collection Team Travels to EcoBin**

        ⬇️

        **8️⃣ Municipal Worker Scans the EcoBin QR Code**

        ⬇️

        **9️⃣ Worker Empties the EcoBin**

        ⬇️

        **🔟 Worker Confirms Collection Completion**

        ⬇️

        **1️⃣1️⃣ Firebase Collection Status is Updated**

        ⬇️

        **1️⃣2️⃣ EcoBin Monitoring Continues**
        """
    )


    st.divider()


    # ========================================================
    # COLLECTION COMPLETION STATUS
    # ========================================================

    st.header(
        "✅ Collection Completion"
    )


    if saved_status.get(
        "collection_completed",
        False
    ):

        st.success(
            "✅ Collection Completed Successfully!"
        )


        if saved_status.get(
            "last_collection_time",
            ""
        ):

            st.info(
                f"🕒 Completed At: "
                f"{saved_status['last_collection_time']}"
            )


        st.success(
            "🟢 EcoBin monitoring can now continue."
        )


        st.info(
            "🔥 The collection completion status "
            "has also been sent to Firebase."
        )


    elif whatsapp_alert_sent or collection_required:

        st.warning(
            "🚛 The EcoBin is currently "
            "awaiting collection."
        )


        st.info(
            "📱 After emptying the bin, the municipal "
            "worker can scan the EcoBin QR code and "
            "confirm collection completion."
        )


    else:

        st.success(
            "🟢 No active collection request."
        )


    st.divider()


    # ========================================================
    # QR COLLECTION SYSTEM
    # ========================================================

    st.header(
        "📱 EcoBin QR Collection System"
    )


    st.info(
        "Each EcoBin can have a unique QR code. "
        "When the municipal worker scans the QR code, "
        "the worker collection interface opens directly."
    )


    st.markdown(
        f"""
        **Current Prototype Bin**

        🆔 Bin ID: `{BIN_ID}`

        📍 Location: `{BIN_LOCATION}`

        🚛 Current Status: `{collection_status}`
        """
    )


    st.divider()


    # ========================================================
    # FUTURE HARDWARE OPERATION
    # ========================================================

    st.header(
        "🔌 Future Hardware Operation"
    )


    st.info(
        "In the final EcoBin hardware system, "
        "the camera and ultrasonic sensors will "
        "automatically provide waste classification "
        "and bin-level readings. The EcoBin AI Agent "
        "will send the latest readings to Firebase, "
        "and the Streamlit dashboard will display "
        "the updated Firebase data."
    )


# ============================================================
# SYSTEM STATUS PAGE
# ============================================================

elif selected_page == "⚙️ System Status":

    st.title(
        "⚙️ EcoBin System Status"
    )


    st.caption(
        "AI modules, Firebase live data, notifications, "
        "QR collection and hardware integration status"
    )


    st.divider()


    # ========================================================
    # SOFTWARE SYSTEM
    # ========================================================

    st.header(
        "🖥️ Software System"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.success(
            "🟢 AI Agent\n\n"
            "Operational"
        )


    with col2:

        st.success(
            "🟢 Streamlit Dashboard\n\n"
            "Operational"
        )


    with col3:

        if firebase_data:

            st.success(
                "🟢 Firebase Database\n\n"
                "Connected"
            )

        else:

            st.warning(
                "🟡 Firebase Database\n\n"
                "Unavailable"
            )


    st.divider()


    # ========================================================
    # DATA STORAGE SYSTEM
    # ========================================================

    st.header(
        "💾 Data Storage System"
    )


    col1, col2 = st.columns(2)


    with col1:

        if firebase_data:

            st.success(
                "🔥 Firebase Realtime Database\n\n"
                "Live Data Active"
            )

        else:

            st.warning(
                "🔥 Firebase Realtime Database\n\n"
                "Connection Unavailable"
            )


    with col2:

        if not df.empty:

            st.success(
                "📊 CSV Historical Storage\n\n"
                "Operational"
            )

        else:

            st.info(
                "📊 CSV Historical Storage\n\n"
                "No Records Available"
            )


    st.divider()


    # ========================================================
    # AI AND SMART FEATURES
    # ========================================================

    st.header(
        "🧠 AI & Smart Features"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.success(
            "🟢 Gemini Waste Classification\n\n"
            "Active"
        )


        st.success(
            "🟢 Overflow Prediction\n\n"
            "Active"
        )


        st.success(
            "🟢 Smart Alert System\n\n"
            "Active"
        )


    with col2:

        st.success(
            "🟢 Collection Priority\n\n"
            "Active"
        )


        st.success(
            "🟢 Dashboard Analytics\n\n"
            "Active"
        )


        st.success(
            "🟢 Duplicate Alert Prevention\n\n"
            "Active"
        )


    st.divider()


    # ========================================================
    # QR COLLECTION SYSTEM
    # ========================================================

    st.header(
        "📱 QR Collection System"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.success(
            "🟢 EcoBin QR Code\n\n"
            "Active"
        )


    with col2:

        st.success(
            "🟢 Worker Interface\n\n"
            "Active"
        )


    with col3:

        if saved_status.get(
            "collection_completed",
            False
        ):

            st.success(
                "🟢 Collection Status\n\n"
                "Completed"
            )


        else:

            st.info(
                "⚪ Collection Status\n\n"
                "Monitoring"
            )


    st.divider()


    # ========================================================
    # WHATSAPP NOTIFICATION SYSTEM
    # ========================================================

    st.header(
        "📱 WhatsApp Notification System"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.success(
            "🟢 Twilio WhatsApp\n\n"
            "Connected"
        )


    with col2:

        if whatsapp_alert_sent:

            st.success(
                "🟢 Latest Alert\n\n"
                "Successfully Sent"
            )


        else:

            st.info(
                "⚪ Latest Alert\n\n"
                "No Active Alert"
            )


    with col3:

        if whatsapp_alert_sent:

            st.success(
                "🟢 Google Maps Location\n\n"
                "Shared"
            )


        else:

            st.info(
                "⚪ Google Maps Location\n\n"
                "Standby"
            )


    if whatsapp_alert_sent:

        st.success(
            "✅ The latest critical collection alert "
            "and Google Maps location were sent."
        )


    else:

        st.info(
            "The WhatsApp notification system is "
            "ready. An alert will be sent when a "
            "bin reaches the critical threshold."
        )


    st.divider()


    # ========================================================
    # CURRENT ALERT STATE
    # ========================================================

    st.header(
        "🚨 Current Alert State"
    )


    col1, col2 = st.columns(2)


    with col1:

        if wet_alert_sent:

            st.warning(
                "💧 Wet Bin\n\n"
                "WhatsApp Alert Active"
            )


        else:

            st.success(
                "💧 Wet Bin\n\n"
                "No Active Alert"
            )


    with col2:

        if dry_alert_sent:

            st.warning(
                "📦 Dry Bin\n\n"
                "WhatsApp Alert Active"
            )


        else:

            st.success(
                "📦 Dry Bin\n\n"
                "No Active Alert"
            )


    st.divider()


    # ========================================================
    # HARDWARE INTEGRATION
    # ========================================================

    st.header(
        "🔌 Hardware Integration"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.warning(
            "🟡 Camera Module\n\n"
            "Currently Simulated"
        )


    with col2:

        st.warning(
            "🟡 Wet Bin Sensor\n\n"
            "Currently Simulated"
        )


    with col3:

        st.warning(
            "🟡 Dry Bin Sensor\n\n"
            "Currently Simulated"
        )


    st.divider()


    # ========================================================
    # CURRENT PROTOTYPE FLOW
    # ========================================================

    st.header(
        "🔄 Current Working Prototype Flow"
    )


    st.markdown(
        """
        **Manual Waste Input**

        ⬇️

        **Gemini AI Waste Classification**

        ⬇️

        **Manual Bin Level Simulation**

        ⬇️

        **Overflow Prediction and Collection Decision**

        ⬇️

        **Automatic WhatsApp Alert**

        ⬇️

        **Latest EcoBin Data Sent to Firebase**

        ⬇️

        **Streamlit Dashboard Reads Firebase Data**

        ⬇️

        **Municipal Worker Reaches EcoBin**

        ⬇️

        **Worker Scans EcoBin QR Code**

        ⬇️

        **Worker Empties the EcoBin**

        ⬇️

        **Worker Confirms Collection**

        ⬇️

        **Firebase Collection Status Updates**

        ⬇️

        **EcoBin Monitoring Continues**
        """
    )


    st.divider()


    # ========================================================
    # FINAL HARDWARE FLOW
    # ========================================================

    st.header(
        "🚀 Final Hardware System Flow"
    )


    st.markdown(
        """
        **Waste is Thrown into EcoBin**

        ⬇️

        **Camera Automatically Captures Waste**

        ⬇️

        **AI Classifies Wet or Dry Waste**

        ⬇️

        **Servo Mechanism Segregates Waste**

        ⬇️

        **Ultrasonic Sensors Measure Bin Levels**

        ⬇️

        **EcoBin AI Agent Processes Sensor Data**

        ⬇️

        **Latest Data is Sent to Firebase**

        ⬇️

        **Streamlit Dashboard Displays Live Data**

        ⬇️

        **EcoBin Predicts Overflow Time**

        ⬇️

        **Collection Priority is Generated**

        ⬇️

        **WhatsApp Alert and Location are Sent**

        ⬇️

        **Municipal Collection Team Reaches EcoBin**

        ⬇️

        **Worker Scans the EcoBin QR Code**

        ⬇️

        **Worker Empties the Full Bin**

        ⬇️

        **Worker Confirms Collection**

        ⬇️

        **Firebase Collection Status Updates**

        ⬇️

        **Sensors Detect New Bin Levels**

        ⬇️

        **EcoBin Resumes Continuous Monitoring**
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()


st.markdown(
    """
    <div style="
        text-align: center;
        color: #888888;
        padding: 20px;
    ">

    <b>♻️ EcoBin AI</b>

    <br>

    Smart AI-Powered Waste Management System

    <br><br>

    Gemini AI |
    Firebase Realtime Database |
    Predictive Analytics |
    WhatsApp Alerts |
    Google Maps Location |
    QR Collection System

    </div>
    """,
    unsafe_allow_html=True
)
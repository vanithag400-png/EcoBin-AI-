import requests


# ============================================================
# FIREBASE DATABASE URL
# ============================================================

FIREBASE_DATABASE_URL = (
    "https://ecobin-ai-e5f59-default-rtdb."
    "asia-southeast1.firebasedatabase.app/"
)


# ============================================================
# UPDATE FIREBASE
# ============================================================

def update_firebase(data):

    url = (
        FIREBASE_DATABASE_URL.rstrip("/")
        + "/ecobin/current_status.json"
    )

    try:

        response = requests.put(
            url,
            json=data
        )

        if response.status_code == 200:

            print(
                "Firebase updated successfully!"
            )

            return True

        else:

            print(
                "Firebase update failed:",
                response.text
            )

            return False

    except Exception as error:

        print(
            "Firebase connection error:",
            error
        )

        return False


# ============================================================
# READ FIREBASE DATA
# ============================================================

def get_firebase_data():

    url = (
        FIREBASE_DATABASE_URL.rstrip("/")
        + "/ecobin/current_status.json"
    )

    try:

        response = requests.get(url)

        if response.status_code == 200:

            data = response.json()

            if data is None:

                return {}

            return data

        else:

            print(
                "Failed to read Firebase:",
                response.text
            )

            return {}

    except Exception as error:

        print(
            "Firebase connection error:",
            error
        )

        return {}
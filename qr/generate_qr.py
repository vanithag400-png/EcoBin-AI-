import qrcode
from pathlib import Path

# =====================================
# PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FOLDER = BASE_DIR / "qr_codes"

OUTPUT_FOLDER.mkdir(exist_ok=True)

# =====================================
# ECOBIN INFORMATION
# =====================================

BIN_ID = "ECOBIN-001"

BIN_NAME = "EcoBin Smart Waste Unit"

LOCATION = "Sri Venkateshwara College of Engineering"

# =====================================
# DEPLOYED ECOBIN DASHBOARD URL
# =====================================

WORKER_APP = "https://ecobin-collection-worker.streamlit.app"

# =====================================
# QR CONTENT
# =====================================

# When the municipal officer scans the QR code,
# the deployed EcoBin dashboard will open.

qr_text = WORKER_APP 

# =====================================
# GENERATE QR CODE
# =====================================

qr = qrcode.QRCode(
    version=2,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=10,
    border=4,
)

qr.add_data(qr_text)

qr.make(fit=True)

img = qr.make_image(
    fill_color="black",
    back_color="white"
)

# =====================================
# SAVE QR IMAGE
# =====================================

output_file = OUTPUT_FOLDER / f"{BIN_ID}.png"

img.save(output_file)

# =====================================
# SUCCESS MESSAGE
# =====================================

print("===================================")
print(" EcoBin QR Code Generated")
print("===================================")
print("Bin ID:", BIN_ID)
print("Bin Name:", BIN_NAME)
print("Location:", LOCATION)
print("QR Destination:", WORKER_APP)
print("Saved to:", output_file)
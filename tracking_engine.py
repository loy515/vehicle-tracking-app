import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json
import os

# --- Configuration ---
SHEET_NAME = 'FleetIntel_DB'
WORKSHEET_NAME = 'ShipmentRegistry'

def _get_sheet():
    """
    Builds credentials dynamically from environment variables, which is the
    professional and secure way to handle secrets in a cloud environment like Render.
    This avoids all file corruption issues from copy-pasting.
    """
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']

    # On Render, this will read the GCP_PRIVATE_KEY environment variable you create.
    # For local testing, it falls back to reading your local JSON file.
    private_key_from_env = os.getenv('GCP_PRIVATE_KEY')
    
    if private_key_from_env:
        # --- THIS CODE RUNS ON RENDER ---
        print("Authenticating using environment variables...")
        private_key = private_key_from_env.replace('\\n', '\n')
        creds_dict = {
            "type": "service_account",
            "project_id": "gen-lang-client-0705103139",
            "private_key_id": "65f702c15d24d801bf198358dbb621daf4f8fed5",
            "private_key": private_key,
            "client_email": "id-team-recuitment@gen-lang-client-0705103139.iam.gserviceaccount.com",
            "client_id": "113085852450615617754",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/id-team-recuitment%40gen-lang-client-0705103139.iam.gserviceaccount.com"
        }
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    else:
        # --- THIS CODE RUNS ON YOUR LOCAL PC ---
        print("Authenticating using local service-account-key.json file...")
        creds = ServiceAccountCredentials.from_json_keyfile_name('service-account-key.json', scope)

    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).worksheet(WORKSHEET_NAME)
    return sheet

def get_shipment_details(shipment_id: str) -> dict | None:
    """Fetches all details for a given shipment ID from the Google Sheet."""
    try:
        sheet = _get_sheet()
        cell = sheet.find(shipment_id, in_column=1)
        if not cell:
            print(f"Shipment ID '{shipment_id}' not found in sheet.")
            return None

        headers = sheet.row_values(1)
        values = sheet.row_values(cell.row)
        shipment_data = dict(zip(headers, values))

        for key in ['LocationHistory', 'CommunicationLog']:
            if key in shipment_data and isinstance(shipment_data[key], str) and shipment_data[key].strip():
                try:
                    shipment_data[key] = json.loads(shipment_data[key])
                except json.JSONDecodeError:
                    shipment_data[key] = []
            else:
                shipment_data[key] = []
        
        return shipment_data
    except Exception as e:
        print(f"CRITICAL ERROR fetching shipment details: {e}")
        return None

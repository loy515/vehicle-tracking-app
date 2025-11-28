import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json

# --- Configuration ---
SCOPE = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
CREDS_FILE = 'service-account-key.json'
SHEET_NAME = 'FleetIntel_DB'       # As specified
WORKSHEET_NAME = 'ShipmentRegistry' # As specified

def _get_sheet():
    """Helper function to authorize and get the specific worksheet."""
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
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

        # Deserialize JSON fields safely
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

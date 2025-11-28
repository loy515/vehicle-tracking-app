import os
from flask import Flask, render_template, request, redirect, url_for
import tracking_engine
import gemini_client
import json

# Vercel-specific configuration to locate the templates and static folders
template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

@app.route('/')
def index():
    """Renders the professional landing page."""
    return render_template('index.html')

@app.route('/track', methods=['POST'])
def track_shipment():
    """Handles shipment tracking requests and displays results."""
    shipment_id = request.form.get('shipment_id')
    if not shipment_id:
        return render_template('not_found.html', message="Shipment ID cannot be empty.")

    shipment_data = tracking_engine.get_shipment_details(shipment_id)
    
    if shipment_data:
        verified_address = gemini_client.get_verified_address(shipment_data.get('RecipientAddress', ''))
        
        return render_template(
            'tracking_result.html',
            shipment=shipment_data,
            shipment_json=json.dumps(shipment_data),
            verified_address=verified_address,
            api_key=gemini_client.get_google_maps_api_key()
        )
    else:
        return render_template('not_found.html', shipment_id=shipment_id)

# The /update routes are kept for future use as per the project plan
@app.route('/update/<shipment_id>')
def update_location_form(shipment_id):
    shipment = tracking_engine.get_shipment_details(shipment_id)
    return render_template('update_form.html', shipment=shipment) if shipment else redirect(url_for('index'))

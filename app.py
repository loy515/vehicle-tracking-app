from flask import Flask, render_template, request, redirect, url_for
import tracking_engine
import gemini_client
import json

app = Flask(__name__)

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
        # Use Gemini to get a structured address for the new UI
        verified_address = gemini_client.get_verified_address(shipment_data.get('RecipientAddress', ''))
        
        return render_template(
            'tracking_result.html',
            shipment=shipment_data,
            shipment_json=json.dumps(shipment_data), # For JavaScript map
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

if __name__ == '__main__':
    app.run(debug=True)

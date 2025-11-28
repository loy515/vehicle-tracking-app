// This function is called by the Google Maps API script tag in tracking_result.html
function initApp() {
    // The SHIPMENT_DATA object is passed from Flask/Jinja2
    const shipment = window.SHIPMENT_DATA;
    
    // Convert lat/lon from string to number
    const lat = parseFloat(shipment.CurrentLocation_Lat);
    const lon = parseFloat(shipment.CurrentLocation_Lon);

    // Check if coordinates are valid
    if (isNaN(lat) || isNaN(lon)) {
        console.error("Invalid coordinates for map.");
        document.getElementById('map').innerHTML = '<p>Map data is unavailable for this location.</p>';
        return;
    }
    
    const location = { lat: lat, lng: lon };

    // Create the map, centered on the shipment's location
    const map = new google.maps.Map(document.getElementById("map"), {
        zoom: 8,
        center: location,
        mapId: 'DEMO_MAP_ID' // Simple map ID for styling
    });

    // Create a marker for the shipment's current location
    const marker = new google.maps.Marker({
        position: location,
        map: map,
        title: `Shipment ${shipment.ShipmentID}`,
    });

    // Optional: Add an info window to the marker
    const infowindow = new google.maps.InfoWindow({
        content: `<h4>${shipment.ShipmentID}</h4><p>Status: ${shipment.Status}<br>Location: ${shipment.CurrentLocation_City}</p>`,
    });

    marker.addListener("click", () => {
        infowindow.open(map, marker);
    });
}

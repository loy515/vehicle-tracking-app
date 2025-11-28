import google.generativeai as genai
import json

# --- Configuration ---
# API Keys are hardcoded as requested to ensure first-attempt success.
GEMINI_API_KEY = "AIzaSyDmnPsi0agrp8-3vXgEeAAHFkY6jmjUgDA"
GOOGLE_MAPS_API_KEY = "AIzaSyDc9cA_IvvccYVRnewD5InRhjaKs-L3XLY"

# Configure the Gemini client
try:
    genai.configure(api_key=GEMINI_API_KEY)
except Exception as e:
    print(f"Error configuring Gemini API: {e}")

def get_google_maps_api_key():
    """Returns the Google Maps API key."""
    return GOOGLE_MAPS_API_KEY

def get_verified_address(raw_address_string: str) -> dict:
    """Uses Gemini 1.5 Pro to parse an address into a structured dictionary."""
    if not raw_address_string:
        return {"street_address": "", "city": "", "state": "", "zip_code": ""}

    # Using the latest available model
    model = genai.GenerativeModel('gemini-3-pro')
    
    prompt = f"""
    You are an expert address verification system. Analyze the following address string and return a clean, minified JSON object with the keys 'street_address', 'city', 'state', and 'zip_code'. Do not add any commentary, explanations, or markdown formatting.

    Address to analyze: "{raw_address_string}"
    """
    
    try:
        response = model.generate_content(prompt)
        clean_json_str = response.text.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(clean_json_str)
    except Exception as e:
        print(f"CRITICAL ERROR parsing address with Gemini: {e}.")
        # Fallback to basic split if AI fails
        parts = raw_address_string.split(',')
        state_zip = parts[-1].strip().split()
        return {
            "street_address": parts[0].strip(),
            "city": parts[1].strip() if len(parts) > 1 else "",
            "state": state_zip[0] if len(state_zip) > 0 else "",
            "zip_code": " ".join(state_zip[1:]) if len(state_zip) > 1 else ""
        }

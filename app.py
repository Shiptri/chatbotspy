import requests
import json
import os
from flask import Flask, request, jsonify, render_template

# --- Configuration ---
# IMPORTANT: Replace the placeholder below with your actual Gemini API Key.
GEMINI_API_KEY = "AIzaSyBSEFOOAvwS5uMi1JBm-DmBSZpQcQWbxIs"
MODEL_NAME = 'gemini-2.5-flash-preview-05-20'
GEMINI_API_URL = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={GEMINI_API_KEY}'

app = Flask(__name__)

# --- Route to Serve the Frontend ---
@app.route('/')
def index():
    # Flask will look for this file in a 'templates' folder by default.
    return render_template('chatbot_py.html')

# --- Chat API Endpoint (The Secure Proxy) ---
@app.route('/chat', methods=['POST'])
def chat_endpoint():
    # 1. Basic Key Check
    if not GEMINI_API_KEY:
        return jsonify({"error": "Server error: Gemini API Key not configured."}), 500

    # 2. Extract chat history from the browser request body
    try:
        data = request.get_json()
        chat_history = data.get('chatHistory')
    except Exception:
        return jsonify({"error": "Invalid JSON format."}), 400

    if not chat_history:
        return jsonify({"error": "Missing chatHistory in request body."}), 400

    # 3. Construct the payload for the Gemini API
    payload = {
        "contents": chat_history,
    }

    try:
        # 4. Send the request to Google's API
        response = requests.post(
            GEMINI_API_URL,
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload)
        )
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

        # 5. Forward Gemini's successful response back to the browser
        return jsonify(response.json())

    except requests.exceptions.RequestException as e:
        print(f"Server Proxy Error: {e}")
        # Attempt to return the text content from the API error if available
        try:
            error_details = e.response.json()
        except:
            error_details = {"message": str(e)}

        return jsonify({"error": f"Gemini API failed: {error_details.get('message', 'Unknown error')}"}), 502
    except Exception as e:
        print(f"Internal Server Error: {e}")
        return jsonify({"error": "Internal server error during API call."}), 500


# --- Start the Server ---
if __name__ == '__main__':
    # host='0.0.0.0' allows external access (essential when running on a remote server).
    print("-" * 50)
    print("Python Flask Server starting...")
    print("-------------------------------------------------")
    app.run(host='0.0.0.0', debug=True, port=5000)
    print("-------------------------------------------------")


# app.py
from flask import Flask, jsonify, request, send_from_directory
import requests
import os

app = Flask(__name__)

# ----- CONFIGURATION -----
# For local testing, you can replace this with your actual key string.
# For production (hosting), this will read from environment variables.
API_KEY = os.environ.get('YOUTUBE_API_KEY')
if not API_KEY:
    # TEMPORARY FOR LOCAL TESTING: Replace 'YOUR_API_KEY_HERE' with your actual key
    API_KEY = 'AIzaSyAh3Z0HWR1x-6XvujRyN30a7EeuQb-1bWM'  # <--- PASTE YOUR API KEY HERE FOR LOCAL TESTING
    print("WARNING: Using hardcoded API key. For production, set YOUTUBE_API_KEY environment variable.")

YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"

# ----- ROUTES -----

@app.route('/')
def index():
    """Serves the main HTML page."""
    return send_from_directory('.', 'index.html')

@app.route('/search')
def search_videos():
    """Searches for videos based on a query string."""
    query = request.args.get('q')
    if not query:
        return jsonify({"error": "Missing search query 'q'"}), 400

    params = {
        'part': 'snippet',
        'q': query,
        'type': 'video',
        'maxResults': 20,
        'key': API_KEY
    }

    try:
        response = requests.get(f"{YOUTUBE_API_BASE}/search", params=params)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

@app.route('/video_details')
def video_details():
    """Gets details for a specific video (used for title, etc.)."""
    video_id = request.args.get('id')
    if not video_id:
        return jsonify({"error": "Missing video ID 'id'"}), 400

    params = {
        'part': 'snippet,statistics',
        'id': video_id,
        'key': API_KEY
    }

    try:
        response = requests.get(f"{YOUTUBE_API_BASE}/videos", params=params)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

@app.route('/recommendations')
def get_recommendations():
    """
    Simulates YouTube recommendations:
    - If a videoId is provided, returns videos related to that video.
    - If no videoId is provided, returns trending videos (as a homepage).
    """
    video_id = request.args.get('videoId')

    if not video_id:
        # Homepage: fetch trending videos in the US (change regionCode if desired)
        params = {
            'part': 'snippet',
            'chart': 'mostPopular',
            'regionCode': 'US',
            'maxResults': 20,
            'key': API_KEY
        }
        try:
            response = requests.get(f"{YOUTUBE_API_BASE}/videos", params=params)
            response.raise_for_status()
            return jsonify(response.json())
        except requests.exceptions.RequestException as e:
            return jsonify({"error": str(e)}), 500
    else:
        # Related videos based on a specific video ID
        params = {
            'part': 'snippet',
            'type': 'video',
            'maxResults': 20,
            'relatedToVideoId': video_id,
            'key': API_KEY
        }
        try:
            response = requests.get(f"{YOUTUBE_API_BASE}/search", params=params)
            response.raise_for_status()
            return jsonify(response.json())
        except requests.exceptions.RequestException as e:
            return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Run the Flask development server
    app.run(debug=True, host='127.0.0.1', port=5000)
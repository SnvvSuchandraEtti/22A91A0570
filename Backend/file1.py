import os
from flask import Flask, request, jsonify, redirect
import hashlib
import base64
import sqlite3
from datetime import datetime, timezone

# Create a Flask app (this is the web server)
app = Flask(__name__)

DB_PATH = os.environ.get('SNAPURL_DB_PATH', 'urls.db')
PUBLIC_BASE_URL = os.environ.get('PUBLIC_BASE_URL', 'http://127.0.0.1:5055').rstrip('/')

# Set up SQLite database to store URLs
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS urls
                 (short_code TEXT PRIMARY KEY, long_url TEXT, clicks INTEGER, last_accessed TEXT)''')
conn.commit()  # Save the database changes

# Enable lightweight CORS headers for local frontend testing
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = os.environ.get('CORS_ORIGIN', '*')
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

# Root route (shows info when you visit http://127.0.0.1:5055/)
@app.route('/')
def home():
    return jsonify({
        "message": "Welcome to the SnapURL Shortener Microservice",
        "endpoints": {
            "POST /shorten": "Create a short URL from a long URL",
            "GET /urls": "List stored short URLs and click counts",
            "GET /stats/<short_code>": "Retrieve statistics for a short URL",
            "GET /<short_code>": "Redirect to the original URL"
        }
    })

# Function to create a short code from a long URL
def generate_short_code(long_url):
    hash_object = hashlib.sha256(long_url.encode()).digest()
    short_code = base64.urlsafe_b64encode(hash_object).decode().rstrip('=')[:6]
    return short_code

# Endpoint to list all shortened URLs
@app.route('/urls', methods=['GET'])
def list_urls():
    cursor.execute("SELECT short_code, long_url, clicks, last_accessed FROM urls ORDER BY clicks DESC")
    rows = cursor.fetchall()
    return jsonify([
        {
            "short_code": code,
            "short_url": f"{PUBLIC_BASE_URL}/{code}",
            "long_url": long_url,
            "clicks": clicks,
            "last_accessed": last_accessed,
        }
        for code, long_url, clicks, last_accessed in rows
    ])

# Endpoint to create a short URL
@app.route('/shorten', methods=['POST'])
def create_short_url():
    data = request.get_json(silent=True) or {}
    long_url = (data.get('url') or '').strip()
    custom_alias = (data.get('alias') or '').strip()
    if not long_url:
        return jsonify({"error": "URL is required"}), 400
    
    # Check if URL starts with http:// or https://
    if not long_url.startswith(('http://', 'https://')):
        return jsonify({"error": "Invalid URL format; use http:// or https://"}), 400
    
    if custom_alias:
        if not custom_alias.replace('-', '').replace('_', '').isalnum() or not (3 <= len(custom_alias) <= 32):
            return jsonify({"error": "Alias must be 3-32 alphanumeric characters, hyphens, or underscores"}), 400
        short_code = custom_alias
    else:
        short_code = generate_short_code(long_url)

    cursor.execute("SELECT short_code, long_url FROM urls WHERE short_code = ?", (short_code,))
    existing = cursor.fetchone()
    if existing:
        if existing[1] == long_url and not custom_alias:
            return jsonify({
                "short_code": short_code,
                "short_url": f"{PUBLIC_BASE_URL}/{short_code}",
                "existing": True
            }), 200
        return jsonify({"error": "Short code already exists, choose another alias"}), 409
    
    # Save the URL to the database
    cursor.execute("INSERT INTO urls (short_code, long_url, clicks, last_accessed) VALUES (?, ?, ?, ?)",
                  (short_code, long_url, 0, None))
    conn.commit()
    
    short_url = f"{PUBLIC_BASE_URL}/{short_code}"
    return jsonify({"short_code": short_code, "short_url": short_url}), 201

# Endpoint to get statistics for a short URL
@app.route('/stats/<short_code>', methods=['GET'])
def get_stats(short_code):
    cursor.execute("SELECT long_url, clicks, last_accessed FROM urls WHERE short_code = ?", (short_code,))
    result = cursor.fetchone()
    if not result:
        return jsonify({"error": "Short URL not found"}), 404
    
    long_url, clicks, last_accessed = result
    return jsonify({
        "short_code": short_code,
        "short_url": f"{PUBLIC_BASE_URL}/{short_code}",
        "long_url": long_url,
        "clicks": clicks,
        "last_accessed": last_accessed
    })

# Endpoint to redirect from short URL to long URL
@app.route('/<short_code>')
def redirect_url(short_code):
    cursor.execute("SELECT long_url, clicks, last_accessed FROM urls WHERE short_code = ?", (short_code,))
    result = cursor.fetchone()
    if not result:
        return jsonify({"error": "Short URL not found"}), 404
    
    long_url, clicks, _ = result
    cursor.execute("UPDATE urls SET clicks = ?, last_accessed = ? WHERE short_code = ?",
                  (clicks + 1, datetime.now(timezone.utc).isoformat(), short_code))
    conn.commit()
    return redirect(long_url, code=302)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5055'))
    debug = os.environ.get('FLASK_DEBUG', '').lower() in ('1', 'true', 'yes')
    app.run(host='127.0.0.1', port=port, debug=debug)
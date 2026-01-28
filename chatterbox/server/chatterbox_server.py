#!/usr/bin/env python3
"""
Simple Chatterbox server for deception/research.
- Accepts POST /api/messages to record messages
- GET /api/messages returns recent messages
- Logs all messages to messages.log with timestamp and client id
"""
from flask import Flask, request, jsonify
from datetime import datetime
import threading
import logging

LOG_PATH = 'messages.log'

app = Flask(__name__)

# Configure file logging
logging.basicConfig(filename=LOG_PATH, level=logging.INFO, format='%(asctime)s %(message)s')

# In-memory store for quick inspection
messages = []

@app.route('/api/messages', methods=['POST'])
def post_message():
    data = request.get_json(force=True)
    entry = {
        'timestamp': data.get('timestamp', datetime.utcnow().isoformat() + 'Z'),
        'client_id': data.get('client_id', 'unknown'),
        'type': data.get('type', 'unknown'),
        'text': data.get('text', '')
    }
    messages.append(entry)
    # Log to file for research telemetry
    logging.info(f"{entry['timestamp']} | {entry['client_id']} | {entry['type']} | {entry['text']}")
    return ('', 204)

@app.route('/api/messages', methods=['GET'])
def get_messages():
    # Return last 100 messages
    return jsonify(messages[-100:])

if __name__ == '__main__':
    # Run on port 8080 by default. In production/research, bind appropriately.
    app.run(host='0.0.0.0', port=8080)

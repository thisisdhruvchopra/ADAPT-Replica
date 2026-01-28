#!/usr/bin/env python3
"""
Chatterbox client (simulation)
- Periodically sends heartbeats and occasional messages to the chatterbox server
- Intended for research/deception only
- No authentication (legacy realism)
"""
import time
import json
import requests
from datetime import datetime

CONFIG_PATH = 'config.json'

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def heartbeat_loop(cfg):
    server = cfg.get('server_url')
    client_id = cfg.get('client_id')
    interval = cfg.get('heartbeat_interval', 30)
    session = requests.Session()
    while True:
        payload = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'client_id': client_id,
            'type': 'heartbeat',
            'status': 'ok'
        }
        try:
            session.post(f"{server}/api/messages", json=payload, timeout=5)
            print(f"[{datetime.utcnow().isoformat()}] Sent heartbeat from {client_id}")
        except Exception as e:
            print(f"Failed to send heartbeat: {e}")
        # Occasionally send an operational message
        if int(time.time()) % 120 == 0:
            msg = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'client_id': client_id,
                'type': 'note',
                'text': 'Routine maintenance scheduled for Fri. Confirmed by team.'
            }
            try:
                session.post(f"{server}/api/messages", json=msg, timeout=5)
                print(f"[{datetime.utcnow().isoformat()}] Sent note from {client_id}")
            except Exception as e:
                print(f"Failed to send note: {e}")
        time.sleep(interval)

if __name__ == '__main__':
    cfg = load_config()
    heartbeat_loop(cfg)

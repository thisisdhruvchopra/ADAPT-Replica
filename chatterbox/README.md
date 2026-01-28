Chatterbox replica (research/deception)

This directory contains a lightweight Chatterbox server and client used to simulate internal communications for research experiments.

Components:
- server/chatterbox_server.py — Flask app that records messages to `messages.log`
- client/chatterbox_client.py — lightweight client that sends heartbeats and occasional notes
- client/config.json — client configuration (server URL, client id, heartbeat interval)

Safety notes:
- The system intentionally does NOT implement authentication to simulate legacy internal tooling. Do NOT expose this to untrusted networks.
- All tokens in webserver files are decoys and explicitly labeled. Do NOT store real credentials in these files.

How to run locally (developer machine):
- Start the Chatterbox server:

  python chatterbox/server/chatterbox_server.py

- Start a client in a separate terminal:

  python chatterbox/client/chatterbox_client.py

Logs:
- `chatterbox/server/messages.log` contains recorded messages.

Purpose: This replica is a simulation component only; it is not a backdoor.
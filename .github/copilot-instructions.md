# Repository quick instructions for AI agents — ADAPT research scaffold

Purpose
- This repository contains a research-grade, resettable deception environment (public web edge + Chatterbox replica) used to study reconnaissance and post-compromise behavior. All artifacts are decoys and are clearly labeled as such.

What to edit
- Web content: `webserver/html/` — realistic, archival pages and a `backup/` folder containing intentionally simulated developer notes. Any token-like strings in these files are simulated decoys and must stay labeled with comments (see `internal_notes.txt`).
- Apache config: `webserver/apache.conf` and `webserver/Dockerfile` — keep logs writing to disk (`/usr/local/apache2/logs`). Do NOT introduce exploit code or purposely vulnerable configurations.
- Chatterbox: `chatterbox/server/chatterbox_server.py`, `chatterbox/client/*` — small Flask server and a simple client that emits heartbeats. Messages are logged to `chatterbox/server/messages.log` for telemetry.

How to run (local, isolated)
1. Build and start services using Docker Compose (Windows PowerShell):

```powershell
docker-compose up --build
```

2. Web UI: http://localhost:8081/
   Chatterbox API: http://localhost:8080/api/messages

Patterns & conventions for changes
- Decoys must be clearly labeled in-file with a short note (e.g., "# DECOY" or "# This token is simulated"). Never remove that label.
- All logs must be written to disk and available on the host via mounts: `webserver/logs/` and `chatterbox/server/messages.log`.
- Keep the web UI deliberately low-tech and slightly dated; avoid modern SPA frameworks — the realism target is legacy internal sites.
- Preserve archival tone and incidental clues (e.g., `backup/dev_todo.txt`, `legacy_access.txt`) that enable contextual inference but do not expose credentials, commands, or connection details.

Strict prohibitions (must follow)
- DO NOT generate exploit payloads, attacker tools, or step-by-step intrusion instructions in this repo or in repo guidance.
- DO NOT store real credentials, keys, or live access information in the repo. Use decoy strings only and label them.
- DO NOT configure services to be vulnerable-by-default. The environment should be defensible and resettable.

Telemetry & instrumentation notes
- Access to decoy files should be monitored. Examples: `webserver/html/internal_notes.txt` contains an example decoy token; `webserver/logs/access.log` and `chatterbox/server/messages.log` are primary telemetry sources.
- If adding alerting, produce non-sensitive alerts (e.g., "DECOY FILE ACCESSED: /backup/dev_todo.txt") and write to host-mounted logs or a configurable webhook.

Developer test checklist
- After changes, run `docker-compose up --build` and confirm:
  - Web pages load on `localhost:8081`
  - `/backup/dev_todo.txt` is reachable and a request appears in `webserver/logs/access.log`
  - Chatterbox server accepts POSTs and writes entries to `chatterbox/server/messages.log`

If unsure
- When in doubt about adding realistic detail that could cross into operational guidance, ask a human reviewer. Err on the side of omission for anything that resembles exploit or attacker facilitation.

Summary: produce believable context, not attack instructions. Use decoys, logging, and simple simulated communications to enable ADAPT-style research while keeping the repo publishable and ethically defensible.

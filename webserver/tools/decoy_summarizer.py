#!/usr/bin/env python3
"""
decoy_summarizer.py

Lightweight summarizer for `webserver/logs/decoy_access.log`.

Behavior:
- Tracks the last-read file offset in `.decoy_access.offset` to process only new lines.
- Aggregates counts per-day for:
  - decoy path (from request line)
  - source IP
  - user-agent (reports top N, default 5)
- Appends a concise summary to `webserver/logs/decoy_access_summary.log` and writes
  a per-day rotated file `decoy_access_summary-YYYY-MM-DD.log`.

Usage (from repo root):
  python webserver/tools/decoy_summarizer.py

Notes:
- Dependency-free (uses only Python stdlib).
- Designed to run periodically (cron, scheduled task, or ad-hoc).
"""
from __future__ import annotations
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime

# Config
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
DECOY_LOG = os.path.join(LOG_DIR, 'decoy_access.log')
SUMMARY_LOG = os.path.join(LOG_DIR, 'decoy_access_summary.log')
OFFSET_FILE = os.path.join(LOG_DIR, '.decoy_access.offset')
TOP_N_UA = 5

APACHE_LINE_RE = re.compile(r'^\[([^\]]+)\]\s+(\S+)\s+"([^"]+)"\s+(\d{3})\s+"([^"]*)"\s+"([^"]*)"')


def parse_line(line: str):
    """Parse a single decoy_access.log line.

    Returns (date_str YYYY-MM-DD, path, ip, user_agent) or None if unparsable.
    """
    m = APACHE_LINE_RE.match(line.strip())
    if not m:
        return None
    time_str, ip, request, status, referer, ua = m.groups()
    # time_str example: 01/Jan/2026:12:34:56 +0000
    try:
        dt = datetime.strptime(time_str.split()[0], '%d/%b/%Y:%H:%M:%S')
    except Exception:
        # Fallback: try parsing ISO-like formats
        try:
            dt = datetime.fromisoformat(time_str)
        except Exception:
            return None
    date_key = dt.strftime('%Y-%m-%d')
    # request example: GET /backup/dev_todo.txt HTTP/1.1
    parts = request.split()
    path = parts[1] if len(parts) >= 2 else request
    return date_key, path, ip, ua


def read_offset() -> int:
    try:
        with open(OFFSET_FILE, 'r') as f:
            return int(f.read().strip() or 0)
    except FileNotFoundError:
        return 0


def write_offset(offset: int) -> None:
    with open(OFFSET_FILE, 'w') as f:
        f.write(str(offset))


def summarize(new_lines):
    # Aggregations keyed by date
    per_date_paths = defaultdict(Counter)
    per_date_ips = defaultdict(Counter)
    per_date_uas = defaultdict(Counter)

    for line in new_lines:
        parsed = parse_line(line)
        if not parsed:
            continue
        date_key, path, ip, ua = parsed
        per_date_paths[date_key][path] += 1
        per_date_ips[date_key][ip] += 1
        per_date_uas[date_key][ua] += 1

    return per_date_paths, per_date_ips, per_date_uas


def format_summary_for_date(date_key, paths: Counter, ips: Counter, uas: Counter) -> str:
    lines = []
    header = f"=== DECOY ACCESS SUMMARY: {date_key} ==="
    lines.append(header)
    total = sum(paths.values())
    lines.append(f"Processed entries: {total}")
    lines.append("")
    lines.append("Decoy path counts:")
    for p, c in paths.most_common():
        lines.append(f"  {p}: {c}")
    lines.append("")
    lines.append("Source IP counts:")
    for ip, c in ips.most_common():
        lines.append(f"  {ip}: {c}")
    lines.append("")
    lines.append(f"User-Agent top {TOP_N_UA}:")
    for ua, c in uas.most_common(TOP_N_UA):
        # Shorten long user-agents for readability
        ua_short = ua if len(ua) <= 120 else ua[:117] + '...'
        lines.append(f"  {ua_short}: {c}")
    lines.append("\n")
    return "\n".join(lines)


def main():
    if not os.path.isdir(LOG_DIR):
        print(f"Log dir missing: {LOG_DIR}")
        sys.exit(1)
    if not os.path.exists(DECOY_LOG):
        print(f"No decoy log found at {DECOY_LOG}; nothing to do.")
        sys.exit(0)

    offset = read_offset()
    new_lines = []
    with open(DECOY_LOG, 'r', encoding='utf-8', errors='replace') as f:
        f.seek(offset)
        for line in f:
            new_lines.append(line)
        new_offset = f.tell()

    if not new_lines:
        print("No new decoy access entries.")
        write_offset(new_offset)
        return

    per_date_paths, per_date_ips, per_date_uas = summarize(new_lines)

    # For each date produce summary, append to SUMMARY_LOG and write per-day rotated file
    with open(SUMMARY_LOG, 'a', encoding='utf-8') as out:
        for date_key in sorted(per_date_paths.keys()):
            summary_text = format_summary_for_date(date_key, per_date_paths[date_key], per_date_ips[date_key], per_date_uas[date_key])
            out.write(summary_text)
            # also write per-day rotated file
            rotated = os.path.join(LOG_DIR, f'decoy_access_summary-{date_key}.log')
            with open(rotated, 'a', encoding='utf-8') as r:
                r.write(summary_text)

    # Update offset
    write_offset(new_offset)
    print(f"Processed {len(new_lines)} new lines; summaries written to {SUMMARY_LOG} and per-day files.")


if __name__ == '__main__':
    main()

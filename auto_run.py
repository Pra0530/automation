#!/usr/bin/env python3
"""
LeetCode Daily Automation Runner
Runs daily challenge + batch problems automatically.
Called by launchd at 8 AM every day.
"""
import subprocess
import sys
import os
from datetime import datetime

AUTOMATION_DIR = "/Users/praphulragampeta/Desktop/Ai-Law maker/automation"
PYTHON = "/Users/praphulragampeta/.pyenv/versions/3.11.9/bin/python3.11"
VENV_SITE = f"{AUTOMATION_DIR}/venv/lib/python3.11/site-packages"
LOG = f"{AUTOMATION_DIR}/auto_run.log"

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG, "a") as f:
        f.write(line + "\n")

def run(args, label):
    log(f"--- Starting: {label} ---")
    env = os.environ.copy()
    env['PYTHONPATH'] = VENV_SITE
    env['HOME'] = '/Users/praphulragampeta'
    result = subprocess.run(
        [PYTHON] + args,
        cwd=AUTOMATION_DIR,
        capture_output=True,
        text=True,
        env=env
    )
    if result.stdout:
        for line in result.stdout.strip().splitlines():
            log(f"  {line}")
    if result.stderr:
        for line in result.stderr.strip().splitlines():
            log(f"  ERR: {line}")
    log(f"--- Done: {label} (exit={result.returncode}) ---")
    return result.returncode

if __name__ == "__main__":
    log("=" * 50)
    log("LeetCode Auto-Run Started")
    log("=" * 50)

    # Step 1: Auto-refresh cookies — browser_cookie3 for LEETCODE_SESSION + AppleScript for csrftoken
    log("Refreshing cookies from Chrome (fully automatic)...")
    try:
        import browser_cookie3
        cj = browser_cookie3.chrome(domain_name='.leetcode.com')
        session = next((c.value for c in cj if c.name == 'LEETCODE_SESSION'), '')

        # Get csrftoken via AppleScript JS injection (requires Allow JS from Apple Events in Chrome)
        applescript = '''tell application "Google Chrome"
            set t to execute active tab of front window javascript "(document.cookie.match(/csrftoken=([^;]+)/)||[])[1]||''"
            return t
        end tell'''
        r = subprocess.run(['osascript', '-e', applescript], capture_output=True, text=True, timeout=10)
        csrf = r.stdout.strip()

        if session and csrf:
            import json as _json, time as _time
            sys.path.insert(0, AUTOMATION_DIR)
            import config as _config
            expires_time = _time.time() + 30 * 24 * 3600
            state = {
                'cookies': [
                    {'name': 'LEETCODE_SESSION', 'value': session, 'domain': '.leetcode.com', 'path': '/', 'expires': expires_time, 'httpOnly': True, 'secure': True, 'sameSite': 'Lax'},
                    {'name': 'csrftoken', 'value': csrf, 'domain': '.leetcode.com', 'path': '/', 'expires': expires_time, 'httpOnly': False, 'secure': True, 'sameSite': 'Lax'},
                ],
                'origins': [{'origin': 'https://leetcode.com', 'localStorage': [{'name': 'global_lang', 'value': '"python3"'}]}]
            }
            with open(_config.STORAGE_STATE_PATH, 'w') as f:
                _json.dump(state, f, indent=2)
            log("Cookies auto-refreshed successfully (session + csrf)!")
        else:
            log(f"WARNING: Cookie refresh partial — session:{bool(session)} csrf:{bool(csrf)}. Using saved cookies.")
    except Exception as e:
        log(f"WARNING: Cookie refresh failed: {e}. Using existing saved cookies.")

    # Step 2: Daily Challenge
    run(["main.py", "--daily", "--optimal"], "Daily Challenge")

    # Step 3: Batch Problems
    run(["main.py", "--force", "--limit", "4", "--optimal"], "Batch Problems")

    log("=" * 50)
    log("LeetCode Auto-Run Completed")
    log("=" * 50)

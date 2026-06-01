#!/bin/bash

# LeetCode Automation Daily Runner
DIR="/Users/praphulragampeta/Desktop/Ai-Law maker/automation"
LOGFILE="$DIR/auto_run.log"
VENV="$DIR/venv/bin/activate"

echo "========================================" >> "$LOGFILE"
echo "Auto-run started at $(date)" >> "$LOGFILE"
echo "========================================" >> "$LOGFILE"

cd "$DIR"
source "$VENV"

# Step 0: Auto-refresh cookies from Chrome
echo "--- Refreshing cookies from Chrome ---" >> "$LOGFILE"
python3 -c "
import browser_cookie3, json, time, sys
sys.path.insert(0, '.')
import config

try:
    cj = browser_cookie3.chrome(domain_name='.leetcode.com')
    session = next((c.value for c in cj if c.name == 'LEETCODE_SESSION'), '')
    csrf = next((c.value for c in cj if c.name == 'csrftoken'), '')
    if session and csrf:
        expires_time = time.time() + 30 * 24 * 3600
        state = {
            'cookies': [
                {'name': 'LEETCODE_SESSION', 'value': session, 'domain': '.leetcode.com', 'path': '/', 'expires': expires_time, 'httpOnly': True, 'secure': True, 'sameSite': 'Lax'},
                {'name': 'csrftoken', 'value': csrf, 'domain': '.leetcode.com', 'path': '/', 'expires': expires_time, 'httpOnly': False, 'secure': True, 'sameSite': 'Lax'}
            ],
            'origins': [{'origin': 'https://leetcode.com', 'localStorage': [{'name': 'global_lang', 'value': '\"python3\"'}]}]
        }
        with open(config.STORAGE_STATE_PATH, 'w') as f:
            json.dump(state, f, indent=2)
        print('Cookies auto-refreshed from Chrome')
    else:
        print('WARNING: Could not find cookies in Chrome - using existing saved cookies')
except Exception as e:
    print(f'WARNING: Cookie refresh failed: {e} - using existing saved cookies')
" >> "$LOGFILE" 2>&1

# Step 1: Daily Challenge
echo "--- Daily Challenge ---" >> "$LOGFILE"
python3 main.py --daily --optimal >> "$LOGFILE" 2>&1
echo "Daily challenge done at $(date)" >> "$LOGFILE"

sleep 30

# Step 2: Batch of 4 problems
echo "--- Batch Problems ---" >> "$LOGFILE"
python3 main.py --force --limit 4 --optimal >> "$LOGFILE" 2>&1
echo "Batch done at $(date)" >> "$LOGFILE"

echo "========================================" >> "$LOGFILE"
echo "Auto-run completed at $(date)" >> "$LOGFILE"
echo "========================================" >> "$LOGFILE"

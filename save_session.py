import sys
import json
import time
import subprocess
from pathlib import Path
import config

def get_cookies_from_chrome():
    """Automatically extract LeetCode cookies from open Chrome browser."""
    js = '''
    (function() {
        var cookies = {};
        document.cookie.split(';').forEach(function(c) {
            var parts = c.trim().split('=');
            var key = parts[0];
            var val = parts.slice(1).join('=');
            cookies[key] = val;
        });
        var session = cookies['LEETCODE_SESSION'] || '';
        var csrf = cookies['csrftoken'] || '';
        return JSON.stringify({session: session, csrf: csrf});
    })();
    '''
    applescript = f'''
    tell application "Google Chrome"
        repeat with w in windows
            repeat with t in tabs of w
                if URL of t starts with "https://leetcode.com" then
                    return execute t javascript {json.dumps(js)}
                end if
            end repeat
        end repeat
    end tell
    '''
    try:
        proc = subprocess.Popen(['osascript', '-e', applescript], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, err = proc.communicate(timeout=10)
        if proc.returncode == 0:
            result = json.loads(out.decode('utf-8').strip())
            return result.get('session', ''), result.get('csrf', '')
    except Exception as e:
        print(f"AppleScript failed: {e}")
    return '', ''

def save_session(session_cookie, csrf_token):
    config.CHROME_USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    expires_time = time.time() + 30 * 24 * 3600  # 30 days from now

    cookies = [
        {
            "name": "LEETCODE_SESSION",
            "value": session_cookie.strip(),
            "domain": ".leetcode.com",
            "path": "/",
            "expires": expires_time,
            "httpOnly": True,
            "secure": True,
            "sameSite": "Lax"
        },
        {
            "name": "csrftoken",
            "value": csrf_token.strip(),
            "domain": ".leetcode.com",
            "path": "/",
            "expires": expires_time,
            "httpOnly": False,
            "secure": True,
            "sameSite": "Lax"
        }
    ]

    state = {
        "cookies": cookies,
        "origins": [
            {
                "origin": "https://leetcode.com",
                "localStorage": [
                    {"name": "global_lang", "value": "\"python3\""}
                ]
            }
        ]
    }

    with open(config.STORAGE_STATE_PATH, "w") as f:
        json.dump(state, f, indent=2)

    print(f"✅ Session saved to {config.STORAGE_STATE_PATH}")
    print(f"   LEETCODE_SESSION: {session_cookie[:30]}...")
    print(f"   csrftoken:        {csrf_token[:20]}...")
    print("You're all set! The automation will use these cookies.")

if __name__ == "__main__":
    # If cookies passed as arguments, use those
    if len(sys.argv) == 3:
        save_session(sys.argv[1], sys.argv[2])
        sys.exit(0)

    # Otherwise auto-extract from Chrome
    print("Attempting to auto-extract cookies from Chrome...")
    print("Make sure you have a LeetCode tab open in Chrome and are logged in.\n")

    session, csrf = get_cookies_from_chrome()

    if session and csrf:
        print(f"Found cookies in Chrome!")
        save_session(session, csrf)
    else:
        print("Could not auto-extract cookies from Chrome.")
        print("\nManual steps:")
        print("1. Open Chrome and go to https://leetcode.com")
        print("2. Press F12 → Application tab → Cookies → https://leetcode.com")
        print("3. Copy the values for LEETCODE_SESSION and csrftoken")
        print("4. Run: python3 save_session.py <LEETCODE_SESSION> <csrftoken>")

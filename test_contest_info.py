from curl_cffi import requests
import json
import config

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

all_cookies = {c['name']: c['value'] for c in state['cookies']}
essential_keys = ["LEETCODE_SESSION", "csrftoken", "__cf_bm", "cf_clearance", "gr_user_id"]
cookies_dict = {k: v for k, v in all_cookies.items() if k in essential_keys}

headers = {
    'content-type': 'application/json',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

print("Fetching Contest Info via curl_cffi...")
res = requests.get('https://leetcode.com/contest/api/info/weekly-contest-503/', cookies=cookies_dict, headers=headers, impersonate="chrome110")
print("Status:", res.status_code)
print("Response:", res.text)

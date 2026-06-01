from curl_cffi import requests
import json
import config
import time

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

cookies_dict = {c['name']: c['value'] for c in state['cookies']}

headers = {
    'referer': 'https://leetcode.com/',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

for i in range(5):
    res = requests.get('https://leetcode.com/submissions/detail/2010535977/check/', cookies=cookies_dict, headers=headers, impersonate="chrome110")
    print(res.text)
    data = res.json()
    if data.get('state') == 'SUCCESS':
        break
    time.sleep(2)

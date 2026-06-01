import requests
import json
import config
import time

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

# Build a proper CookieJar and dict
cookies_dict = {}
for c in state['cookies']:
    cookies_dict[c['name']] = c['value']

csrf = cookies_dict.get('csrftoken', '')

headers = {
    'content-type': 'application/json',
    'x-csrftoken': csrf,
    'referer': 'https://leetcode.com/problems/two-sum/description/',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
}

body = {
    "lang": "python3",
    "question_id": "1",
    "typed_code": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass"
}

print("Submitting via REST API...")
res = requests.post('https://leetcode.com/problems/two-sum/submit/', json=body, cookies=cookies_dict, headers=headers)
print("Status:", res.status_code)
print("Response:", res.text)

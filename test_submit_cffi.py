from curl_cffi import requests
import json
import config

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

cookies_dict = {}
for c in state['cookies']:
    cookies_dict[c['name']] = c['value']

csrf = cookies_dict.get('csrftoken', '')

headers = {
    'content-type': 'application/json',
    'x-csrftoken': csrf,
    'referer': 'https://leetcode.com/problems/find-all-duplicates-in-an-array/description/',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

body = {
    "lang": "python3",
    "question_id": "442",
    "typed_code": "class Solution:\n    def findDuplicates(self, nums: List[int]) -> List[int]:\n        return []"
}

print("Submitting via curl_cffi...")
res = requests.post('https://leetcode.com/problems/find-all-duplicates-in-an-array/submit/', json=body, cookies=cookies_dict, headers=headers, impersonate="chrome110")
print("Status:", res.status_code)
print("Response:", res.text)

from curl_cffi import requests
import json
import config

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

cookies_dict = {c['name']: c['value'] for c in state['cookies']}

headers = {
    'content-type': 'application/json',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

query = '''
query questionOfToday {
    activeDailyCodingChallengeQuestion {
        date
        userStatus
        link
        question {
            frontendQuestionId: questionFrontendId
            title
            titleSlug
            difficulty
        }
    }
}
'''

body = {
    "query": query
}

print("Fetching Daily Challenge via curl_cffi...")
res = requests.post('https://leetcode.com/graphql/', json=body, cookies=cookies_dict, headers=headers, impersonate="chrome110")
print("Status:", res.status_code)
print("Response:", res.text)

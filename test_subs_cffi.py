from curl_cffi import requests
import json
import config

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

cookies_dict = {c['name']: c['value'] for c in state['cookies']}

headers = {
    'content-type': 'application/json',
    'referer': 'https://leetcode.com/submissions/',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

query = '''
query recentAcSubmissions($username: String!, $limit: Int!) {
    recentAcSubmissionList(username: $username, limit: $limit) {
        id
        title
        titleSlug
        timestamp
    }
}
'''

body = {
    "query": query,
    "variables": {
        "username": "praphulragampeta",
        "limit": 10
    }
}

res = requests.post('https://leetcode.com/graphql/', json=body, cookies=cookies_dict, headers=headers, impersonate="chrome110")
print(res.text)

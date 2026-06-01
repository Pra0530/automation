import requests
import json
import config

with open(config.STORAGE_STATE_PATH, 'r') as f:
    state = json.load(f)

cookies = {c['name']: c['value'] for c in state['cookies']}
csrf = cookies.get('csrftoken', '')

headers = {
    'content-type': 'application/json',
    'x-csrftoken': csrf,
    'referer': 'https://leetcode.com/'
}

query = {
    "query": "\n    query recentAcSubmissions($username: String!, $limit: Int!) {\n  recentAcSubmissionList(username: $username, limit: $limit) {\n    id\n    title\n    titleSlug\n    timestamp\n  }\n}\n    ",
    "variables": {"username": "praphulragampeta", "limit": 10}
}

res = requests.post('https://leetcode.com/graphql/', json=query, cookies=cookies, headers=headers)
print(res.text)

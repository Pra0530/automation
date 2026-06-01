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
    "query": "\n    query submissionList($offset: Int!, $limit: Int!, $lastKey: String, $questionSlug: String!) {\n  submissionList(offset: $offset, limit: $limit, lastKey: $lastKey, questionSlug: $questionSlug) {\n    lastKey\n    hasNext\n    submissions {\n      id\n      statusDisplay\n      lang\n      runtime\n      timestamp\n      url\n      isPending\n      memory\n    }\n  }\n}\n    ",
    "variables": {"offset": 0, "limit": 10, "lastKey": None, "questionSlug": "find-all-duplicates-in-an-array"}
}

res = requests.post('https://leetcode.com/graphql/', json=query, cookies=cookies, headers=headers)
print(res.text)

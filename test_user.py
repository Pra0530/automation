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

# GraphQL query to get the current user's profile
query = {
    "query": "\n    query globalData {\n  userStatus {\n    userId\n    isSignedIn\n    isMockUser\n    isPremium\n    isVerified\n    username\n    avatar\n    isAdmin\n    isSuperuser\n    permissions\n    isTranslator\n    activeSessionId\n    checkedInToday\n    notificationStatus {\n      lastModified\n      numUnread\n    }\n  }\n}\n    ",
    "variables": {}
}

res = requests.post('https://leetcode.com/graphql/', json=query, cookies=cookies, headers=headers)
print(res.text)

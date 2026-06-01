from curl_cffi import requests
import json

headers = {
    'content-type': 'application/json',
    'origin': 'https://leetcode.com',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

query = '''
query communitySolutions($questionSlug: String!, $skip: Int!, $first: Int!, $query: String, $orderBy: TopicSortingOption, $skipCount: Boolean) {
    questionSolutions(
        filters: {questionSlug: $questionSlug, skip: $skip, first: $first, query: $query, orderBy: $orderBy}
        skipCount: $skipCount
    ) {
        solutions {
            id
            title
            post {
                content
            }
        }
    }
}
'''

body = {
    "query": query,
    "variables": {
        "questionSlug": "two-sum",
        "skip": 0,
        "first": 1,
        "query": "python",
        "orderBy": "most_votes"
    }
}

print("Fetching Community Solutions via curl_cffi...")
res = requests.post('https://leetcode.com/graphql/', json=body, headers=headers, impersonate="chrome110")
print("Status:", res.status_code)
print(res.text[:1000])

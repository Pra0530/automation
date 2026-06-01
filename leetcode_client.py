import asyncio
import json
import subprocess

def _get_cffi():
    from curl_cffi import requests as cffi_requests
    return cffi_requests

def run_applescript(script):
    process = subprocess.Popen(['osascript', '-e', script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = process.communicate()
    if process.returncode != 0:
        raise Exception(f"AppleScript error: {err.decode('utf-8')}")
    return out.decode('utf-8').strip()

def _load_cookies():
    """Load session cookies from storage_state.json saved by Playwright."""
    import config as _config
    if not _config.STORAGE_STATE_PATH.exists():
        return {}, ""
    with open(_config.STORAGE_STATE_PATH) as f:
        state = json.load(f)
    all_cookies = {c['name']: c['value'] for c in state.get('cookies', [])}
    essential = ["LEETCODE_SESSION", "csrftoken", "__cf_bm", "cf_clearance", "gr_user_id"]
    cookies_dict = {k: v for k, v in all_cookies.items() if k in essential}
    csrf = all_cookies.get("csrftoken", "")
    return cookies_dict, csrf

def _headers(csrf, slug=None):
    h = {
        "content-type": "application/json",
        "x-csrftoken": csrf,
        "origin": "https://leetcode.com",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    }
    if slug:
        h["referer"] = f"https://leetcode.com/problems/{slug}/"
    return h

class LeetCodeClient:
    def __init__(self, headless=True):
        self.headless = headless
        self.context = self  # mock for storage_state calls

    async def start(self):
        pass

    async def close(self):
        pass

    async def storage_state(self, path):
        pass

    async def is_logged_in(self) -> bool:
        _, csrf = _load_cookies()
        return bool(csrf)

    async def login_manually(self):
        print("Please run: source venv/bin/activate && python3 save_session.py")

    async def fetch_mappings(self) -> dict:
        print("Fetching problem mappings...")
        cookies, csrf = _load_cookies()
        body = {
            "query": """query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
                problemsetQuestionList: questionList(categorySlug: $categorySlug, limit: $limit, skip: $skip, filters: $filters) {
                    data { questionFrontendId titleSlug }
                }
            }""",
            "variables": {"categorySlug": "all-code-essentials", "skip": 0, "limit": 3000, "filters": {}}
        }
        res = _get_cffi().post(
            'https://leetcode.com/graphql/',
            json=body,
            cookies=cookies,
            headers=_headers(csrf),
            impersonate="chrome110"
        )
        if res.status_code == 200:
            questions = res.json().get("data", {}).get("problemsetQuestionList", {}).get("data", [])
            return {str(q["questionFrontendId"]): q["titleSlug"] for q in questions}
        return {}

    async def fetch_top_community_solution(self, title_slug: str) -> str:
        cookies, csrf = _load_cookies()
        body = {
            "query": """query communitySolutions($questionSlug: String!, $skip: Int!, $first: Int!, $query: String, $orderBy: TopicSortingOption) {
                questionSolutions(questionSlug: $questionSlug, skip: $skip, first: $first, query: $query, orderBy: $orderBy) {
                    solutions { post { content } }
                }
            }""",
            "variables": {"questionSlug": title_slug, "skip": 0, "first": 1, "query": "python", "orderBy": "most_votes"}
        }
        res = _get_cffi().post(
            'https://leetcode.com/graphql/',
            json=body,
            cookies=cookies,
            headers=_headers(csrf),
            impersonate="chrome110"
        )
        if res.status_code == 200:
            sols = res.json().get("data", {}).get("questionSolutions", {}).get("solutions", [])
            if sols:
                return sols[0].get("post", {}).get("content", "")
        return ""

    async def get_problem_data(self, title_slug: str) -> dict:
        print(f"Fetching details for {title_slug}...")
        cookies, csrf = _load_cookies()
        body = {
            "query": """query questionData($titleSlug: String!) {
                question(titleSlug: $titleSlug) {
                    questionId
                    questionFrontendId
                    title
                    titleSlug
                    content
                    difficulty
                    codeSnippets { lang langSlug code }
                }
            }""",
            "variables": {"titleSlug": title_slug}
        }
        res = _get_cffi().post(
            'https://leetcode.com/graphql/',
            json=body,
            cookies=cookies,
            headers=_headers(csrf),
            impersonate="chrome110"
        )
        if res.status_code == 200:
            q_data = res.json().get("data", {}).get("question", {})
            if not q_data:
                print(f"  Problem {title_slug} not found or is premium/locked.")
                return None
            python_code = ""
            snippets = q_data.get('codeSnippets') or []
            for snippet in snippets:
                if snippet['langSlug'] == 'python3':
                    python_code = snippet['code']
                    break
            if not python_code:
                print(f"  Problem {title_slug} has no Python3 template (likely premium/locked). Skipping.")
                return None
            return {
                "question": {"questionId": q_data.get("questionId")},
                "id": q_data.get("questionId"),
                "number": q_data.get("questionFrontendId"),
                "title": q_data.get("title"),
                "slug": q_data.get("titleSlug"),
                "description": q_data.get("content"),
                "difficulty": q_data.get("difficulty"),
                "code_template": python_code
            }
        return None

    async def get_daily_challenge(self) -> dict:
        print("Fetching daily challenge...")
        cookies, csrf = _load_cookies()
        body = {
            "query": """query questionOfToday {
                activeDailyCodingChallengeQuestion {
                    date
                    link
                    question { titleSlug questionId }
                }
            }"""
        }
        res = _get_cffi().post(
            'https://leetcode.com/graphql/',
            json=body,
            cookies=cookies,
            headers=_headers(csrf),
            impersonate="chrome110"
        )
        if res.status_code == 200:
            raw = res.json().get("data", {}).get("activeDailyCodingChallengeQuestion", {})
            q = raw.get("question", {})
            return {
                "titleSlug": q.get("titleSlug"),
                "questionId": q.get("questionId"),
                "title": q.get("titleSlug", "").replace("-", " ").title(),
                "frontendQuestionId": q.get("questionId"),
                "date": raw.get("date"),
                "link": raw.get("link"),
            }
        return {}

    async def submit_solution(self, slug: str, code: str) -> dict:
        print(f"Submitting {slug} via stored session...")

        data = await self.get_problem_data(slug)
        if not data:
            return {"status_msg": "Error Fetching Data", "status_code": 11}
        question_id = data["question"]["questionId"]

        cookies, csrf = _load_cookies()
        if not csrf:
            return {"status_msg": "No CSRF token - please re-run login (python3 save_session.py)", "status_code": 11}

        body = {"lang": "python3", "question_id": str(question_id), "typed_code": code}
        submit_url = f"https://leetcode.com/problems/{slug}/submit/"

        cffi = _get_cffi()
        loop = asyncio.get_event_loop()
        res = await loop.run_in_executor(
            None,
            lambda: cffi.post(submit_url, json=body, cookies=cookies, headers=_headers(csrf, slug), impersonate="chrome110")
        )

        if res.status_code != 200:
            return {"status_msg": f"Submit HTTP {res.status_code}: {res.text[:300]}", "status_code": 11}

        res_data = res.json()
        submission_id = res_data.get("submission_id")
        if not submission_id:
            return {"status_msg": f"No submission_id returned: {res_data}", "status_code": 11}

        print(f"Submission accepted! ID: {submission_id}. Waiting for result...")

        check_url = f"https://leetcode.com/submissions/detail/{submission_id}/check/"
        for _ in range(30):
            await asyncio.sleep(2)
            check_res = await loop.run_in_executor(
                None,
                lambda: cffi.get(check_url, cookies=cookies, headers=_headers(csrf, slug), impersonate="chrome110")
            )
            check_data = check_res.json()
            if check_data.get("state") == "SUCCESS":
                status = check_data.get("status_msg", "Unknown")
                print(f"Result: {status}")
                return check_data

        return {"status_msg": "Timeout", "status_code": 11}

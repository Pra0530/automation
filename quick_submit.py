import subprocess
import json
import time

def run_applescript(script):
    process = subprocess.Popen(['osascript', '-e', script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = process.communicate()
    if process.returncode != 0:
        raise Exception(f"AppleScript error: {err.decode('utf-8')}")
    return out.decode('utf-8').strip()

code = """class Solution:
    def maxJumps(self, arr: List[int], d: int) -> int:
        n = len(arr)
        dp = [0] * n
        def dfs(i):
            if dp[i]: return dp[i]
            res = 1
            for j in range(i + 1, min(i + d + 1, n)):
                if arr[j] >= arr[i]: break
                res = max(res, 1 + dfs(j))
            for j in range(i - 1, max(i - d - 1, -1), -1):
                if arr[j] >= arr[i]: break
                res = max(res, 1 + dfs(j))
            dp[i] = res
            return res
        return max(dfs(i) for i in range(n))"""

# Escape the code for JS injection
js_code = json.dumps(code)

js_fetch = f'''
(async function() {{
    try {{
        // Get today's problem
        const dailyReq = await fetch("https://leetcode.com/graphql", {{
            method: "POST",
            headers: {{"Content-Type": "application/json"}},
            body: JSON.stringify({{
                query: `query questionOfToday {{
                    activeDailyCodingChallengeQuestion {{
                        question {{
                            titleSlug
                            questionId
                        }}
                    }}
                }}`
            }})
        }});
        const dailyData = await dailyReq.json();
        const question = dailyData.data.activeDailyCodingChallengeQuestion.question;
        const slug = question.titleSlug;
        const questionId = question.questionId;
        
        // Get CSRF Token
        const match = document.cookie.match(/csrftoken=([^;]+)/);
        if (!match) return "ERROR: No csrftoken found. Are you logged in?";
        const csrfToken = match[1];

        // Submit Code
        const submitReq = await fetch(`https://leetcode.com/problems/${{slug}}/submit/`, {{
            method: "POST",
            headers: {{
                "Content-Type": "application/json",
                "x-csrftoken": csrfToken,
                "Referer": `https://leetcode.com/problems/${{slug}}/`
            }},
            body: JSON.stringify({{
                lang: "python3",
                question_id: questionId,
                typed_code: {js_code}
            }})
        }});
        const submitData = await submitReq.json();
        if (submitData.error) return "ERROR: " + submitData.error;
        
        return "SUCCESS_SUBMIT_ID: " + submitData.submission_id;
    }} catch (e) {{
        return "ERROR: " + e.toString();
    }}
}})();
'''

applescript = f'''
tell application "Google Chrome"
    repeat with w in windows
        repeat with t in tabs of w
            if URL of t starts with "https://leetcode.com" then
                return execute t javascript {json.dumps(js_fetch)}
            end if
        end repeat
    end repeat
    
    set newWindow to make new window
    set URL of active tab of newWindow to "https://leetcode.com/problemset/all/"
    delay 4
    return execute active tab of newWindow javascript {json.dumps(js_fetch)}
end tell
'''

try:
    print("Executing submission directly via your open Google Chrome...")
    result = run_applescript(applescript)
    print("Injection response started. Waiting 10 seconds for backend processing...")
    time.sleep(10)
    print("Finished! Please check your LeetCode tab to see the submission.")
except Exception as e:
    print(e)

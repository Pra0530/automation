import subprocess
import json

def run_applescript(script):
    process = subprocess.Popen(['osascript', '-e', script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = process.communicate()
    if process.returncode != 0:
        raise Exception(f"AppleScript error: {err.decode('utf-8')}")
    return out.decode('utf-8').strip()

js_fetch = f'''
(async function() {{
    try {{
        // Get recent submissions
        const req = await fetch("https://leetcode.com/graphql", {{
            method: "POST",
            headers: {{"Content-Type": "application/json"}},
            body: JSON.stringify({{
                query: `query recentAcSubmissions($username: String!, $limit: Int!) {{
                    recentAcSubmissionList(username: $username, limit: $limit) {{
                        id
                        title
                        titleSlug
                        timestamp
                    }}
                }}`,
                variables: {{ username: "praphulragampeta", limit: 5 }} // Replace with exact username if needed, but wait!
            }})
        }});
        // Actually, we can get submissions from user profile but we don't know the username.
        // Let's get the 5 most recent submissions for the CURRENT user
        const req2 = await fetch("https://leetcode.com/graphql", {{
            method: "POST",
            headers: {{"Content-Type": "application/json"}},
            body: JSON.stringify({{
                query: `query {{
                    submissionList(offset: 0, limit: 5) {{
                        submissions {{
                            id
                            title
                            statusDisplay
                            lang
                        }}
                    }}
                }}`
            }})
        }});
        const data = await req2.json();
        return JSON.stringify(data.data.submissionList.submissions);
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
end tell
'''

try:
    print(run_applescript(applescript))
except Exception as e:
    print(e)

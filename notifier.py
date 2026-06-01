import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
import config

def send_daily_report(results, solved_today, total_attempted):
    """
    Sends an HTML report to the user's Gmail with the problems solved.
    results: List of dicts, e.g. [{"number": 1, "title": "Two Sum", "status": "Accepted", "runtime": "32 ms", "memory": "14 MB", "attempts": 1, "code": "..."}]
    """
    if not config.GMAIL_ADDRESS or not config.GMAIL_APP_PASSWORD or not config.EMAIL_RECIPIENT:
        print("SMTP credentials not fully configured. Skipping email notification.")
        return False

    date_str = datetime.now().strftime("%Y-%m-%d")
    subject = f"LeetCode Daily Progress Report - {date_str} ({solved_today}/{total_attempted} Solved)"

    # Build the HTML body
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                background-color: #f3f4f6;
                color: #1f2937;
                margin: 0;
                padding: 20px;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                background-color: #ffffff;
                border-radius: 12px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                overflow: hidden;
                border: 1px solid #e5e7eb;
            }}
            .header {{
                background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
                color: #ffffff;
                padding: 30px 20px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 24px;
                font-weight: 700;
                letter-spacing: -0.025em;
            }}
            .header p {{
                margin: 5px 0 0 0;
                font-size: 14px;
                opacity: 0.9;
            }}
            .content {{
                padding: 24px;
            }}
            .summary-box {{
                background-color: #f9fafb;
                border: 1px solid #f3f4f6;
                border-radius: 8px;
                padding: 16px;
                margin-bottom: 24px;
                display: flex;
                justify-content: space-around;
            }}
            .summary-item {{
                text-align: center;
            }}
            .summary-label {{
                font-size: 12px;
                text-transform: uppercase;
                color: #6b7280;
                font-weight: 600;
                margin-bottom: 4px;
            }}
            .summary-value {{
                font-size: 20px;
                font-weight: 700;
                color: #111827;
            }}
            .table-container {{
                width: 100%;
                overflow-x: auto;
                margin-bottom: 24px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                text-align: left;
            }}
            th {{
                background-color: #f9fafb;
                color: #374151;
                font-weight: 600;
                font-size: 12px;
                text-transform: uppercase;
                padding: 12px 16px;
                border-bottom: 1px solid #e5e7eb;
            }}
            td {{
                padding: 14px 16px;
                border-bottom: 1px solid #f3f4f6;
                font-size: 14px;
            }}
            .badge {{
                display: inline-block;
                padding: 2px 8px;
                border-radius: 9999px;
                font-size: 12px;
                font-weight: 500;
            }}
            .badge-success {{
                background-color: #d1fae5;
                color: #065f46;
            }}
            .badge-failed {{
                background-color: #fee2e2;
                color: #991b1b;
            }}
            .problem-link {{
                color: #4f46e5;
                text-decoration: none;
                font-weight: 500;
            }}
            .problem-link:hover {{
                text-decoration: underline;
            }}
            .code-section {{
                margin-top: 24px;
                border-top: 1px solid #e5e7eb;
                padding-top: 24px;
            }}
            .code-section h2 {{
                font-size: 18px;
                margin-top: 0;
                margin-bottom: 16px;
                font-weight: 600;
            }}
            details {{
                margin-bottom: 12px;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                background-color: #f9fafb;
            }}
            summary {{
                padding: 12px;
                font-weight: 600;
                cursor: pointer;
                outline: none;
                font-size: 14px;
            }}
            summary:hover {{
                background-color: #f3f4f6;
            }}
            .code-block {{
                background-color: #1f2937;
                color: #f9fafb;
                padding: 16px;
                border-radius: 0 0 8px 8px;
                margin: 0;
                font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
                font-size: 12px;
                overflow-x: auto;
                white-space: pre;
            }}
            .footer {{
                text-align: center;
                padding: 20px;
                font-size: 12px;
                color: #9ca3af;
                background-color: #fafafa;
                border-top: 1px solid #f3f4f6;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>LeetCode Automation</h1>
                <p>Daily Progress Report</p>
            </div>
            
            <div class="content">
                <div class="summary-box">
                    <div class="summary-item">
                        <div class="summary-label">Date</div>
                        <div class="summary-value">{date_str}</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-label">Attempted</div>
                        <div class="summary-value">{total_attempted}</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-label">Solved</div>
                        <div class="summary-value">{solved_today}</div>
                    </div>
                </div>

                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Problem</th>
                                <th>Status</th>
                                <th>Runtime</th>
                                <th>Memory</th>
                                <th>Attempts</th>
                            </tr>
                        </thead>
                        <tbody>
    """

    for res in results:
        status = res.get("status", "Failed")
        badge_class = "badge-success" if status == "Accepted" else "badge-failed"
        problem_url = f"https://leetcode.com/problems/{res['slug']}/"
        
        html_content += f"""
                            <tr>
                                <td>
                                    <a class="problem-link" href="{problem_url}" target="_blank">
                                        #{res['number']} - {res['title']}
                                    </a>
                                </td>
                                <td>
                                    <span class="badge {badge_class}">{status}</span>
                                </td>
                                <td>{res.get('runtime', 'N/A')}</td>
                                <td>{res.get('memory', 'N/A')}</td>
                                <td>{res.get('attempts', 0)}</td>
                            </tr>
        """

    html_content += """
                        </tbody>
                    </table>
                </div>

                <div class="code-section">
                    <h2>Generated Solutions</h2>
    """

    for res in results:
        code_snip = res.get("code", "# No code available")
        # escape code block for HTML safety
        code_snip_escaped = code_snip.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        
        html_content += f"""
                    <details>
                        <summary>#{res['number']} - {res['title']} ({res['status']})</summary>
                        <pre class="code-block"><code>{code_snip_escaped}</code></pre>
                    </details>
        """

    html_content += f"""
                </div>
            </div>
            
            <div class="footer">
                This is an automated message sent by your LeetCode Solver tool. Running on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.
            </div>
        </div>
    </body>
    </html>
    """

    # Send the email via Gmail SMTP
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = config.GMAIL_ADDRESS
        msg['To'] = config.EMAIL_RECIPIENT

        msg.attach(MIMEText(html_content, 'html'))

        # Connect to Gmail SMTP
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
            server.sendmail(config.GMAIL_ADDRESS, config.EMAIL_RECIPIENT, msg.as_string())
        
        print("Daily summary email sent successfully.")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

test_results = [
    {
        "number": 1,
        "title": "Two Sum",
        "slug": "two-sum",
        "status": "Accepted",
        "runtime": "36 ms",
        "memory": "14.9 MB",
        "attempts": 1,
        "code": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        # Test code\n        seen = {}\n        for i, num in enumerate(nums):\n            diff = target - num\n            if diff in seen:\n                return [seen[diff], i]\n            seen[num] = i\n        return []"
    },
    {
        "number": 1295,
        "title": "Find Numbers with Even Number of Digits",
        "slug": "find-numbers-with-even-number-of-digits",
        "status": "Wrong Answer",
        "runtime": "N/A",
        "memory": "N/A",
        "attempts": 3,
        "code": "# Failed code placeholder"
    }
]

# Simple self-test code when run directly
if __name__ == "__main__":
    print("Sending test email...")
    send_daily_report(test_results, 1, 2)

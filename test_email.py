from notifier import send_daily_report

res = [{
    "title": "Test Email",
    "status": "Accepted",
    "url": "https://leetcode.com/",
    "slug": "two-sum",
    "number": 1
}]
send_daily_report(res, 1, 1)

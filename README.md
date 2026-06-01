# LeetCode Solver Automation

An automated Python tool designed to solve a sequence of LeetCode problems in Python3 using Google's Gemini API, submit them via Playwright browser automation, and email daily progress reports to your Gmail.

## Features
- **4 Problems/Day Constraint**: Keeps track of daily solved counts and limits execution to 4 problems per day (unless overridden).
- **Google Login Bypass**: Uses a persistent Chrome profile (`chrome_user_data/`). You log in manually once, and future runs are fully automated.
- **Smart Retries & Self-Correction**: If a submission fails (e.g. Wrong Answer, Compile Error), the compiler/runtime errors are fed back to Gemini to self-correct up to 3 times.
- **Beautiful HTML Gmail Reports**: Sends structured HTML emails displaying problem difficulty, runtime, memory, number of attempts, and collapsible tabs containing the final Python3 code.

---

## File Structure
- `main.py`: Main orchestrator CLI.
- `leetcode_client.py`: Playwright browser interface for logging in, GraphQL problem queries, and Monaco editor code pasting.
- `solver.py`: Gemini client (`google-genai` SDK) managing code generation and debugging.
- `notifier.py`: SMTP-based HTML email sender.
- `config.py`: Configuration and environment loader.
- `state.json`: Sequence tracking for the 165 problems.
- `mappings.json`: Local cache mapping LeetCode question IDs to slugs (created automatically on first run).
- `run.sh`: Main shell script that activates the virtual environment and starts the program.
- `solutions/`: Directory containing all successfully generated Python3 solutions.

---

## Setup Instructions

### 1. Configure Credentials
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and fill in your keys:
   - `GEMINI_API_KEY`: Your Google Gemini API Key.
   - `GMAIL_ADDRESS`: Your Gmail email address.
   - `GMAIL_APP_PASSWORD`: A Gmail App Password. *(Do not use your main Gmail password. Go to your Google Account -> Security -> 2-Step Verification -> App Passwords and generate a custom password).*
   - `EMAIL_RECIPIENT`: The email address where you want to receive the daily progress reports (can be your own Gmail address).

### 2. Run Initial Setup & Manual Login
Google login prevents pure headless bot logins. Run the script with `--login` to open a visible browser window, where you must sign in once:
```bash
./run.sh --login
```
1. A Chrome window will open to the LeetCode Login page.
2. Click **Sign in with Google** and complete your authentication.
3. Once you are successfully logged in and the dashboard loads, the terminal will output `Manual login detected successfully!`.
4. The script will save your session state and close. You are now authenticated!

### 3. Verify SMTP (Optional)
To verify that your Gmail SMTP credentials are correct, run:
```bash
./run.sh --test-email
```
Check your inbox for a beautifully formatted LeetCode progress test email.

---

## Running the Automation

To run the solver for the next 4 problems in the queue:
```bash
./run.sh
```
This runs fully **headless** (no browser window will pop up), saves code to `solutions/`, submits them, self-corrects if needed, updates `state.json`, and sends the email report.

### Command Line Arguments
- `--headed`: Run with a visible browser window so you can watch the agent solve/submit code in real time.
- `--force`: Run the automation even if 4 problems have already been processed today.
- `--dry-run`: Generate and save code solutions to `solutions/` but skip submitting them to LeetCode.
- `--limit N`: Adjust the daily limit for this run (e.g. `--limit 2` to solve only 2 problems).
- `--test-email`: Sends a test email and exits.
- `--login`: Opens a browser for manual login and exits.

---

## Scheduling Daily Execution on macOS

You can automate this script to run daily at a specific time (e.g. 9:00 AM) using macOS's built-in `launchd` manager.

1. Create a `launchd` agent configuration file:
   ```bash
   nano ~/Library/LaunchAgents/com.user.leetcode_automation.plist
   ```
2. Paste the following configuration, substituting `/Users/praphulragampeta/Desktop/Ai-Law maker/automation` with your exact folder path:
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.user.leetcode_automation</string>
       <key>ProgramArguments</key>
       <array>
           <string>/Users/praphulragampeta/Desktop/Ai-Law maker/automation/run.sh</string>
       </array>
       <key>StartCalendarInterval</key>
       <dict>
           <key>Hour</key>
           <integer>9</integer>
           <key>Minute</key>
           <integer>0</integer>
       </dict>
       <key>StandardOutPath</key>
       <string>/Users/praphulragampeta/Desktop/Ai-Law maker/automation/daily_run.log</string>
       <key>StandardErrorPath</key>
       <string>/Users/praphulragampeta/Desktop/Ai-Law maker/automation/daily_run.log</string>
   </dict>
   </plist>
   ```
3. Load the agent to activate the schedule:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.user.leetcode_automation.plist
   ```
To manually trigger the scheduled run immediately for testing:
```bash
launchctl start com.user.leetcode_automation
```
To stop/unload the daily schedule:
```bash
launchctl unload ~/Library/LaunchAgents/com.user.leetcode_automation.plist
```

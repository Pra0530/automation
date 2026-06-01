import asyncio
import argparse
import sys
import json
from datetime import datetime
import config
from leetcode_client import LeetCodeClient
from solver import LeetCodeSolver
from notifier import send_daily_report

def load_state():
    if not config.STATE_FILE_PATH.exists():
        print(f"Error: state.json not found at {config.STATE_FILE_PATH}")
        sys.exit(1)
    with open(config.STATE_FILE_PATH, "r") as f:
        return json.load(f)

def save_state(state):
    with open(config.STATE_FILE_PATH, "w") as f:
        json.dump(state, f, indent=2)

def get_today_date_str():
    return datetime.now().strftime("%Y-%m-%d")

async def test_email_cmd():
    print("Sending test email using configured SMTP settings...")
    from notifier import test_results
    success = send_daily_report(test_results, 1, 2)
    if success:
        print("Test email sent successfully!")
    else:
        print("Failed to send test email. Check your .env configuration.")

async def login_cmd():
    config.validate_config()
    print("Launching headed browser for manual login...")
    client = LeetCodeClient(headless=False)
    await client.start()
    try:
        logged_in = await client.is_logged_in()
        if logged_in:
            print("Already logged in!")
            # Export state
            await client.context.storage_state(path=str(config.STORAGE_STATE_PATH))
        else:
            await client.login_manually()
    except Exception as e:
        print(f"Login failed: {e}")
    finally:
        await client.close()

async def run_solving_batch(args):
    config.validate_config()
    
    # Load state
    state = load_state()
    today_date = get_today_date_str()
    
    # Check date and daily limit
    if not args.force:
        if state.get("last_run_date") == today_date:
            solved_count = state.get("daily_solved_count", 0)
            if solved_count >= args.limit:
                print(f"Already processed {solved_count} problems today (Limit: {args.limit}). Exiting.")
                print("Use --force to run anyway.")
                return
        else:
            # Reset daily counter on a new day
            state["last_run_date"] = today_date
            state["daily_solved_count"] = 0
            save_state(state)

    # Initialize client
    # If storage state exists, we can run headless, otherwise we might need to prompt for login
    headless = not args.headed
    client = LeetCodeClient(headless=headless)
    await client.start()
    
    try:
        # Check login
        print("Checking LeetCode login status...")
        logged_in = await client.is_logged_in()
        if not logged_in:
            print("Session not authenticated.")
            if headless:
                print("Relaunching browser in HEADED mode for manual login...")
                await client.close()
                client = LeetCodeClient(headless=False)
                await client.start()
            
            await client.login_manually()
            
            # We wait a moment for redirects to settle
            await asyncio.sleep(3)
            
        print("Session authenticated.")
        
        # Load or fetch mappings
        mappings_file = config.BASE_DIR / "mappings.json"
        if not mappings_file.exists():
            mappings = await client.fetch_mappings()
        else:
            with open(mappings_file, "r") as f:
                mappings = json.load(f)
                
        # Find next problems to solve
        problems_list = state.get("problems", [])
        current_index = state.get("current_index", 0)
        
        # We want to attempt `args.limit` problems
        to_solve = []
        idx = current_index
        while len(to_solve) < args.limit and idx < len(problems_list):
            prob = problems_list[idx]
            # Solve if pending or failed
            if prob["status"] in ["pending", "failed", "solving"]:
                to_solve.append((idx, prob))
            idx += 1
            
        if not to_solve:
            print("No more problems to solve in the queue! Excellent job!")
            return
            
        print(f"Starting batch of {len(to_solve)} problems starting from index {current_index}...")
        
        solver = LeetCodeSolver()
        results_report = []
        solved_today_count = 0
        
        for batch_idx, (orig_list_idx, prob) in enumerate(to_solve):
            prob_num_str = str(prob["number"])
            
            if prob_num_str not in mappings:
                print(f"Problem #{prob_num_str} not found in mappings. Refreshing mappings...")
                mappings = await client.fetch_mappings()
                if prob_num_str not in mappings:
                    print(f"Error: Problem #{prob_num_str} still not found in LeetCode mappings. Skipping.")
                    continue
                    
            prob_mapping = mappings[prob_num_str]
            slug = prob_mapping["slug"]
            title = prob_mapping["title"]
            
            print(f"\n[{batch_idx + 1}/{len(to_solve)}] Processing Problem #{prob_num_str}: {title} (slug: {slug})")
            
            # Fetch problem data (description, template)
            prob_details = await client.get_problem_data(slug)
            if not prob_details:
                print(f"  Skipping #{prob_num_str}: could not fetch (premium/locked?).")
                state["problems"][orig_list_idx]["status"] = "skipped"
                save_state(state)
                continue
            description = prob_details["description"]
            code_template = prob_details["code_template"]
            
            # Self-correction loop
            attempts = 0
            max_attempts = 3
            status_msg = "Failed"
            error_feedback = None
            final_code = ""
            status_details = {}
            
            state["problems"][orig_list_idx]["status"] = "solving"
            save_state(state)
            
            while attempts < max_attempts:
                attempts += 1
                print(f"Attempt {attempts}/{max_attempts} for Problem #{prob_num_str}...")
                
                try:
                    # Generate code
                    if args.optimal and not error_feedback:
                        print("Fetching optimal community solution...")
                        md = await client.fetch_top_community_solution(slug)
                        if md:
                            print("Extracting optimal code via AI...")
                            code = solver.generate_solution_from_community(title, code_template, md)
                        else:
                            code = solver.generate_solution(title, description, code_template, error_feedback)
                    else:
                        code = solver.generate_solution(title, description, code_template, error_feedback)
                    final_code = code
                    
                    # Save to local file
                    sol_file = config.SOLUTIONS_DIR / f"leetcode_{prob_num_str}_{slug}.py"
                    with open(sol_file, "w") as sf:
                        sf.write(code)
                    
                    if args.dry_run:
                        print(f"[DRY-RUN] Code generated and saved to {sol_file}. Skipping submission.")
                        status_msg = "Accepted"
                        status_details = {"status_msg": "Accepted (Dry Run)", "status_code": 10}
                        break
                    
                    # Submit solution
                    submit_res = await client.submit_solution(slug, code)
                    status_code = submit_res.get("status_code")
                    status_msg = submit_res.get("status_msg")
                    status_details = submit_res
                    
                    print(f"Submission status: {status_msg}")
                    
                    if status_msg == "Accepted":
                        break
                    else:
                        # Build failure feedback for the LLM
                        error_feedback = f"Status: {status_msg}\n"
                        if "compile_error" in submit_res and submit_res["compile_error"]:
                            error_feedback += f"Compiler Error:\n{submit_res['compile_error']}\n"
                        if "full_runtime_error" in submit_res and submit_res["full_runtime_error"]:
                            error_feedback += f"Runtime Error:\n{submit_res['full_runtime_error']}\n"
                        if "total_correct" in submit_res and "total_testcases" in submit_res:
                            error_feedback += f"Passed testcases: {submit_res['total_correct']} / {submit_res['total_testcases']}\n"
                        if "last_testcase" in submit_res and submit_res["last_testcase"]:
                            error_feedback += f"Last failed testcase input:\n{submit_res['last_testcase']}\n"
                        if "expected_output" in submit_res and submit_res["expected_output"]:
                            error_feedback += f"Expected output:\n{submit_res['expected_output']}\n"
                        if "code_output" in submit_res and submit_res["code_output"]:
                            error_feedback += f"Your code output:\n{submit_res['code_output']}\n"
                            
                        print(f"Attempt {attempts} failed. Feedback prepared for next retry.")
                except Exception as e:
                    print(f"Exception during solving attempt: {e}")
                    error_feedback = f"Execution Exception: {str(e)}"
            
            # Update state with final result
            is_solved = (status_msg == "Accepted")
            state["problems"][orig_list_idx]["status"] = "solved" if is_solved else "failed"
            state["problems"][orig_list_idx]["solved_at"] = datetime.now().isoformat() if is_solved else None
            state["problems"][orig_list_idx]["attempts"] = attempts
            state["problems"][orig_list_idx]["submission_id"] = status_details.get("submission_id")
            
            if is_solved:
                solved_today_count += 1
                
            save_state(state)
            
            results_report.append({
                "number": prob["number"],
                "title": title,
                "slug": slug,
                "status": status_msg,
                "runtime": status_details.get("runtime", "N/A"),
                "memory": status_details.get("memory", "N/A"),
                "attempts": attempts,
                "code": final_code
            })
            
            # Small cooldown between problems
            await asyncio.sleep(2)

        # Advance current_index past the processed problems if they were solved or attempted
        # We advance to the index of the first problem in state that is still 'pending' or 'failed'
        new_index = len(problems_list)
        for i, p in enumerate(state["problems"]):
            if p["status"] in ["pending", "failed"]:
                new_index = i
                break
        state["current_index"] = new_index
        
        # Update daily metrics
        state["last_run_date"] = today_date
        state["daily_solved_count"] = state.get("daily_solved_count", 0) + solved_today_count
        save_state(state)
        
        # Send daily report email
        print("Sending progress report email...")
        send_daily_report(results_report, solved_today_count, len(to_solve))
        
        print(f"\nBatch finished! Solved {solved_today_count}/{len(to_solve)} problems.")
        print(f"New state index: {new_index}")
        
    finally:
        await client.close()


async def run_daily(args):
    config.validate_config()
    headless = not args.headed
    client = LeetCodeClient(headless=headless)
    await client.start()
    
    try:
        print("Checking LeetCode login status...")
        logged_in = await client.is_logged_in()
        if not logged_in:
            print("Session not authenticated.")
            if headless:
                print("Relaunching browser in HEADED mode for manual login...")
                await client.close()
                client = LeetCodeClient(headless=False)
                await client.start()
            await client.login_manually()
            await asyncio.sleep(3)
            
        print("Fetching today's Daily Challenge...")
        daily = await client.get_daily_challenge()
        if not daily:
            print("Failed to fetch Daily Challenge.")
            return
            
        slug = daily.get("titleSlug")
        title = daily.get("title")
        num = daily.get("frontendQuestionId")
        print(f"Daily Challenge: #{num} {title} (slug: {slug})")
        
        prob_details = await client.get_problem_data(slug)
        if not prob_details:
            print("Failed to get problem details.")
            return
            
        description = prob_details.get("description", "")
        code_template = prob_details.get("code_template", "")
        
        solver = LeetCodeSolver()
        code = ""
        if args.optimal:
            print("Fetching optimal community solution...")
            md = await client.fetch_top_community_solution(slug)
            if md:
                print("Extracting optimal code via AI...")
                code = solver.generate_solution_from_community(title, code_template, md)
            else:
                print("No community solution found. Falling back to generation.")
                code = solver.generate_solution(title, description, code_template)
        else:
            code = solver.generate_solution(title, description, code_template)
            
        sol_file = config.SOLUTIONS_DIR / f"daily_{num}_{slug}.py"
        with open(sol_file, "w") as sf:
            sf.write(code)
            
        if args.dry_run:
            print(f"[DRY-RUN] Code saved to {sol_file}. Skipping submission.")
            return
            
        print("Submitting Daily Challenge...")
        submit_res = await client.submit_solution(slug, code)
        status_msg = submit_res.get('status_msg', 'Unknown')
        print(f"Submission status: {status_msg}")
        
        # Send email report for the daily challenge
        from notifier import send_daily_report
        results_report = [{
            "title": title,
            "status": f"{status_msg}\n\n**Submitted Code:**\n```python\n{code}\n```",
            "url": f"https://leetcode.com/problems/{slug}/",
            "slug": slug,
            "number": num
        }]
        print("Sending daily challenge email report...")
        send_daily_report(results_report, 1 if status_msg == "Accepted" else 0, 1)
        
    finally:
        await client.close()

async def run_contest(args):
    print("Contest mode triggered! To avoid bans, the bot will NOT submit.")
    print("It will generate optimal solutions and email them to you for manual submission.")
    
    if not args.slugs:
        print("Error: You must provide the problem slugs. Usage: python3 main.py --contest --slugs slug1 slug2 slug3")
        return
        
    config.validate_config()
    headless = not args.headed
    client = LeetCodeClient(headless=headless)
    await client.start()
    
    try:
        logged_in = await client.is_logged_in()
        if not logged_in:
            if headless:
                await client.close()
                client = LeetCodeClient(headless=False)
                await client.start()
            await client.login_manually()
            await asyncio.sleep(3)
            
        from solver import LeetCodeSolver
        solver = LeetCodeSolver()
        
        results_report = []
        for slug in args.slugs:
            print(f"\nProcessing contest problem: {slug}")
            prob_details = await client.get_problem_data(slug)
            if not prob_details:
                print(f"Failed to get details for {slug}")
                continue
                
            title = prob_details.get("title", slug)
            description = prob_details.get("description", "")
            code_template = prob_details.get("code_template", "")
            
            print(f"Generating solution for {title}...")
            # We use LLM directly since community solutions don't exist during a live contest
            code = solver.generate_solution(title, description, code_template)
            
            sol_file = config.SOLUTIONS_DIR / f"contest_{slug}.py"
            with open(sol_file, "w") as sf:
                sf.write(code)
                
            # Add to report
            # We format the code neatly in the status so the user can copy it from their email
            results_report.append({
                "title": title,
                "status": f"Solution Generated:\n\n```python\n{code}\n```",
                "url": f"https://leetcode.com/problems/{slug}/",
                "slug": slug,
                "number": "Contest"
            })
            
        print("Sending solutions via email...")
        from notifier import send_daily_report
        # We abuse the total_solved to bypass limits
        send_daily_report(results_report, len(args.slugs), len(args.slugs))
        print("Contest email dispatched!")
        
    finally:
        await client.close()


def main():
    parser = argparse.ArgumentParser(description="LeetCode Daily Solver Automation")
    parser.add_argument("--test-email", action="store_true", help="Send a test email using configurations in .env")
    parser.add_argument("--login", action="store_true", help="Launch headed browser to log in manually and save session")
    parser.add_argument("--headed", action="store_true", help="Run the automation with a visible browser window")
    parser.add_argument("--force", action="store_true", help="Ignore the daily limit of 4 problems and run anyway")
    parser.add_argument("--dry-run", action="store_true", help="Generate code but do not submit to LeetCode")
    parser.add_argument("--limit", type=int, default=4, help="Number of problems to process in this run (default 4)")
    
    parser.add_argument("--daily", action="store_true", help="Solve the Daily Challenge")
    parser.add_argument("--optimal", action="store_true", help="Guarantee optimal solution by extracting from the top community post")
    parser.add_argument("--contest", action="store_true", help="Solve active Weekly/Biweekly Contest problems (RISKY)")
    parser.add_argument("--slugs", nargs="+", help="Problem slugs to solve for the contest")
    
    args = parser.parse_args()
    

    if args.test_email:
        asyncio.run(test_email_cmd())
    elif args.login:
        asyncio.run(login_cmd())
    elif args.daily:
        asyncio.run(run_daily(args))
    elif args.contest:
        asyncio.run(run_contest(args))
    else:
        asyncio.run(run_solving_batch(args))


if __name__ == "__main__":
    main()

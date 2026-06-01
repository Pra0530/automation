import re

with open("main.py", "r") as f:
    content = f.read()

daily_func = '''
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
        print(f"Submission status: {submit_res.get('status_msg')}")
        
    finally:
        await client.close()

async def run_contest(args):
    print("Contest mode is currently unsupported automatically due to high risk of bans and CAPTCHA.")
    print("Please use the main UI manually for live contests.")
'''

content = content.replace("def main():", daily_func + "\n\ndef main():")

main_block = '''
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
'''

content = re.sub(r'    if args\.test_email:.*?(?=\nif __name__ == "__main__":)', main_block + "\n", content, flags=re.DOTALL)

with open("main.py", "w") as f:
    f.write(content)

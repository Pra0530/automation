import re

with open("main.py", "r") as f:
    content = f.read()

old_func = '''async def run_contest(args):
    print("Contest mode triggered! To avoid bans, the bot will NOT submit.")
    print("It will generate optimal solutions and email them to you for manual submission.")
    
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
            
        # For now, ask the user to provide the 4 contest slugs manually as arguments
        # since fetching the contest page directly triggers extreme Cloudflare blocks.
        print("Please provide the 4 contest problem slugs to solve:")
        # In a real run, you could pass these via command line.
        # As a placeholder, we just send an email explaining how to use it.
        from notifier import send_daily_report
        results_report = [{"title": "Contest Assistant", "status": "Ready", "url": "N/A"}]
        send_daily_report(results_report, 0, 0)
        print("An email has been prepared. You must feed the problem slugs to the bot to get the solutions!")
        
    finally:
        await client.close()'''

new_func = '''async def run_contest(args):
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
            print(f"\\nProcessing contest problem: {slug}")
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
                "status": f"Solution Generated:\\n\\n```python\\n{code}\\n```",
                "url": f"https://leetcode.com/problems/{slug}/"
            })
            
        print("Sending solutions via email...")
        from notifier import send_daily_report
        # We abuse the total_solved to bypass limits
        send_daily_report(results_report, len(args.slugs), len(args.slugs))
        print("Contest email dispatched!")
        
    finally:
        await client.close()'''

content = content.replace(old_func, new_func)
content = content.replace('parser.add_argument("--contest", action="store_true", help="Solve active Weekly/Biweekly Contest problems (RISKY)")', 'parser.add_argument("--contest", action="store_true", help="Solve active Weekly/Biweekly Contest problems (RISKY)")\\n    parser.add_argument("--slugs", nargs="+", help="Problem slugs to solve for the contest")')

with open("main.py", "w") as f:
    f.write(content)

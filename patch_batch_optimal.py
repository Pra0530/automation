import re

with open("main.py", "r") as f:
    content = f.read()

old_block = '''                    # Generate code
                    code = solver.generate_solution(title, description, code_template, error_feedback)'''

new_block = '''                    # Generate code
                    if args.optimal and not error_feedback:
                        print("Fetching optimal community solution...")
                        md = await client.fetch_top_community_solution(slug)
                        if md:
                            print("Extracting optimal code via AI...")
                            code = solver.generate_solution_from_community(title, code_template, md)
                        else:
                            code = solver.generate_solution(title, description, code_template, error_feedback)
                    else:
                        code = solver.generate_solution(title, description, code_template, error_feedback)'''

content = content.replace(old_block, new_block)

with open("main.py", "w") as f:
    f.write(content)

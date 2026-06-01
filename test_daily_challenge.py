import asyncio
from playwright.async_api import async_playwright
import json
import config

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=str(config.CHROME_USER_DATA_DIR),
            headless=True
        )
        page = browser.pages[0] if len(browser.pages) > 0 else await browser.new_page()
        
        query = '''
        query questionOfToday {
            activeDailyCodingChallengeQuestion {
                date
                userStatus
                link
                question {
                    acRate
                    difficulty
                    freqBar
                    frontendQuestionId: questionFrontendId
                    isFavor
                    paidOnly: isPaidOnly
                    status
                    title
                    titleSlug
                    hasVideoSolution
                    hasSolution
                    topicTags {
                        name
                        id
                        slug
                    }
                }
            }
        }
        '''
        print("Fetching Daily Challenge...")
        response = await page.evaluate(f'''async () => {{
            const response = await fetch("https://leetcode.com/graphql/", {{
                method: "POST",
                headers: {{
                    "Content-Type": "application/json",
                }},
                body: JSON.stringify({{ query: `{query}` }})
            }});
            return response.json();
        }}''')
        print(json.dumps(response, indent=2))
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

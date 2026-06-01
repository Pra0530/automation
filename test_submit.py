import asyncio
import os
from playwright.async_api import async_playwright
import config

async def main():
    async with async_playwright() as p:
        user_data_dir = str(config.BASE_DIR / "chrome_user_data_dir")
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        page = browser.pages[0]
        
        with open(config.STORAGE_STATE_PATH, 'r') as f:
            state = __import__('json').load(f)
            await browser.add_cookies(state['cookies'])
            
        await page.goto("https://leetcode.com/problems/contains-duplicate/")
        await page.wait_for_timeout(5000)
        
        # Dump full html
        html = await page.content()
        with open("dump.html", "w") as f:
            f.write(html)
            
        print("Done!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

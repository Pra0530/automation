import asyncio
from playwright.async_api import async_playwright
import config
import time

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=str(config.BASE_DIR / "chrome_user_data_dir"),
            headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        page = browser.pages[0]
        
        print("Navigating...")
        await page.goto("https://leetcode.com/problems/contains-duplicate/", wait_until="networkidle")
        await page.wait_for_timeout(5000)
        
        html = await page.content()
        with open("dump_page.html", "w") as f:
            f.write(html)
            
        print("Dumped.")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

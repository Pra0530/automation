import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        try:
            print("Launching headed Chrome...")
            browser = await p.chromium.launch_persistent_context(
                user_data_dir="/Users/praphulragampeta/Desktop/Ai-Law maker/automation/chrome_user_data",
                channel="chrome",
                headless=False,
                timeout=15000
            )
            print("Successfully launched!")
            page = await browser.new_page()
            await page.goto("https://leetcode.com")
            print("Title:", await page.title())
            await browser.close()
        except Exception as e:
            print("Error:", e)

asyncio.run(main())

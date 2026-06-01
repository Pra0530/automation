import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import json
import config

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=str(config.CHROME_USER_DATA_DIR),
            headless=True,
            viewport={"width": 1920, "height": 1080},
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            channel="chrome"
        )
        page = browser.pages[0] if len(browser.pages) > 0 else await browser.new_page()
        await Stealth().apply_stealth_async(page)
        
        with open(config.STORAGE_STATE_PATH, "r") as f:
            cookies = json.load(f).get("cookies", [])
            await browser.add_cookies(cookies)
            
        print("Navigating...")
        await page.goto("https://leetcode.com/problems/find-all-duplicates-in-an-array/", wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)
        
        html = await page.content()
        if "Just a moment" in html or "cf-browser-verification" in html:
            print("CLOUDFLARE BLOCK!")
        else:
            print("Loaded problem page successfully.")
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

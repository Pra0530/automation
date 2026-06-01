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
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = browser.pages[0] if len(browser.pages) > 0 else await browser.new_page()
        await Stealth().apply_stealth_async(page)
        
        with open(config.STORAGE_STATE_PATH, "r") as f:
            cookies = json.load(f).get("cookies", [])
            await browser.add_cookies(cookies)
            
        print("Navigating...")
        await page.goto("https://leetcode.com/problems/find-all-duplicates-in-an-array/", wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)
        
        print("Clicking editor...")
        editor = page.locator('.monaco-editor').first
        await editor.click()
        
        print("Typing code...")
        await page.keyboard.press("Meta+a")
        await page.keyboard.press("Backspace")
        await page.keyboard.type("class Solution:\n    def findDuplicates(self, nums: List[int]) -> List[int]:\n        return []")
        
        print("Submitting via JS click...")
        try:
            await page.evaluate('''() => {
                const btn = document.querySelector('[data-e2e-locator="console-submit-button"]');
                if (btn) btn.click();
            }''')
        except Exception as e:
            print("JS click failed:", e)
            
        print("Submitting via Ctrl+Enter...")
        await page.keyboard.press("Control+Enter")
        await page.wait_for_timeout(5000)
        
        print("Screenshotting...")
        await page.screenshot(path="test_stealth_submit2.png")
        print("Done!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

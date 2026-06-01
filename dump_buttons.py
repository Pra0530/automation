import asyncio
from playwright.async_api import async_playwright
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
        
        print("Navigating...")
        await page.goto("https://leetcode.com/problems/find-all-duplicates-in-an-array/", wait_until="networkidle")
        await page.wait_for_timeout(3000)
        
        buttons = await page.evaluate('''() => {
            return Array.from(document.querySelectorAll("button")).map(b => b.outerHTML).filter(h => h.includes("Submit") || h.includes("submit"));
        }''')
        
        print(f"Found {len(buttons)} submit buttons:")
        for b in buttons:
            print(b[:200])
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())

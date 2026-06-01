import asyncio
from leetcode_client import LeetCodeClient

async def test():
    c = LeetCodeClient(headless=True)
    await c.start()
    try:
        daily = await c.get_daily_challenge()
        print(f"Daily slug: {daily.get('titleSlug')}")
        
        slug = daily.get('titleSlug')
        md = await c.fetch_top_community_solution(slug)
        print(f"Markdown length: {len(md)}")
    finally:
        await c.close()

if __name__ == "__main__":
    asyncio.run(test())

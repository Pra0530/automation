import sys
print("Starting imports...")
import asyncio
print("Imported asyncio")
from leetcode_client import LeetCodeClient
print("Imported LeetCodeClient")

async def test():
    print("Inside test")
    client = LeetCodeClient()
    print("Created client instance")
    await client.start()
    print("Client started")

asyncio.run(test())

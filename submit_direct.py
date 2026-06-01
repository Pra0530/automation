#!/usr/bin/env python3
"""
Direct submission of hardcoded optimal solutions for problems
where Gemini is rate-limited.
"""
import sys
sys.path.insert(0, '.')
from leetcode_client import LeetCodeClient
import asyncio

SOLUTIONS = {
    "first-bad-version": '''# The isBadVersion API is already defined for you.
# def isBadVersion(version: int) -> bool:

class Solution:
    def firstBadVersion(self, n: int) -> int:
        left, right = 1, n
        while left < right:
            mid = left + (right - left) // 2
            if isBadVersion(mid):
                right = mid
            else:
                left = mid + 1
        return left''',

    "search-in-rotated-sorted-array": '''class Solution:
    def search(self, nums: list[int], target: int) -> int:
        left, right = 0, len(nums) - 1
        while left <= right:
            mid = (left + right) // 2
            if nums[mid] == target:
                return mid
            if nums[left] <= nums[mid]:
                if nums[left] <= target < nums[mid]:
                    right = mid - 1
                else:
                    left = mid + 1
            else:
                if nums[mid] < target <= nums[right]:
                    left = mid + 1
                else:
                    right = mid - 1
        return -1''',

    "search-in-rotated-sorted-array-ii": '''class Solution:
    def search(self, nums: list[int], target: int) -> bool:
        left, right = 0, len(nums) - 1
        while left <= right:
            mid = (left + right) // 2
            if nums[mid] == target:
                return True
            if nums[left] == nums[mid] == nums[right]:
                left += 1
                right -= 1
            elif nums[left] <= nums[mid]:
                if nums[left] <= target < nums[mid]:
                    right = mid - 1
                else:
                    left = mid + 1
            else:
                if nums[mid] < target <= nums[right]:
                    left = mid + 1
                else:
                    right = mid - 1
        return False''',

    "find-minimum-in-rotated-sorted-array": '''class Solution:
    def findMin(self, nums: list[int]) -> int:
        left, right = 0, len(nums) - 1
        while left < right:
            mid = (left + right) // 2
            if nums[mid] > nums[right]:
                left = mid + 1
            else:
                right = mid
        return nums[left]''',
}

async def main():
    client = LeetCodeClient()
    for slug, code in SOLUTIONS.items():
        print(f"\nSubmitting {slug}...")
        try:
            result = await client.submit_solution(slug, code)
            print(f"  Result: {result}")
        except Exception as e:
            print(f"  Error: {e}")

asyncio.run(main())

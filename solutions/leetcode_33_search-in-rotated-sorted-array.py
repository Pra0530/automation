from typing import List

class Solution:
    def search(self, nums: List[int], target: int) -> int:
        low = 0
        high = len(nums) - 1

        while low <= high:
            mid = low + (high - low) // 2

            if nums[mid] == target:
                return mid

            if nums[low] <= nums[mid]:  # Left half is sorted
                if nums[low] <= target < nums[mid]:  # Target is in the sorted left half
                    high = mid - 1
                else:  # Target is in the unsorted right half
                    low = mid + 1
            else:  # Right half is sorted (nums[low] > nums[mid])
                if nums[mid] < target <= nums[high]:  # Target is in the sorted right half
                    low = mid + 1
                else:  # Target is in the unsorted left half
                    high = mid - 1
        
        return -1
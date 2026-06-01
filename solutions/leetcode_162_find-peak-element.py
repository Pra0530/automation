from typing import List

class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        low = 0
        high = len(nums) - 1

        while low < high:
            mid = low + (high - low) // 2
            
            # If nums[mid] < nums[mid + 1], it means we are on an ascending slope
            # or in a valley. Since nums[n] = -infinity, a peak must exist
            # to the right of mid. So, we discard mid and the left part,
            # searching in the range [mid + 1, high].
            if nums[mid] < nums[mid + 1]:
                low = mid + 1
            # If nums[mid] > nums[mid + 1], it means we are on a descending slope
            # or at a peak. Since nums[-1] = -infinity, a peak must exist
            # in the range [low, mid]. So, we discard the right part
            # (mid + 1 to high), searching in the range [low, mid].
            else:
                high = mid
        
        # When the loop terminates, low == high, and this index represents
        # a peak element.
        return low
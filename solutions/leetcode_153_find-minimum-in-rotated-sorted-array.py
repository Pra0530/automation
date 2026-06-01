from typing import List

class Solution:
    def findMin(self, nums: List[int]) -> int:
        left = 0
        right = len(nums) - 1

        while left < right:
            mid = (left + right) // 2

            # If nums[mid] > nums[right], it means the minimum element
            # must be in the right half (from mid + 1 to right).
            # This is because nums[mid] belongs to the "first" sorted part
            # of the rotated array, and nums[right] belongs to the "second" part.
            # Example: [3,4,5,1,2] -> mid=2 (val=5), right=4 (val=2). 5 > 2.
            # The minimum is in [1,2], so we search in [mid+1, right].
            if nums[mid] > nums[right]:
                left = mid + 1
            # If nums[mid] < nums[right], it means the minimum element
            # is either nums[mid] itself or in the left half (from left to mid - 1).
            # This is because the subarray from mid to right is sorted,
            # so nums[mid] is the smallest in that range.
            # Example: [4,5,6,7,0,1,2] -> mid=5 (val=1), right=6 (val=2). 1 < 2.
            # The minimum is in [0,1], so we search in [left, mid].
            # We set right = mid because mid could potentially be the minimum.
            else:  # nums[mid] < nums[right] (equality is not possible due to unique elements)
                right = mid
        
        # When the loop terminates, left == right, and this index points
        # to the minimum element in the array.
        return nums[left]
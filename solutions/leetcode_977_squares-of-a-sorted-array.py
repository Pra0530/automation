from typing import List

class Solution:
    def sortedSquares(self, nums: List[int]) -> List[int]:
        n = len(nums)
        result = [0] * n
        
        left = 0
        right = n - 1
        k = n - 1 # Pointer for placing elements into result from the end
        
        while left <= right:
            square_left = nums[left] * nums[left]
            square_right = nums[right] * nums[right]
            
            if square_left > square_right:
                result[k] = square_left
                left += 1
            else: # square_right is greater or equal
                result[k] = square_right
                right -= 1
            
            k -= 1
            
        return result
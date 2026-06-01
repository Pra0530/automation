from typing import List

class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        next_greater_map = {}
        stack = []

        for num in reversed(nums2):
            while stack and stack[-1] <= num:
                stack.pop()
            
            if stack:
                next_greater_map[num] = stack[-1]
            else:
                next_greater_map[num] = -1
            
            stack.append(num)
        
        ans = []
        for num_in_nums1 in nums1:
            ans.append(next_greater_map[num_in_nums1])
            
        return ans
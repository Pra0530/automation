from typing import List

class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        stack = []
        max_area = 0
        
        heights_extended = heights + [0] 
        
        for i, h in enumerate(heights_extended):
            while stack and heights_extended[stack[-1]] >= h:
                height_idx = stack.pop()
                current_height = heights_extended[height_idx]
                
                width = i if not stack else i - stack[-1] - 1
                
                max_area = max(max_area, current_height * width)
            
            stack.append(i)
            
        return max_area
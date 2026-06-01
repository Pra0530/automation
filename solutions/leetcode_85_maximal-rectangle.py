from typing import List

class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        max_area = 0
        stack = []

        for i in range(len(heights) + 1):
            current_height = heights[i] if i < len(heights) else 0

            while stack and current_height < heights[stack[-1]]:
                h = heights[stack.pop()]
                w = i if not stack else i - stack[-1] - 1
                max_area = max(max_area, h * w)
            
            stack.append(i)
        
        return max_area

    def maximalRectangle(self, matrix: List[List[str]]) -> int:
        if not matrix or not matrix[0]:
            return 0

        rows = len(matrix)
        cols = len(matrix[0])
        
        max_overall_area = 0
        current_heights = [0] * cols

        for i in range(rows):
            for j in range(cols):
                if matrix[i][j] == '1':
                    current_heights[j] += 1
                else:
                    current_heights[j] = 0
            
            max_overall_area = max(max_overall_area, self.largestRectangleArea(current_heights))
        
        return max_overall_area
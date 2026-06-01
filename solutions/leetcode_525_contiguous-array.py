from typing import List

class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        first_occurrence = {0: -1}
        prefix = 0
        max_len = 0
        for i, v in enumerate(nums):
            prefix += 1 if v == 1 else -1
            if prefix in first_occurrence:
                max_len = max(max_len, i - first_occurrence[prefix])
            else:
                first_occurrence[prefix] = i
        return max_len
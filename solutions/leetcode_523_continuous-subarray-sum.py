from typing import List

class Solution:
    def checkSubarraySum(self, nums: List[int], k: int) -> bool:
        seen = {0: -1}
        total = 0
        for i, num in enumerate(nums):
            total += num
            mod = total % k
            if mod in seen:
                if i - seen[mod] >= 2:
                    return True
            else:
                seen[mod] = i
        return False
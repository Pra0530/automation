from typing import List, Optional
from collections import defaultdict, deque, Counter
import heapq
import bisect

class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        count = 0
        current_sum = 0
        sum_counts = defaultdict(int)
        sum_counts[0] = 1

        for num in nums:
            current_sum += num
            if current_sum - k in sum_counts:
                count += sum_counts[current_sum - k]
            sum_counts[current_sum] += 1
        
        return count
from typing import List

class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        low = 1
        high = max(piles)
        ans = high 
        
        def can_finish(k: int) -> bool:
            hours_needed = 0
            for p in piles:
                hours_needed += (p + k - 1) // k
            return hours_needed <= h

        while low <= high:
            mid = low + (high - low) // 2
            
            if can_finish(mid):
                ans = mid
                high = mid - 1
            else:
                low = mid + 1
                
        return ans
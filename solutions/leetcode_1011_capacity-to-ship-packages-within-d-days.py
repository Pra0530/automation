from typing import List

class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        
        def check(capacity: int) -> bool:
            days_needed = 1
            current_weight = 0
            for weight in weights:
                if current_weight + weight <= capacity:
                    current_weight += weight
                else:
                    days_needed += 1
                    current_weight = weight
            return days_needed <= days

        low = max(weights)
        high = sum(weights)
        ans = high

        while low <= high:
            mid = low + (high - low) // 2
            if check(mid):
                ans = mid
                high = mid - 1
            else:
                low = mid + 1
        
        return ans
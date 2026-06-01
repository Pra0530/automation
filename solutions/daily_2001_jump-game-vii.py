from typing import List

class Solution:
    def canReach(self, s: str, minJump: int, maxJump: int) -> bool:
        n = len(s)
        
        prefix_sum = [0] * (n + 1)
        
        prefix_sum[1] = 1 
        
        for i in range(1, n):
            left_bound = max(0, i - maxJump)
            right_bound = i - minJump
            
            reachable_in_window = prefix_sum[right_bound + 1] - prefix_sum[left_bound]
            
            if s[i] == '0' and reachable_in_window > 0:
                prefix_sum[i+1] = prefix_sum[i] + 1
            else:
                prefix_sum[i+1] = prefix_sum[i]
                
        return prefix_sum[n] > prefix_sum[n-1]
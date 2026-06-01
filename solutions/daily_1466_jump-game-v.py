from typing import List
import sys

sys.setrecursionlimit(2000)

class Solution:
    def maxJumps(self, arr: List[int], d: int) -> int:
        n = len(arr)
        memo = {}

        def dfs(i: int) -> int:
            if i in memo:
                return memo[i]

            max_len = 1

            for x in range(1, d + 1):
                j = i + x
                if j >= n:
                    break
                if arr[i] <= arr[j]:
                    break
                max_len = max(max_len, 1 + dfs(j))
            
            for x in range(1, d + 1):
                j = i - x
                if j < 0:
                    break
                if arr[i] <= arr[j]:
                    break
                max_len = max(max_len, 1 + dfs(j))
            
            memo[i] = max_len
            return max_len

        overall_max_jumps = 0
        for i in range(n):
            overall_max_jumps = max(overall_max_jumps, dfs(i))
        
        return overall_max_jumps
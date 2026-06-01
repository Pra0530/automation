from typing import List, Optional
from collections import defaultdict, deque, Counter
import heapq, bisect

class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        left = 0
        max_len = 0
        char_map = {}

        for right in range(len(s)):
            char = s[right]
            if char in char_map and char_map[char] >= left:
                left = char_map[char] + 1
            
            char_map[char] = right
            max_len = max(max_len, right - left + 1)
            
        return max_len
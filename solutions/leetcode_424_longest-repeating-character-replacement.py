from collections import defaultdict

class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        counts = defaultdict(int)
        left = 0
        max_freq = 0
        max_length = 0

        for right in range(len(s)):
            counts[s[right]] += 1
            max_freq = max(max_freq, counts[s[right]])

            current_window_length = right - left + 1

            while current_window_length - max_freq > k:
                counts[s[left]] -= 1
                left += 1
                current_window_length = right - left + 1
            
            max_length = max(max_length, current_window_length)
        
        return max_length
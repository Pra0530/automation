from typing import List

class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        n = len(s)
        m = len(p)
        
        if m > n:
            return []
            
        p_counts = [0] * 26
        s_counts = [0] * 26
        
        for char_p in p:
            p_counts[ord(char_p) - ord('a')] += 1
            
        for i in range(m):
            s_counts[ord(s[i]) - ord('a')] += 1
            
        matches = 0
        for i in range(26):
            if p_counts[i] == s_counts[i]:
                matches += 1
                
        result = []
        if matches == 26:
            result.append(0)
            
        for left in range(1, n - m + 1):
            char_leaving_code = ord(s[left-1]) - ord('a')
            if s_counts[char_leaving_code] == p_counts[char_leaving_code]:
                matches -= 1
            s_counts[char_leaving_code] -= 1
            if s_counts[char_leaving_code] == p_counts[char_leaving_code]:
                matches += 1
                
            char_entering_code = ord(s[left + m - 1]) - ord('a')
            if s_counts[char_entering_code] == p_counts[char_entering_code]:
                matches -= 1
            s_counts[char_entering_code] += 1
            if s_counts[char_entering_code] == p_counts[char_entering_code]:
                matches += 1
                
            if matches == 26:
                result.append(left)
                
        return result
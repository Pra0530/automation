from typing import List, Optional
from collections import defaultdict, deque, Counter
import heapq, bisect
import string

class Solution:
    def numberOfSpecialChars(self, word: str) -> int:
        lowercase_present = set()
        uppercase_present = set()

        for char in word:
            if char.islower():
                lowercase_present.add(char)
            elif char.isupper():
                uppercase_present.add(char)
        
        special_count = 0
        for char_lc in string.ascii_lowercase:
            char_uc = char_lc.upper()
            if char_lc in lowercase_present and char_uc in uppercase_present:
                special_count += 1
        
        return special_count
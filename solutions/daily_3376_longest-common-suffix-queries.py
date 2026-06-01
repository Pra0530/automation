from typing import List

class Solution:
    class TrieNode:
        def __init__(self):
            self.children = {}
            self.best_word_info = (float('inf'), float('inf')) # (length, original_index)

    def stringIndices(self, wordsContainer: List[str], wordsQuery: List[str]) -> List[int]:
        root = Solution.TrieNode()

        for idx, word in enumerate(wordsContainer):
            length = len(word)
            curr = root
            
            if length < curr.best_word_info[0] or \
               (length == curr.best_word_info[0] and idx < curr.best_word_info[1]):
                curr.best_word_info = (length, idx)

            for char in reversed(word):
                if char not in curr.children:
                    curr.children[char] = Solution.TrieNode()
                curr = curr.children[char]
                
                if length < curr.best_word_info[0] or \
                   (length == curr.best_word_info[0] and idx < curr.best_word_info[1]):
                    curr.best_word_info = (length, idx)
        
        ans = []
        for query_word in wordsQuery:
            curr = root
            result_info = root.best_word_info 
            
            for char in reversed(query_word):
                if char in curr.children:
                    curr = curr.children[char]
                    result_info = curr.best_word_info 
                else:
                    break 
            
            ans.append(result_info[1])
            
        return ans
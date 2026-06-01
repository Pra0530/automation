from typing import List

class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        # Initialize a hash map (dictionary in Python) to store numbers and their indices.
        # This map will allow us to check if a complement exists in O(1) average time.
        num_map = {} 
        
        # Iterate through the input array 'nums' with both the index 'i' and the value 'num'.
        for i, num in enumerate(nums):
            # Calculate the 'complement' needed to reach the 'target' with the current 'num'.
            # If 'num' + 'complement' == 'target', then 'complement' = 'target' - 'num'.
            complement = target - num
            
            # Check if the 'complement' already exists as a key in our hash map.
            # If it does, it means we have found the two numbers that sum up to 'target'.
            if complement in num_map:
                # Return the index of the complement (which we stored in num_map)
                # and the current index 'i'.
                # The problem guarantees exactly one solution, so we can return immediately.
                return [num_map[complement], i]
            
            # If the 'complement' is not found in the map, it means the current 'num'
            # might be a complement for a future number. So, we add the current 'num'
            # and its index 'i' to the hash map.
            num_map[num] = i
            
        # The problem statement guarantees that there will always be exactly one solution.
        # Therefore, the code will always return within the loop and this line will not be reached.
        # return [] # This line is typically not needed given the problem constraints.
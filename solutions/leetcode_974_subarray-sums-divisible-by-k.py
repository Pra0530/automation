from typing import List

class Solution:
    def subarraysDivByK(self, nums: List[int], k: int) -> int:
        remainder_counts = {0: 1}
        current_sum = 0
        count = 0
        for num in nums:
            current_sum += num
            remainder = current_sum % k
            if remainder < 0:
                remainder += k
            if remainder in remainder_counts:
                count += remainder_counts[remainder]
            remainder_counts[remainder] = remainder_counts.get(remainder, 0) + 1
        return count
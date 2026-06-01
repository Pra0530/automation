from typing import List
from collections import defaultdict
from bisect import bisect_left, bisect_right

class SortedList:
    DEFAULT_LOAD_FACTOR = 1000

    def __init__(self, iterable=()):
        self._len = 0
        self._lists = []
        self._maxes = []
        self._load = self.DEFAULT_LOAD_FACTOR
        for item in iterable:
            self.add(item)

    def _split(self, idx):
        block = self._lists[idx]
        mid = len(block) // 2
        self._lists.insert(idx + 1, block[mid:])
        self._lists[idx] = block[:mid]
        self._maxes.insert(idx + 1, self._lists[idx+1][-1])
        self._maxes[idx] = self._lists[idx][-1]

    def _merge(self, idx):
        if idx > 0 and len(self._lists[idx-1]) + len(self._lists[idx]) <= self._load:
            self._lists[idx-1].extend(self._lists[idx])
            self._lists[idx-1].sort()
            self._maxes[idx-1] = self._lists[idx-1][-1]
            self._lists.pop(idx)
            self._maxes.pop(idx)
            return
        if idx < len(self._lists) - 1 and len(self._lists[idx]) + len(self._lists[idx+1]) <= self._load:
            self._lists[idx].extend(self._lists[idx+1])
            self._lists[idx].sort()
            self._maxes[idx] = self._lists[idx][-1]
            self._lists.pop(idx+1)
            self._maxes.pop(idx+1)
            return

    def add(self, val):
        self._len += 1
        if not self._lists:
            self._lists.append([val])
            self._maxes.append(val)
            return

        block_idx = bisect_right(self._maxes, val) 

        if block_idx == len(self._lists):
            block_idx -= 1
            block = self._lists[block_idx]
            block.append(val)
            self._maxes[block_idx] = val
        else:
            block = self._lists[block_idx]
            block.insert(bisect_left(block, val), val)
            self._maxes[block_idx] = block[-1]

        if len(self._lists[block_idx]) > self._load:
            self._split(block_idx)

    def remove(self, val):
        self._len -= 1
        idx = bisect_left(self._maxes, val)
        block = self._lists[idx]
        i = bisect_left(block, val)
        if i == len(block) or block[i] != val:
            raise ValueError(f"{val} not in SortedList")
        block.pop(i)
        
        if not block:
            self._lists.pop(idx)
            self._maxes.pop(idx)
        else:
            self._maxes[idx] = block[-1]

        if len(self._lists) > 1 and len(self._lists[idx]) < self._load // 2:
            self._merge(idx)

    def __len__(self):
        return self._len

    def __getitem__(self, idx):
        if idx < 0:
            idx += self._len
        if not (0 <= idx < self._len):
            raise IndexError("list index out of range")

        for block in self._lists:
            if idx < len(block):
                return block[idx]
            idx -= len(block)
        
        raise IndexError("list index out of range")

    def bisect_left(self, val):
        count = 0
        for block in self._lists:
            if val <= block[-1]:
                return count + bisect_left(block, val)
            count += len(block)
        return count
    
    def _get_max(self):
        return self._lists[-1][-1] if self._lists else 0

class Solution:
    def getResults(self, queries: List[List[int]]) -> List[bool]:
        MAX_COORD = 50001
        
        obstacles = SortedList([0, MAX_COORD])
        
        gap_lengths_at_endpoint = defaultdict(SortedList)
        gap_lengths_at_endpoint[MAX_COORD].add(MAX_COORD)
        
        tree = [0] * (4 * (MAX_COORD + 1))
        
        def update_segment_tree(node, start, end, idx, val):
            if start == end:
                tree[node] = val
                return
            mid = (start + end) // 2
            if start <= idx <= mid:
                update_segment_tree(2 * node, start, mid, idx, val)
            else:
                update_segment_tree(2 * node + 1, mid + 1, end, idx, val)
            tree[node] = max(tree[2 * node], tree[2 * node + 1])

        def query_segment_tree(node, start, end, l, r):
            if r < start or end < l:
                return 0
            if l <= start and end <= r:
                return tree[node]
            mid = (start + end) // 2
            p1 = query_segment_tree(2 * node, start, mid, l, r)
            p2 = query_segment_tree(2 * node + 1, mid + 1, end, l, r)
            return max(p1, p2)

        update_segment_tree(1, 0, MAX_COORD, MAX_COORD, MAX_COORD)
        
        results = []
        for query in queries:
            q_type = query[0]
            if q_type == 1:
                x = query[1]
                
                idx = obstacles.bisect_left(x)
                L = obstacles[idx-1]
                R = obstacles[idx]
                
                obstacles.add(x)
                
                gap_lengths_at_endpoint[R].remove(R - L)
                new_max_R = gap_lengths_at_endpoint[R]._get_max()
                update_segment_tree(1, 0, MAX_COORD, R, new_max_R)
                
                gap_lengths_at_endpoint[x].add(x - L)
                new_max_x = gap_lengths_at_endpoint[x]._get_max()
                update_segment_tree(1, 0, MAX_COORD, x, new_max_x)
                
                gap_lengths_at_endpoint[R].add(R - x)
                new_max_R = gap_lengths_at_endpoint[R]._get_max()
                update_segment_tree(1, 0, MAX_COORD, R, new_max_R)
                
            else:
                x, sz = query[1], query[2]
                max_possible_block_size = query_segment_tree(1, 0, MAX_COORD, 0, x)
                results.append(max_possible_block_size >= sz)
                
        return results
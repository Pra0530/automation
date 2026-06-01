from typing import List

class Solution:
    def asteroidsDestroyed(self, mass: int, asteroids: List[int]) -> bool:
        asteroids.sort()
        
        current_mass = mass
        
        for asteroid_mass in asteroids:
            if current_mass >= asteroid_mass:
                current_mass += asteroid_mass
            else:
                return False
                
        return True
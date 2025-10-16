from objects.object import Object
import math

class Triangle(Object):
    def __init__(self, v0, v1, v2, material):
        super().__init__(material)
        self.v0 = v0
        self.v1 = v1
        self.v2 = v2
        
        # Calcular normal
        edge1 = [v1[i] - v0[i] for i in range(3)]
        edge2 = [v2[i] - v0[i] for i in range(3)]
        
        self.normal = [
            edge1[1] * edge2[2] - edge1[2] * edge2[1],
            edge1[2] * edge2[0] - edge1[0] * edge2[2],
            edge1[0] * edge2[1] - edge1[1] * edge2[0]
        ]
        
        length = math.sqrt(sum(n * n for n in self.normal))
        if length > 0:
            self.normal = [n / length for n in self.normal]
    
    def ray_intersect(self, ray_origin, ray_direction):
        EPSILON = 0.0000001
        
        edge1 = [self.v1[i] - self.v0[i] for i in range(3)]
        edge2 = [self.v2[i] - self.v0[i] for i in range(3)]
        
        h = [
            ray_direction[1] * edge2[2] - ray_direction[2] * edge2[1],
            ray_direction[2] * edge2[0] - ray_direction[0] * edge2[2],
            ray_direction[0] * edge2[1] - ray_direction[1] * edge2[0]
        ]
        
        a = sum(edge1[i] * h[i] for i in range(3))
        
        if abs(a) < EPSILON:
            return None
        
        f = 1.0 / a
        s = [ray_origin[i] - self.v0[i] for i in range(3)]
        u = f * sum(s[i] * h[i] for i in range(3))
        
        if u < 0.0 or u > 1.0:
            return None
        
        q = [
            s[1] * edge1[2] - s[2] * edge1[1],
            s[2] * edge1[0] - s[0] * edge1[2],
            s[0] * edge1[1] - s[1] * edge1[0]
        ]
        
        v = f * sum(ray_direction[i] * q[i] for i in range(3))
        
        if v < 0.0 or u + v > 1.0:
            return None
        
        t = f * sum(edge2[i] * q[i] for i in range(3))
        
        if t > EPSILON:
            return t
        
        return None
    
    def get_normal(self, point):
        return self.normal
"""
En esta clase se definiran las operaciones asignadas para un OBB (Oriented Bounding Box)
y sus atributos heredando de la clase "objetos".
OBB es una caja orientada que puede rotar en cualquier dirección.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from object import Object
from mathe import *
import math

class OBB(Object):
    def __init__(self, center, half_extents, rotation_angles=(0, 0, 0), material=None):
        """
        Constructor del OBB (Oriented Bounding Box)
        center: Centro del OBB [x, y, z]
        half_extents: Medias dimensiones en cada eje local [hx, hy, hz]
        rotation_angles: Ángulos de rotación en grados (pitch, yaw, roll) o (x, y, z)
        material: Material del OBB
        """
        super().__init__(material)
        self.center = center
        self.half_extents = half_extents
        self.rotation_angles = rotation_angles
        
        # Calcular los ejes locales del OBB basados en la rotación
        self.axes = self._calculate_rotation_matrix(rotation_angles)
    
    def _calculate_rotation_matrix(self, angles):
        """
        Calcula la matriz de rotación a partir de ángulos de Euler
        Retorna los tres ejes locales (u, v, w) del OBB
        """
        pitch, yaw, roll = [math.radians(a) for a in angles]
        
        # Matriz de rotación X (pitch)
        cos_p, sin_p = math.cos(pitch), math.sin(pitch)
        # Matriz de rotación Y (yaw)
        cos_y, sin_y = math.cos(yaw), math.sin(yaw)
        # Matriz de rotación Z (roll)
        cos_r, sin_r = math.cos(roll), math.sin(roll)
        
        # Combinación de rotaciones: Z * Y * X
        # Eje U (equivalente a X rotado)
        u = [
            cos_y * cos_r,
            cos_y * sin_r,
            -sin_y
        ]
        
        # Eje V (equivalente a Y rotado)
        v = [
            sin_p * sin_y * cos_r - cos_p * sin_r,
            sin_p * sin_y * sin_r + cos_p * cos_r,
            sin_p * cos_y
        ]
        
        # Eje W (equivalente a Z rotado)
        w = [
            cos_p * sin_y * cos_r + sin_p * sin_r,
            cos_p * sin_y * sin_r - sin_p * cos_r,
            cos_p * cos_y
        ]
        
        return [u, v, w]
    
    def _world_to_local(self, world_point):
        """Transforma un punto del espacio mundial al espacio local del OBB"""
        # Trasladar al origen del OBB
        relative = vector_subtract(world_point, self.center)
        
        # Proyectar sobre los ejes locales
        local = [
            dot_product(relative, self.axes[0]),
            dot_product(relative, self.axes[1]),
            dot_product(relative, self.axes[2])
        ]
        
        return local
    
    def _local_to_world(self, local_point):
        """Transforma un punto del espacio local al espacio mundial"""
        world = [
            self.axes[0][i] * local_point[0] + 
            self.axes[1][i] * local_point[1] + 
            self.axes[2][i] * local_point[2]
            for i in range(3)
        ]
        
        return vector_add(world, self.center)
    
    def ray_intersect(self, ray_origin, ray_direction):
        """
        Calcula la intersección de un rayo con el OBB
        Transforma el rayo al espacio local y usa el algoritmo slab
        """
        # Transformar el rayo al espacio local del OBB
        local_origin = self._world_to_local(ray_origin)
        local_direction = [
            dot_product(ray_direction, self.axes[0]),
            dot_product(ray_direction, self.axes[1]),
            dot_product(ray_direction, self.axes[2])
        ]
        
        # Usar el algoritmo slab en el espacio local
        t_min = float('-inf')
        t_max = float('inf')
        
        for i in range(3):
            if abs(local_direction[i]) < 1e-10:
                # Rayo paralelo al slab
                if abs(local_origin[i]) > self.half_extents[i]:
                    return None
            else:
                # Calcular intersecciones con los planos del slab
                t1 = (-self.half_extents[i] - local_origin[i]) / local_direction[i]
                t2 = (self.half_extents[i] - local_origin[i]) / local_direction[i]
                
                if t1 > t2:
                    t1, t2 = t2, t1
                
                t_min = max(t_min, t1)
                t_max = min(t_max, t2)
                
                if t_min > t_max:
                    return None
        
        # Retornar la intersección más cercana válida
        if t_min > 0.001:
            return t_min
        elif t_max > 0.001:
            return t_max
        
        return None
    
    def get_normal(self, point):
        """
        Calcula la normal del OBB en un punto
        """
        # Transformar el punto al espacio local
        local_point = self._world_to_local(point)
        
        # Encontrar qué cara está más cerca
        epsilon = 0.001
        local_normal = [0, 0, 0]
        
        # Verificar cada eje
        for i in range(3):
            if abs(local_point[i] - self.half_extents[i]) < epsilon:
                local_normal[i] = 1
                break
            elif abs(local_point[i] + self.half_extents[i]) < epsilon:
                local_normal[i] = -1
                break
        
        # Si no encontramos una cara exacta, usar la componente más cercana
        if local_normal == [0, 0, 0]:
            max_component = 0
            max_ratio = abs(local_point[0] / self.half_extents[0])
            
            for i in range(1, 3):
                ratio = abs(local_point[i] / self.half_extents[i])
                if ratio > max_ratio:
                    max_ratio = ratio
                    max_component = i
            
            local_normal[max_component] = 1 if local_point[max_component] > 0 else -1
        
        # Transformar la normal de vuelta al espacio mundial
        world_normal = [
            self.axes[0][i] * local_normal[0] + 
            self.axes[1][i] * local_normal[1] + 
            self.axes[2][i] * local_normal[2]
            for i in range(3)
        ]
        
        return vector_normalize(world_normal)
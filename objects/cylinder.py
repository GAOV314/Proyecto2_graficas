"""
En esta clase se definiran las operaciones asignadas para un cilindro y sus atributos
heredando de la clase "objetos".
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from object import Object
from mathe import *
import math

class Cylinder(Object):
    def __init__(self, center, radius, height, axis='y', material=None):
        """
        Constructor del cilindro
        center: Centro del cilindro [x, y, z]
        radius: Radio del cilindro
        height: Altura del cilindro
        axis: Eje de orientación ('x', 'y', o 'z'). Default: 'y'
        material: Material del cilindro
        """
        super().__init__(material)
        self.center = center
        self.radius = radius
        self.height = height
        self.axis = axis.lower()
        
        # Calcular los límites del cilindro según el eje
        if self.axis == 'y':
            self.min_bound = center[1] - height / 2.0
            self.max_bound = center[1] + height / 2.0
        elif self.axis == 'x':
            self.min_bound = center[0] - height / 2.0
            self.max_bound = center[0] + height / 2.0
        else:  # 'z'
            self.min_bound = center[2] - height / 2.0
            self.max_bound = center[2] + height / 2.0
    
    def ray_intersect(self, ray_origin, ray_direction):
        """
        Calcula la intersección de un rayo con el cilindro
        Cilindro infinito cortado por dos planos perpendiculares
        """
        # Trasladar al espacio local del cilindro
        oc = vector_subtract(ray_origin, self.center)
        
        if self.axis == 'y':
            # Cilindro alineado con el eje Y
            # Ecuación: x² + z² = r²
            ox, oz = oc[0], oc[2]
            dx, dz = ray_direction[0], ray_direction[2]
            axis_component = 1  # índice Y
        elif self.axis == 'x':
            # Cilindro alineado con el eje X
            # Ecuación: y² + z² = r²
            ox, oz = oc[1], oc[2]
            dx, dz = ray_direction[1], ray_direction[2]
            axis_component = 0  # índice X
        else:  # 'z'
            # Cilindro alineado con el eje Z
            # Ecuación: x² + y² = r²
            ox, oz = oc[0], oc[1]
            dx, dz = ray_direction[0], ray_direction[1]
            axis_component = 2  # índice Z
        
        # Coeficientes de la ecuación cuadrática at² + bt + c = 0
        a = dx * dx + dz * dz
        b = 2.0 * (ox * dx + oz * dz)
        c = ox * ox + oz * oz - self.radius * self.radius
        
        # Si a es muy pequeño, el rayo es paralelo al cilindro
        if abs(a) < 1e-10:
            return None
        
        # Calcular discriminante
        discriminant = b * b - 4.0 * a * c
        
        if discriminant < 0:
            return None  # No hay intersección con el cilindro infinito
        
        # Calcular las dos soluciones
        sqrt_discriminant = math.sqrt(discriminant)
        t1 = (-b - sqrt_discriminant) / (2.0 * a)
        t2 = (-b + sqrt_discriminant) / (2.0 * a)
        
        # Verificar si las intersecciones están dentro de los límites de altura
        def is_within_bounds(t):
            if t <= 0.001:
                return False
            point = vector_add(ray_origin, vector_multiply(ray_direction, t))
            axis_coord = point[axis_component]
            return self.min_bound <= axis_coord <= self.max_bound
        
        # Probar ambas intersecciones
        if is_within_bounds(t1):
            return t1
        elif is_within_bounds(t2):
            return t2
        
        # Si ninguna intersección lateral es válida, verificar las tapas
        return self._intersect_caps(ray_origin, ray_direction, axis_component)
    
    def _intersect_caps(self, ray_origin, ray_direction, axis_component):
        """Calcula la intersección con las tapas del cilindro"""
        closest_t = None
        
        for bound in [self.min_bound, self.max_bound]:
            # Calcular t para el plano de la tapa
            if abs(ray_direction[axis_component]) < 1e-10:
                continue  # Rayo paralelo a la tapa
            
            t = (bound - ray_origin[axis_component]) / ray_direction[axis_component]
            
            if t <= 0.001:
                continue
            
            # Verificar si el punto está dentro del radio de la tapa
            point = vector_add(ray_origin, vector_multiply(ray_direction, t))
            
            if self.axis == 'y':
                dx = point[0] - self.center[0]
                dz = point[2] - self.center[2]
            elif self.axis == 'x':
                dx = point[1] - self.center[1]
                dz = point[2] - self.center[2]
            else:  # 'z'
                dx = point[0] - self.center[0]
                dz = point[1] - self.center[1]
            
            distance_sq = dx * dx + dz * dz
            
            if distance_sq <= self.radius * self.radius:
                if closest_t is None or t < closest_t:
                    closest_t = t
        
        return closest_t
    
    def get_normal(self, point):
        """
        Calcula la normal del cilindro en un punto
        """
        epsilon = 0.001
        
        if self.axis == 'y':
            axis_component = 1
            # Verificar si está en las tapas
            if abs(point[1] - self.min_bound) < epsilon:
                return [0, -1, 0]
            elif abs(point[1] - self.max_bound) < epsilon:
                return [0, 1, 0]
            # Normal en la superficie lateral
            normal = [
                point[0] - self.center[0],
                0,
                point[2] - self.center[2]
            ]
        elif self.axis == 'x':
            axis_component = 0
            # Verificar si está en las tapas
            if abs(point[0] - self.min_bound) < epsilon:
                return [-1, 0, 0]
            elif abs(point[0] - self.max_bound) < epsilon:
                return [1, 0, 0]
            # Normal en la superficie lateral
            normal = [
                0,
                point[1] - self.center[1],
                point[2] - self.center[2]
            ]
        else:  # 'z'
            axis_component = 2
            # Verificar si está en las tapas
            if abs(point[2] - self.min_bound) < epsilon:
                return [0, 0, -1]
            elif abs(point[2] - self.max_bound) < epsilon:
                return [0, 0, 1]
            # Normal en la superficie lateral
            normal = [
                point[0] - self.center[0],
                point[1] - self.center[1],
                0
            ]
        
        return vector_normalize(normal)
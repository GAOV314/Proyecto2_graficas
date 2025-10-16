"""
En esta clase se definiran las operaciones asiganadas para un elipsoide y sus atributos
herendando de la clase "objetos".
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from object import Object
from mathe import *
import math

class Ellipsoid(Object):
    def __init__(self, center, radii, material):
        """
        Constructor del elipsoide
        center: Centro del elipsoide [x, y, z]
        radii: Radios en cada eje [rx, ry, rz]
        material: Material del elipsoide
        """
        super().__init__(material)
        self.center = center
        self.radii = radii  # [rx, ry, rz]
    
    def ray_intersect(self, ray_origin, ray_direction):
        """
        Calcula la intersección de un rayo con el elipsoide
        Ecuación del elipsoide: (x/rx)² + (y/ry)² + (z/rz)² = 1
        """
        # Trasladar el rayo al espacio local del elipsoide
        oc = vector_subtract(ray_origin, self.center)
        
        # Escalar por los radios (normalizar el espacio)
        # P = O + tD, donde P está en el elipsoide
        # ((Ox + t*Dx)/rx)² + ((Oy + t*Dy)/ry)² + ((Oz + t*Dz)/rz)² = 1
        
        # Extraer componentes
        ox, oy, oz = oc[0], oc[1], oc[2]
        dx, dy, dz = ray_direction[0], ray_direction[1], ray_direction[2]
        rx, ry, rz = self.radii[0], self.radii[1], self.radii[2]
        
        # Evitar división por cero
        if abs(rx) < 1e-10 or abs(ry) < 1e-10 or abs(rz) < 1e-10:
            return None
        
        # Coeficientes de la ecuación cuadrática at² + bt + c = 0
        a = (dx/rx)**2 + (dy/ry)**2 + (dz/rz)**2
        b = 2.0 * ((ox*dx)/(rx*rx) + (oy*dy)/(ry*ry) + (oz*dz)/(rz*rz))
        c = (ox/rx)**2 + (oy/ry)**2 + (oz/rz)**2 - 1.0
        
        # Calcular discriminante
        discriminant = b*b - 4.0*a*c
        
        if discriminant < 0:
            return None  # No hay intersección
        
        # Calcular las dos soluciones
        sqrt_discriminant = math.sqrt(discriminant)
        t1 = (-b - sqrt_discriminant) / (2.0 * a)
        t2 = (-b + sqrt_discriminant) / (2.0 * a)
        
        # Retornar la intersección más cercana que sea positiva
        if t1 > 0.001:
            return t1
        elif t2 > 0.001:
            return t2
        else:
            return None
    
    def get_normal(self, point):
        """
        Calcula la normal del elipsoide en un punto
        La normal se calcula como el gradiente de la función implícita
        """
        # Trasladar al espacio local
        local_point = vector_subtract(point, self.center)
        x, y, z = local_point[0], local_point[1], local_point[2]
        rx, ry, rz = self.radii[0], self.radii[1], self.radii[2]
        
        # Evitar división por cero
        if abs(rx) < 1e-10 or abs(ry) < 1e-10 or abs(rz) < 1e-10:
            return [0, 1, 0]
        
        # Gradiente de f(x,y,z) = (x/rx)² + (y/ry)² + (z/rz)² - 1
        # ∇f = [2x/rx², 2y/ry², 2z/rz²]
        normal = [
            2.0 * x / (rx * rx),
            2.0 * y / (ry * ry),
            2.0 * z / (rz * rz)
        ]
        
        return vector_normalize(normal)
"""
En esta clase se definiran las operaciones asiganadas para un toroide y sus atributos
herendando de la clase "objetos".
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from object import Object
from mathe import *
import math

class Torus(Object):
    def __init__(self, center, major_radius, minor_radius, material):
        """
        Constructor del toroide
        center: Centro del toroide
        major_radius: Radio mayor (del centro al tubo) - R
        minor_radius: Radio menor (grosor del tubo) - r
        """
        super().__init__(material)
        self.center = center
        self.major_radius = major_radius  # R
        self.minor_radius = minor_radius  # r
    
    def ray_intersect(self, ray_origin, ray_direction):
        """
        Calcula la intersección de un rayo con el toroide
        Usa el método analítico para resolver la ecuación cuártica
        """
        # Trasladar el rayo al espacio local del toroide
        origin = vector_subtract(ray_origin, self.center)
        direction = ray_direction
        
        R = self.major_radius
        r = self.minor_radius
        
        # Extraer componentes
        ox, oy, oz = origin[0], origin[1], origin[2]
        dx, dy, dz = direction[0], direction[1], direction[2]
        
        # Coeficientes para la ecuación cuártica
        # La ecuación del toroide: (sqrt(x²+z²) - R)² + y² = r²
        # Expandiendo con el rayo P = O + tD
        
        # Precalcular términos comunes
        sum_d = dx*dx + dy*dy + dz*dz
        e = ox*ox + oy*oy + oz*oz - R*R - r*r
        f = ox*dx + oy*dy + oz*dz
        
        # Coeficientes de t⁴ + At³ + Bt² + Ct + D = 0
        A = 4.0 * f
        B = 2.0 * (e + 2.0*f*f + 2.0*R*R*(dy*dy))
        C = 4.0 * (f*e + 2.0*R*R*oy*dy)
        D = e*e - 4.0*R*R*(r*r - oy*oy)
        
        # Resolver la cuártica
        roots = self._solve_quartic_robust(1.0, A, B, C, D)
        
        # Encontrar la raíz positiva más pequeña
        min_t = None
        for t in roots:
            if t > 0.001:  # Evitar auto-intersección
                if min_t is None or t < min_t:
                    min_t = t
        
        return min_t
    
    def _solve_quartic_robust(self, a, b, c, d, e):
        """
        Resuelve ax⁴ + bx³ + cx² + dx + e = 0
        Método más robusto usando Ferrari
        """
        if abs(a) < 1e-10:
            return self._solve_cubic(b, c, d, e)
        
        # Normalizar
        b /= a
        c /= a
        d /= a
        e /= a
        
        # Convertir a forma deprimida x⁴ + px² + qx + r = 0
        p = c - 3.0*b*b/8.0
        q = b*b*b/8.0 - b*c/2.0 + d
        r = -3.0*b*b*b*b/256.0 + b*b*c/16.0 - b*d/4.0 + e
        
        roots = []
        
        # Si q = 0, tenemos una biquadrática
        if abs(q) < 1e-10:
            # x⁴ + px² + r = 0
            # y = x², entonces y² + py + r = 0
            disc = p*p - 4.0*r
            if disc >= 0:
                sqrt_disc = math.sqrt(disc)
                y1 = (-p + sqrt_disc) / 2.0
                y2 = (-p - sqrt_disc) / 2.0
                
                if y1 >= 0:
                    sqrt_y1 = math.sqrt(y1)
                    roots.extend([sqrt_y1 - b/4.0, -sqrt_y1 - b/4.0])
                
                if y2 >= 0 and abs(y2 - y1) > 1e-10:
                    sqrt_y2 = math.sqrt(y2)
                    roots.extend([sqrt_y2 - b/4.0, -sqrt_y2 - b/4.0])
        else:
            # Resolver usando el método de Ferrari
            # Resolver la cúbica resolvente: 8m³ + 8pm² + (2p²-8r)m - q² = 0
            cubic_roots = self._solve_cubic(8.0, 8.0*p, 2.0*p*p - 8.0*r, -q*q)
            
            if cubic_roots:
                m = cubic_roots[0]
                
                # Calcular las raíces
                if m >= 0:
                    sqrt_2m = math.sqrt(2.0 * m)
                    
                    if abs(sqrt_2m) > 1e-10:
                        # Primera cuadrática: x² + sqrt(2m)x + (p/2 + m - q/(2sqrt(2m))) = 0
                        a1 = 1.0
                        b1 = sqrt_2m
                        c1 = p/2.0 + m - q/(2.0*sqrt_2m)
                        
                        roots1 = self._solve_quadratic_simple(a1, b1, c1)
                        roots.extend([x - b/4.0 for x in roots1])
                        
                        # Segunda cuadrática: x² - sqrt(2m)x + (p/2 + m + q/(2sqrt(2m))) = 0
                        a2 = 1.0
                        b2 = -sqrt_2m
                        c2 = p/2.0 + m + q/(2.0*sqrt_2m)
                        
                        roots2 = self._solve_quadratic_simple(a2, b2, c2)
                        roots.extend([x - b/4.0 for x in roots2])
        
        return roots
    
    def _solve_cubic(self, a, b, c, d):
        """Resuelve ax³ + bx² + cx + d = 0"""
        if abs(a) < 1e-10:
            return self._solve_quadratic_simple(b, c, d)
        
        # Normalizar
        b /= a
        c /= a
        d /= a
        
        # Convertir a forma deprimida t³ + pt + q = 0
        p = (3.0*c - b*b) / 3.0
        q = (2.0*b*b*b - 9.0*b*c + 27.0*d) / 27.0
        
        roots = []
        
        # Discriminante
        disc = (q*q/4.0) + (p*p*p/27.0)
        
        if disc > 1e-10:
            # Una raíz real
            sqrt_disc = math.sqrt(disc)
            u = self._cbrt(-q/2.0 + sqrt_disc)
            v = self._cbrt(-q/2.0 - sqrt_disc)
            roots.append(u + v - b/3.0)
        elif disc < -1e-10:
            # Tres raíces reales
            r = math.sqrt(-p*p*p/27.0)
            if abs(r) > 1e-10:
                theta = math.acos(-q/(2.0*r))
                r_cbrt = self._cbrt(r)
                
                for k in range(3):
                    angle = (theta + 2.0*math.pi*k) / 3.0
                    roots.append(2.0*r_cbrt*math.cos(angle) - b/3.0)
        else:
            # Raíces múltiples
            if abs(q) < 1e-10:
                roots.append(-b/3.0)
            else:
                u = self._cbrt(-q/2.0)
                roots.extend([2.0*u - b/3.0, -u - b/3.0])
        
        return roots
    
    def _solve_quadratic_simple(self, a, b, c):
        """Resuelve ax² + bx + c = 0"""
        if abs(a) < 1e-10:
            if abs(b) < 1e-10:
                return []
            return [-c/b]
        
        disc = b*b - 4.0*a*c
        
        if disc < 0:
            return []
        
        sqrt_disc = math.sqrt(disc)
        return [
            (-b + sqrt_disc) / (2.0*a),
            (-b - sqrt_disc) / (2.0*a)
        ]
    
    def _cbrt(self, x):
        """Raíz cúbica que funciona con negativos"""
        if x >= 0:
            return pow(x, 1.0/3.0)
        else:
            return -pow(abs(x), 1.0/3.0)
    
    def get_normal(self, point):
        """
        Calcula la normal del toroide en un punto
        """
        # Trasladar al espacio local
        local_point = vector_subtract(point, self.center)
        x, y, z = local_point[0], local_point[1], local_point[2]
        
        R = self.major_radius
        r = self.minor_radius
        
        # Calcular la distancia desde el eje Y (centro del toroide)
        distance_from_y_axis = math.sqrt(x*x + z*z)
        
        if distance_from_y_axis < 1e-6:
            # Punto en el eje Y, usar una normal por defecto
            return vector_normalize([1, 0, 0])
        
        # Calcular el punto más cercano en el círculo mayor
        factor = R / distance_from_y_axis
        circle_point = [x * factor, 0, z * factor]
        
        # La normal apunta desde el punto del círculo mayor hacia el punto en la superficie
        normal = [
            local_point[0] - circle_point[0],
            local_point[1] - circle_point[1],
            local_point[2] - circle_point[2]
        ]
        
        return vector_normalize(normal)
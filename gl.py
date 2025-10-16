"""
Ray Tracer - Gráficas de Computadora
Laboratorio #8 - Templo Asiático
GAOV314 - 2025-10-16 04:36:50 UTC
VERSIÓN: TEMPLO CENTRAL + TEMPLOS LATERALES + MODELOS .OBJ + TEXTURAS MTL
"""
import pygame
import math
import struct
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from objects.object import Material, Light
from objects.plane import Plane
from objects.disk import Disk
from objects.triangle import Triangle
from objects.cube import Cube
from objects.torus import Torus
from objects.ellipsoid import Ellipsoid
from objects.cylinder import Cylinder
from objects.obb import OBB
from mathe import *

RAYTRACER = 3 

class SimpleEnvironmentMap:
    """Environment map con debugging integrado"""
    def __init__(self, filename):
        self.width = 0
        self.height = 0
        self.pixels = []
        self.loaded = False
        self.filename = filename
        self.load_image(filename)
    
    def load_image(self, filename):
        """Carga una imagen usando pygame (soporta JPG, PNG, etc.)"""
        try:
            if not os.path.exists(filename):
                return False
            
            file_size = os.path.getsize(filename)
            size_mb = file_size / (1024 * 1024)
            
            print(f"      → Tamaño: {size_mb:.2f} MB")
            print(f"      → Cargando imagen...", end=" ")
            surface = pygame.image.load(filename)
            self.width = surface.get_width()
            self.height = surface.get_height()
            print(f"✓")
            
            print(f"      → Dimensiones: {self.width}x{self.height}")
            print(f"      → Convirtiendo píxeles...", end=" ")
            
            self.pixels = []
            total_pixels = self.width * self.height
            
            for y in range(self.height):
                row = []
                for x in range(self.width):
                    color = surface.get_at((x, y))
                    normalized_color = [
                        color.r / 255.0, 
                        color.g / 255.0, 
                        color.b / 255.0
                    ]
                    row.append(normalized_color)
                self.pixels.append(row)
            
            print(f"✓ ({total_pixels:,} píxeles)")
            self.loaded = True
            return True
            
        except pygame.error as e:
            print(f"✗")
            print(f"      ERROR Pygame: {e}")
            self.loaded = False
            return False
        except Exception as e:
            print(f"✗")
            print(f"      ERROR: {e}")
            self.loaded = False
            return False
    
    def sample(self, direction):
        """Muestrea el environment map basado en la dirección del rayo"""
        if not self.loaded or not self.pixels:
            return [0.5, 0.7, 0.9]
        
        try:
            dx, dy, dz = direction[0], direction[1], direction[2]
            length = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            if length > 0:
                dx /= length
                dy /= length
                dz /= length
            
            u = 0.5 + math.atan2(dz, dx) / (2.0 * math.pi)
            v = 0.5 - math.asin(max(-1.0, min(1.0, dy))) / math.pi
            
            x = int(u * (self.width - 1))
            y = int(v * (self.height - 1))
            
            x = max(0, min(self.width - 1, x))
            y = max(0, min(self.height - 1, y))
            
            return self.pixels[y][x]
            
        except Exception as e:
            return [0.5, 0.7, 0.9]

class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        
        self.render_scale = 1.0
        self.render_width = int(self.width / self.render_scale)
        self.render_height = int(self.height / self.render_scale)
        
        self.background_color = [0.08, 0.08, 0.10]
        self.objects = []
        self.lights = []
        self.camera_position = [0, 0, 0]
        self.environment_map = None
        self.raytracing_completed = False
        self.rendered_surface = None
        
        self.fov = 60
        self.aspect_ratio = self.width / self.height
        self.current_line = 0
        self.use_antialiasing = False
        
        total_pixels = self.render_width * self.render_height
        megapixels = total_pixels / 1_000_000
        
        print(f"⚡ Renderer - Modo RÁPIDO")
        print(f"   Resolución: {self.render_width}x{self.render_height}")
        print(f"   Píxeles: {total_pixels:,} ({megapixels:.2f} MP)")
        
    def set_camera(self, position):
        self.camera_position = position
        
    def add_object(self, obj):
        self.objects.append(obj)
        
    def add_light(self, light):
        self.lights.append(light)
        
    def load_environment_map(self, filename):
        """Carga un environment map"""
        try:
            self.environment_map = SimpleEnvironmentMap(filename)
            if self.environment_map.loaded:
                return True
            else:
                self.environment_map = None
                return False
        except Exception as e:
            print(f"✗ Error: {e}")
            self.environment_map = None
            return False
    
    def create_temple_scene(self):
        """ESCENA: TEMPLO CENTRAL + TEMPLOS LATERALES + MODELOS .OBJ CON TEXTURAS"""
        self.objects.clear()
        self.lights.clear()
        
        print("🏯 Construyendo escena completa con 3 templos + modelos .obj con texturas...")
        
        SCALE = 1.5
        
        # ========== MATERIALES ==========
        
        wood_red_bright = Material(
            diffuse=(0.8, 0.2, 0.15),
            specular=(0.3, 0.15, 0.15),
            ambient=(0.3, 0.08, 0.05),
            shininess=35,
            reflectivity=0.1,
            transparency=0.0
        )
        
        wood_red_dark = Material(
            diffuse=(0.6, 0.15, 0.1),
            specular=(0.2, 0.1, 0.1),
            ambient=(0.2, 0.05, 0.03),
            shininess=25,
            reflectivity=0.05,
            transparency=0.0
        )
        
        wood_dark = Material(
            diffuse=(0.35, 0.25, 0.18),
            specular=(0.15, 0.15, 0.15),
            ambient=(0.15, 0.12, 0.08),
            shininess=30,
            reflectivity=0.08,
            transparency=0.0
        )
        
        stone_light = Material(
            diffuse=(0.65, 0.65, 0.67),
            specular=(0.15, 0.15, 0.15),
            ambient=(0.22, 0.22, 0.23),
            shininess=15,
            reflectivity=0.05,
            transparency=0.0
        )
        
        stone_dark = Material(
            diffuse=(0.4, 0.4, 0.42),
            specular=(0.1, 0.1, 0.1),
            ambient=(0.15, 0.15, 0.16),
            shininess=10,
            reflectivity=0.02,
            transparency=0.0
        )
        
        wall_gray_light = Material(
            diffuse=(0.7, 0.7, 0.72),
            specular=(0.12, 0.12, 0.12),
            ambient=(0.25, 0.25, 0.26),
            shininess=15,
            reflectivity=0.03,
            transparency=0.0
        )
        
        roof_graphite = Material(
            diffuse=(0.25, 0.25, 0.27),
            specular=(0.08, 0.08, 0.08),
            ambient=(0.1, 0.1, 0.11),
            shininess=12,
            reflectivity=0.02,
            transparency=0.0
        )
        
        roof_green = Material(
            diffuse=(0.25, 0.55, 0.35),
            specular=(0.4, 0.5, 0.4),
            ambient=(0.1, 0.22, 0.14),
            shininess=50,
            reflectivity=0.2,
            transparency=0.0
        )
        
        roof_green_dark = Material(
            diffuse=(0.15, 0.4, 0.25),
            specular=(0.3, 0.4, 0.3),
            ambient=(0.06, 0.16, 0.1),
            shininess=45,
            reflectivity=0.15,
            transparency=0.0
        )
        
        gold_bright = Material(
            diffuse=(0.9, 0.75, 0.25),
            specular=(1.0, 0.9, 0.6),
            ambient=(0.35, 0.3, 0.12),
            shininess=120,
            reflectivity=0.7,
            transparency=0.0
        )
        
        gold_dark = Material(
            diffuse=(0.7, 0.55, 0.15),
            specular=(0.8, 0.7, 0.4),
            ambient=(0.25, 0.2, 0.08),
            shininess=100,
            reflectivity=0.5,
            transparency=0.0
        )
        
        bronze = Material(
            diffuse=(0.7, 0.5, 0.3),
            specular=(0.8, 0.6, 0.4),
            ambient=(0.25, 0.18, 0.12),
            shininess=90,
            reflectivity=0.4,
            transparency=0.0
        )
        
        drum_red = Material(
            diffuse=(0.85, 0.15, 0.1),
            specular=(0.4, 0.2, 0.2),
            ambient=(0.3, 0.05, 0.03),
            shininess=40,
            reflectivity=0.15,
            transparency=0.0
        )
        
        drum_gold = Material(
            diffuse=(0.95, 0.8, 0.3),
            specular=(1.0, 0.95, 0.7),
            ambient=(0.4, 0.35, 0.15),
            shininess=130,
            reflectivity=0.8,
            transparency=0.0
        )
        
        floor_wood = Material(
            diffuse=(0.5, 0.4, 0.3),
            specular=(0.08, 0.08, 0.08),
            ambient=(0.18, 0.15, 0.12),
            shininess=20,
            reflectivity=0.05,
            transparency=0.0
        )
        
        # ========== SUELO ==========
        
        main_floor = Plane([0, -2.0, 0], [0, 1, 0], floor_wood)
        self.add_object(main_floor)
        
        # ========== TEMPLO CENTRAL ==========
        
        print("   🏯 Construyendo templo central...")
        
        # Bases
        base_layer_1 = OBB(center=[0, -1.85, -5.5*SCALE], half_extents=[5.5*SCALE, 0.15*SCALE, 4.5*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
        self.add_object(base_layer_1)
        
        base_layer_2 = OBB(center=[0, -1.68, -5.5*SCALE], half_extents=[5.2*SCALE, 0.12*SCALE, 4.2*SCALE], rotation_angles=(0, 0, 0), material=stone_dark)
        self.add_object(base_layer_2)
        
        platform_main = OBB(center=[0, -1.5, -5.5*SCALE], half_extents=[4.5*SCALE, 0.18*SCALE, 3.8*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
        self.add_object(platform_main)
        
        # Escalones
        for i in range(5):
            step = OBB(center=[0, -1.35 + i*0.12*SCALE, -1.8*SCALE + i*0.35*SCALE], half_extents=[(3.2 - i*0.15)*SCALE, 0.06*SCALE, 0.35*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
            self.add_object(step)
            
            step_edge = OBB(center=[0, -1.35 + i*0.12*SCALE - 0.05*SCALE, -1.8*SCALE + i*0.35*SCALE + 0.3*SCALE], half_extents=[(3.2 - i*0.15)*SCALE, 0.03*SCALE, 0.08*SCALE], rotation_angles=(0, 0, 0), material=stone_dark)
            self.add_object(step_edge)
        
        # Columnas
        column_positions = [
            [-2.8*SCALE, -0.9, -3.2*SCALE],
            [2.8*SCALE, -0.9, -3.2*SCALE],
            [-2.8*SCALE, -0.9, -5.5*SCALE],
            [2.8*SCALE, -0.9, -5.5*SCALE],
            [-2.8*SCALE, -0.9, -7.8*SCALE],
            [2.8*SCALE, -0.9, -7.8*SCALE],
        ]
        
        for pos in column_positions:
            column_base = Cylinder(center=[pos[0], pos[1] - 0.2*SCALE, pos[2]], radius=0.35*SCALE, height=0.25*SCALE, axis='y', material=stone_dark)
            self.add_object(column_base)
            
            column_main = Cylinder(center=[pos[0], pos[1] + 1.2*SCALE, pos[2]], radius=0.3*SCALE, height=3.0*SCALE, axis='y', material=wood_red_bright)
            self.add_object(column_main)
            
            for ring_i in range(3):
                ring_y = pos[1] + 0.4*SCALE + ring_i * 1.0*SCALE
                ring = Torus(center=[pos[0], ring_y, pos[2]], major_radius=0.32*SCALE, minor_radius=0.04*SCALE, material=gold_dark)
                self.add_object(ring)
            
            capitel = OBB(center=[pos[0], pos[1] + 2.75*SCALE, pos[2]], half_extents=[0.42*SCALE, 0.15*SCALE, 0.42*SCALE], rotation_angles=(0, 0, 0), material=wood_red_dark)
            self.add_object(capitel)
            
            capitel_top = Cylinder(center=[pos[0], pos[1] + 2.95*SCALE, pos[2]], radius=0.38*SCALE, height=0.12*SCALE, axis='y', material=gold_bright)
            self.add_object(capitel_top)
        
        # Vigas principales
        beams_main = [
            ([0, 2.15*SCALE, -3.2*SCALE], [3.2*SCALE, 0.18*SCALE, 0.18*SCALE], 0),
            ([-2.8*SCALE, 2.15*SCALE, -5.5*SCALE], [0.18*SCALE, 0.18*SCALE, 2.8*SCALE], 0),
            ([2.8*SCALE, 2.15*SCALE, -5.5*SCALE], [0.18*SCALE, 0.18*SCALE, 2.8*SCALE], 0),
            ([0, 2.15*SCALE, -7.8*SCALE], [3.2*SCALE, 0.18*SCALE, 0.18*SCALE], 0),
        ]
        
        for pos, extents, rot in beams_main:
            beam = OBB(center=pos, half_extents=extents, rotation_angles=(0, 0, rot), material=wood_dark)
            self.add_object(beam)
            
            beam_dec = OBB(center=[pos[0], pos[1] + 0.15*SCALE, pos[2]], half_extents=[extents[0] * 0.95, 0.08*SCALE, extents[2] * 0.95], rotation_angles=(0, 0, rot), material=wood_red_dark)
            self.add_object(beam_dec)
        
        # Vigas secundarias
        secondary_beams = [
            ([0, 2.0*SCALE, -4.35*SCALE], [0.12*SCALE, 0.12*SCALE, 1.2*SCALE], 0),
            ([0, 2.0*SCALE, -6.65*SCALE], [0.12*SCALE, 0.12*SCALE, 1.2*SCALE], 0),
            ([-1.4*SCALE, 2.0*SCALE, -5.5*SCALE], [1.2*SCALE, 0.12*SCALE, 0.12*SCALE], 0),
            ([1.4*SCALE, 2.0*SCALE, -5.5*SCALE], [1.2*SCALE, 0.12*SCALE, 0.12*SCALE], 0),
        ]
        
        for pos, extents, rot in secondary_beams:
            beam = OBB(center=pos, half_extents=extents, rotation_angles=(0, 0, rot), material=wood_dark)
            self.add_object(beam)
        
        # Soportes diagonales
        diagonal_supports = [
            ([-2.0*SCALE, 0.5*SCALE, -4.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], 35),
            ([-2.0*SCALE, 0.5*SCALE, -4.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], -35),
            ([2.0*SCALE, 0.5*SCALE, -4.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], 35),
            ([2.0*SCALE, 0.5*SCALE, -4.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], -35),
            ([-2.0*SCALE, 0.5*SCALE, -7.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], 35),
            ([-2.0*SCALE, 0.5*SCALE, -7.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], -35),
            ([2.0*SCALE, 0.5*SCALE, -7.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], 35),
            ([2.0*SCALE, 0.5*SCALE, -7.0*SCALE], [0.8*SCALE, 0.12*SCALE, 0.12*SCALE], -35),
        ]
        
        for pos, extents, rot in diagonal_supports:
            support = OBB(center=pos, half_extents=extents, rotation_angles=(0, 0, rot), material=wood_red_bright)
            self.add_object(support)
        
        # Techo
        roof_base_1 = Ellipsoid(center=[0, 2.45*SCALE, -5.5*SCALE], radii=[4.2*SCALE, 0.3*SCALE, 3.2*SCALE], material=roof_green_dark)
        self.add_object(roof_base_1)
        
        roof_base_2 = Ellipsoid(center=[0, 2.55*SCALE, -5.5*SCALE], radii=[4.0*SCALE, 0.25*SCALE, 3.0*SCALE], material=roof_green)
        self.add_object(roof_base_2)
        
        roof_border_1 = Torus(center=[0, 2.6*SCALE, -5.5*SCALE], major_radius=3.8*SCALE, minor_radius=0.08*SCALE, material=gold_dark)
        self.add_object(roof_border_1)
        
        roof_mid_1 = Ellipsoid(center=[0, 3.0*SCALE, -5.5*SCALE], radii=[3.5*SCALE, 0.28*SCALE, 2.6*SCALE], material=roof_green_dark)
        self.add_object(roof_mid_1)
        
        roof_mid_2 = Ellipsoid(center=[0, 3.1*SCALE, -5.5*SCALE], radii=[3.3*SCALE, 0.23*SCALE, 2.4*SCALE], material=roof_green)
        self.add_object(roof_mid_2)
        
        roof_border_2 = Torus(center=[0, 3.15*SCALE, -5.5*SCALE], major_radius=3.1*SCALE, minor_radius=0.07*SCALE, material=gold_dark)
        self.add_object(roof_border_2)
        
        roof_top_1 = Ellipsoid(center=[0, 3.5*SCALE, -5.5*SCALE], radii=[2.6*SCALE, 0.25*SCALE, 2.0*SCALE], material=roof_green_dark)
        self.add_object(roof_top_1)
        
        roof_top_2 = Ellipsoid(center=[0, 3.6*SCALE, -5.5*SCALE], radii=[2.4*SCALE, 0.2*SCALE, 1.8*SCALE], material=roof_green)
        self.add_object(roof_top_2)
        
        # Pináculo
        pinnacle_base = Cylinder(center=[0, 3.85*SCALE, -5.5*SCALE], radius=0.15*SCALE, height=0.3*SCALE, axis='y', material=gold_bright)
        self.add_object(pinnacle_base)
        
        pinnacle_sphere = Ellipsoid(center=[0, 4.1*SCALE, -5.5*SCALE], radii=[0.18*SCALE, 0.22*SCALE, 0.18*SCALE], material=gold_bright)
        self.add_object(pinnacle_sphere)
        
        pinnacle_top = Cylinder(center=[0, 4.35*SCALE, -5.5*SCALE], radius=0.08*SCALE, height=0.25*SCALE, axis='y', material=gold_bright)
        self.add_object(pinnacle_top)
        
        # Ornamentos de esquina
        corner_positions = [
            [-3.5*SCALE, 2.7*SCALE, -3.5*SCALE],
            [3.5*SCALE, 2.7*SCALE, -3.5*SCALE],
            [-3.5*SCALE, 2.7*SCALE, -7.5*SCALE],
            [3.5*SCALE, 2.7*SCALE, -7.5*SCALE],
        ]
        
        for pos in corner_positions:
            orn_base = Cylinder(center=[pos[0], pos[1] - 0.2*SCALE, pos[2]], radius=0.12*SCALE, height=0.3*SCALE, axis='y', material=bronze)
            self.add_object(orn_base)
            
            orn_torus = Torus(center=pos, major_radius=0.28*SCALE, minor_radius=0.09*SCALE, material=gold_bright)
            self.add_object(orn_torus)
            
            orn_sphere = Ellipsoid(center=pos, radii=[0.15*SCALE, 0.15*SCALE, 0.15*SCALE], material=gold_dark)
            self.add_object(orn_sphere)
            
            orn_top = Cylinder(center=[pos[0], pos[1] + 0.25*SCALE, pos[2]], radius=0.06*SCALE, height=0.2*SCALE, axis='y', material=gold_bright)
            self.add_object(orn_top)
        
        # Tambor central
        print("   🥁 Construyendo tambor central...")
        
        pedestal = Cylinder(center=[0, -0.7*SCALE, -5.5*SCALE], radius=0.6*SCALE, height=0.8*SCALE, axis='y', material=stone_light)
        self.add_object(pedestal)
        
        pedestal_top = Cylinder(center=[0, -0.25*SCALE, -5.5*SCALE], radius=0.65*SCALE, height=0.15*SCALE, axis='y', material=stone_dark)
        self.add_object(pedestal_top)
        
        drum_body = Cylinder(center=[0, 0.2*SCALE, -5.5*SCALE], radius=0.6*SCALE, height=1.4*SCALE, axis='x', material=drum_red)
        self.add_object(drum_body)
        
        drum_ring_1 = Torus(center=[-0.7*SCALE, 0.2*SCALE, -5.5*SCALE], major_radius=0.62*SCALE, minor_radius=0.06*SCALE, material=drum_gold)
        self.add_object(drum_ring_1)
        
        drum_ring_2 = Torus(center=[0, 0.2*SCALE, -5.5*SCALE], major_radius=0.62*SCALE, minor_radius=0.06*SCALE, material=drum_gold)
        self.add_object(drum_ring_2)
        
        drum_ring_3 = Torus(center=[0.7*SCALE, 0.2*SCALE, -5.5*SCALE], major_radius=0.62*SCALE, minor_radius=0.06*SCALE, material=drum_gold)
        self.add_object(drum_ring_3)
        
        drum_cap_left = Cylinder(center=[-0.7*SCALE, 0.2*SCALE, -5.5*SCALE], radius=0.65*SCALE, height=0.08*SCALE, axis='x', material=drum_gold)
        self.add_object(drum_cap_left)
        
        drum_cap_right = Cylinder(center=[0.7*SCALE, 0.2*SCALE, -5.5*SCALE], radius=0.65*SCALE, height=0.08*SCALE, axis='x', material=drum_gold)
        self.add_object(drum_cap_right)
        
        drum_ornament = Ellipsoid(center=[0, 0.9*SCALE, -5.5*SCALE], radii=[0.12*SCALE, 0.12*SCALE, 0.12*SCALE], material=gold_bright)
        self.add_object(drum_ornament)
        
        # Linternas
        lantern_positions = [
            [-3.8*SCALE, -0.2*SCALE, -5.5*SCALE],
            [3.8*SCALE, -0.2*SCALE, -5.5*SCALE],
        ]
        
        for pos in lantern_positions:
            post = Cylinder(center=[pos[0], pos[1] - 0.3*SCALE, pos[2]], radius=0.08*SCALE, height=1.2*SCALE, axis='y', material=wood_dark)
            self.add_object(post)
            
            lantern_base = Cylinder(center=[pos[0], pos[1] + 0.35*SCALE, pos[2]], radius=0.15*SCALE, height=0.1*SCALE, axis='y', material=bronze)
            self.add_object(lantern_base)
            
            lantern_body = Ellipsoid(center=[pos[0], pos[1] + 0.6*SCALE, pos[2]], radii=[0.22*SCALE, 0.35*SCALE, 0.22*SCALE], material=gold_bright)
            self.add_object(lantern_body)
        
        # ========== TEMPLO LATERAL IZQUIERDO ==========
        
        print("   🏯 Construyendo templo lateral izquierdo...")
        
        LEFT_X = -10.0 * SCALE
        LEFT_Z = -5.5 * SCALE
        
        # Bases
        left_base_1 = OBB(center=[LEFT_X, -1.85, LEFT_Z], half_extents=[4.5*SCALE, 0.15*SCALE, 5.5*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
        self.add_object(left_base_1)
        
        left_base_2 = OBB(center=[LEFT_X, -1.68, LEFT_Z], half_extents=[4.2*SCALE, 0.12*SCALE, 5.2*SCALE], rotation_angles=(0, 0, 0), material=stone_dark)
        self.add_object(left_base_2)
        
        left_platform = OBB(center=[LEFT_X, -1.5, LEFT_Z], half_extents=[3.8*SCALE, 0.18*SCALE, 4.5*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
        self.add_object(left_platform)
        
        # Columnas
        left_columns = [
            [LEFT_X + 3.2*SCALE, -0.9, LEFT_Z - 2.8*SCALE],
            [LEFT_X + 3.2*SCALE, -0.9, LEFT_Z],
            [LEFT_X + 3.2*SCALE, -0.9, LEFT_Z + 2.8*SCALE],
            [LEFT_X - 3.2*SCALE, -0.9, LEFT_Z - 2.8*SCALE],
            [LEFT_X - 3.2*SCALE, -0.9, LEFT_Z],
            [LEFT_X - 3.2*SCALE, -0.9, LEFT_Z + 2.8*SCALE],
        ]
        
        for col_pos in left_columns:
            col_base = Cylinder(center=[col_pos[0], col_pos[1] - 0.2*SCALE, col_pos[2]], radius=0.35*SCALE, height=0.25*SCALE, axis='y', material=stone_dark)
            self.add_object(col_base)
            
            col_main = Cylinder(center=[col_pos[0], col_pos[1] + 1.2*SCALE, col_pos[2]], radius=0.3*SCALE, height=3.0*SCALE, axis='y', material=wood_red_bright)
            self.add_object(col_main)
            
            for ring_i in range(3):
                ring_y = col_pos[1] + 0.4*SCALE + ring_i * 1.0*SCALE
                col_ring = Torus(center=[col_pos[0], ring_y, col_pos[2]], major_radius=0.32*SCALE, minor_radius=0.04*SCALE, material=gold_dark)
                self.add_object(col_ring)
            
            col_capitel = OBB(center=[col_pos[0], col_pos[1] + 2.75*SCALE, col_pos[2]], half_extents=[0.42*SCALE, 0.15*SCALE, 0.42*SCALE], rotation_angles=(0, 0, 0), material=wood_red_dark)
            self.add_object(col_capitel)
            
            col_capitel_top = Cylinder(center=[col_pos[0], col_pos[1] + 2.95*SCALE, col_pos[2]], radius=0.38*SCALE, height=0.12*SCALE, axis='y', material=gold_bright)
            self.add_object(col_capitel_top)
        
        # Vigas
        left_beams = [
            ([LEFT_X + 3.2*SCALE, 2.15*SCALE, LEFT_Z], [0.18*SCALE, 0.18*SCALE, 3.2*SCALE]),
            ([LEFT_X - 3.2*SCALE, 2.15*SCALE, LEFT_Z], [0.18*SCALE, 0.18*SCALE, 3.2*SCALE]),
            ([LEFT_X, 2.15*SCALE, LEFT_Z - 2.8*SCALE], [3.6*SCALE, 0.18*SCALE, 0.18*SCALE]),
            ([LEFT_X, 2.15*SCALE, LEFT_Z + 2.8*SCALE], [3.6*SCALE, 0.18*SCALE, 0.18*SCALE]),
        ]
        
        for beam_pos, beam_ext in left_beams:
            left_beam = OBB(center=beam_pos, half_extents=beam_ext, rotation_angles=(0, 0, 0), material=wood_dark)
            self.add_object(left_beam)
            
            left_beam_dec = OBB(center=[beam_pos[0], beam_pos[1] + 0.15*SCALE, beam_pos[2]], half_extents=[beam_ext[0] * 0.95, 0.08*SCALE, beam_ext[2] * 0.95], rotation_angles=(0, 0, 0), material=wood_red_dark)
            self.add_object(left_beam_dec)
        
        # Paredes
        left_wall_back = OBB(center=[LEFT_X - 3.2*SCALE, 0.425, LEFT_Z], half_extents=[0.25, 1.925, 2.8*SCALE], rotation_angles=(0, 0, 0), material=wood_red_dark)
        self.add_object(left_wall_back)
        
        left_wall_front_bottom = OBB(center=[LEFT_X, -0.3, LEFT_Z - 4.8*SCALE], half_extents=[3.0*SCALE, 1.2*SCALE, 0.25], rotation_angles=(0, 0, 0), material=wood_red_dark)
        self.add_object(left_wall_front_bottom)
        
        left_wall_back_bottom = OBB(center=[LEFT_X, -0.3, LEFT_Z + 4.8*SCALE], half_extents=[3.0*SCALE, 1.2*SCALE, 0.25], rotation_angles=(0, 0, 0), material=wood_red_dark)
        self.add_object(left_wall_back_bottom)
        
        # Techo
        left_roof_base_1 = Ellipsoid(center=[LEFT_X, 2.35*SCALE, LEFT_Z], radii=[3.2*SCALE, 0.3*SCALE, 4.2*SCALE], material=roof_green_dark)
        self.add_object(left_roof_base_1)
        
        left_roof_base_2 = Ellipsoid(center=[LEFT_X, 2.45*SCALE, LEFT_Z], radii=[3.0*SCALE, 0.25*SCALE, 4.0*SCALE], material=roof_green)
        self.add_object(left_roof_base_2)
        
        left_roof_border_1 = Torus(center=[LEFT_X, 2.5*SCALE, LEFT_Z], major_radius=3.6*SCALE, minor_radius=0.08*SCALE, material=gold_dark)
        self.add_object(left_roof_border_1)
        
        left_roof_mid_1 = Ellipsoid(center=[LEFT_X, 2.85*SCALE, LEFT_Z], radii=[2.6*SCALE, 0.28*SCALE, 3.5*SCALE], material=roof_green_dark)
        self.add_object(left_roof_mid_1)
        
        left_roof_mid_2 = Ellipsoid(center=[LEFT_X, 2.95*SCALE, LEFT_Z], radii=[2.4*SCALE, 0.23*SCALE, 3.3*SCALE], material=roof_green)
        self.add_object(left_roof_mid_2)
        
        left_roof_border_2 = Torus(center=[LEFT_X, 3.0*SCALE, LEFT_Z], major_radius=2.8*SCALE, minor_radius=0.07*SCALE, material=gold_dark)
        self.add_object(left_roof_border_2)
        
        left_roof_top_1 = Ellipsoid(center=[LEFT_X, 3.3*SCALE, LEFT_Z], radii=[2.0*SCALE, 0.25*SCALE, 2.6*SCALE], material=roof_green_dark)
        self.add_object(left_roof_top_1)
        
        left_roof_top_2 = Ellipsoid(center=[LEFT_X, 3.4*SCALE, LEFT_Z], radii=[1.8*SCALE, 0.2*SCALE, 2.4*SCALE], material=roof_green)
        self.add_object(left_roof_top_2)
        
        left_pinnacle_base = Cylinder(center=[LEFT_X, 3.65*SCALE, LEFT_Z], radius=0.15*SCALE, height=0.3*SCALE, axis='y', material=gold_bright)
        self.add_object(left_pinnacle_base)
        
        left_pinnacle_sphere = Ellipsoid(center=[LEFT_X, 3.9*SCALE, LEFT_Z], radii=[0.18*SCALE, 0.22*SCALE, 0.18*SCALE], material=gold_bright)
        self.add_object(left_pinnacle_sphere)
        
        left_pinnacle_top = Cylinder(center=[LEFT_X, 4.15*SCALE, LEFT_Z], radius=0.08*SCALE, height=0.25*SCALE, axis='y', material=gold_bright)
        self.add_object(left_pinnacle_top)
        
        # Ornamentos
        left_corner_positions = [
            [LEFT_X + 2.8*SCALE, 2.55*SCALE, LEFT_Z - 3.5*SCALE],
            [LEFT_X + 2.8*SCALE, 2.55*SCALE, LEFT_Z + 3.5*SCALE],
            [LEFT_X - 2.8*SCALE, 2.55*SCALE, LEFT_Z - 3.5*SCALE],
            [LEFT_X - 2.8*SCALE, 2.55*SCALE, LEFT_Z + 3.5*SCALE],
        ]
        
        for orn_pos in left_corner_positions:
            left_orn_base = Cylinder(center=[orn_pos[0], orn_pos[1] - 0.2*SCALE, orn_pos[2]], radius=0.12*SCALE, height=0.3*SCALE, axis='y', material=bronze)
            self.add_object(left_orn_base)
            
            left_orn_torus = Torus(center=orn_pos, major_radius=0.28*SCALE, minor_radius=0.09*SCALE, material=gold_bright)
            self.add_object(left_orn_torus)
            
            left_orn_sphere = Ellipsoid(center=orn_pos, radii=[0.15*SCALE, 0.15*SCALE, 0.15*SCALE], material=gold_dark)
            self.add_object(left_orn_sphere)
            
            left_orn_top = Cylinder(center=[orn_pos[0], orn_pos[1] + 0.25*SCALE, orn_pos[2]], radius=0.06*SCALE, height=0.2*SCALE, axis='y', material=gold_bright)
            self.add_object(left_orn_top)
        
        # ========== TEMPLO LATERAL DERECHO ==========
        
        print("   🏯 Construyendo templo lateral derecho...")
        
        RIGHT_X = 10.0 * SCALE
        RIGHT_Z = -5.5 * SCALE
        
        # Bases
        right_base_1 = OBB(center=[RIGHT_X, -1.85, RIGHT_Z], half_extents=[4.5*SCALE, 0.15*SCALE, 5.5*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
        self.add_object(right_base_1)
        
        right_base_2 = OBB(center=[RIGHT_X, -1.68, RIGHT_Z], half_extents=[4.2*SCALE, 0.12*SCALE, 5.2*SCALE], rotation_angles=(0, 0, 0), material=stone_dark)
        self.add_object(right_base_2)
        
        right_platform = OBB(center=[RIGHT_X, -1.5, RIGHT_Z], half_extents=[3.8*SCALE, 0.18*SCALE, 4.5*SCALE], rotation_angles=(0, 0, 0), material=stone_light)
        self.add_object(right_platform)
        
        # Columnas
        right_columns = [
            [RIGHT_X - 3.2*SCALE, -0.9, RIGHT_Z - 2.8*SCALE],
            [RIGHT_X - 3.2*SCALE, -0.9, RIGHT_Z],
            [RIGHT_X - 3.2*SCALE, -0.9, RIGHT_Z + 2.8*SCALE],
            [RIGHT_X + 3.2*SCALE, -0.9, RIGHT_Z - 2.8*SCALE],
            [RIGHT_X + 3.2*SCALE, -0.9, RIGHT_Z],
            [RIGHT_X + 3.2*SCALE, -0.9, RIGHT_Z + 2.8*SCALE],
        ]
        
        for col_pos in right_columns:
            col_base = Cylinder(center=[col_pos[0], col_pos[1] - 0.2*SCALE, col_pos[2]], radius=0.35*SCALE, height=0.25*SCALE, axis='y', material=stone_dark)
            self.add_object(col_base)
            
            col_main = Cylinder(center=[col_pos[0], col_pos[1] + 1.2*SCALE, col_pos[2]], radius=0.3*SCALE, height=3.0*SCALE, axis='y', material=wood_red_bright)
            self.add_object(col_main)
            
            for ring_i in range(3):
                ring_y = col_pos[1] + 0.4*SCALE + ring_i * 1.0*SCALE
                col_ring = Torus(center=[col_pos[0], ring_y, col_pos[2]], major_radius=0.32*SCALE, minor_radius=0.04*SCALE, material=gold_dark)
                self.add_object(col_ring)
            
            col_capitel = OBB(center=[col_pos[0], col_pos[1] + 2.75*SCALE, col_pos[2]], half_extents=[0.42*SCALE, 0.15*SCALE, 0.42*SCALE], rotation_angles=(0, 0, 0), material=wood_red_dark)
            self.add_object(col_capitel)
            
            col_capitel_top = Cylinder(center=[col_pos[0], col_pos[1] + 2.95*SCALE, col_pos[2]], radius=0.38*SCALE, height=0.12*SCALE, axis='y', material=gold_bright)
            self.add_object(col_capitel_top)
        
        # Vigas
        right_beams = [
            ([RIGHT_X - 3.2*SCALE, 2.15*SCALE, RIGHT_Z], [0.18*SCALE, 0.18*SCALE, 3.2*SCALE]),
            ([RIGHT_X + 3.2*SCALE, 2.15*SCALE, RIGHT_Z], [0.18*SCALE, 0.18*SCALE, 3.2*SCALE]),
            ([RIGHT_X, 2.15*SCALE, RIGHT_Z - 2.8*SCALE], [3.6*SCALE, 0.18*SCALE, 0.18*SCALE]),
            ([RIGHT_X, 2.15*SCALE, RIGHT_Z + 2.8*SCALE], [3.6*SCALE, 0.18*SCALE, 0.18*SCALE]),
        ]
        
        for beam_pos, beam_ext in right_beams:
            right_beam = OBB(center=beam_pos, half_extents=beam_ext, rotation_angles=(0, 0, 0), material=wood_dark)
            self.add_object(right_beam)
            
            right_beam_dec = OBB(center=[beam_pos[0], beam_pos[1] + 0.15*SCALE, beam_pos[2]], half_extents=[beam_ext[0] * 0.95, 0.08*SCALE, beam_ext[2] * 0.95], rotation_angles=(0, 0, 0), material=wood_red_dark)
            self.add_object(right_beam_dec)
        
        # Paredes
        right_wall_back = OBB(center=[RIGHT_X + 3.2*SCALE, 0.425, RIGHT_Z], half_extents=[0.25, 1.925, 2.8*SCALE], rotation_angles=(0, 0, 0), material=wood_red_dark)
        self.add_object(right_wall_back)
        
        right_wall_front_bottom = OBB(center=[RIGHT_X, -0.3, RIGHT_Z - 4.8*SCALE], half_extents=[3.0*SCALE, 1.2*SCALE, 0.25], rotation_angles=(0, 0, 0), material=wood_red_dark)
        self.add_object(right_wall_front_bottom)
        
        right_wall_back_bottom = OBB(center=[RIGHT_X, -0.3, RIGHT_Z + 4.8*SCALE], half_extents=[3.0*SCALE, 1.2*SCALE, 0.25], rotation_angles=(0, 0, 0), material=wood_red_dark)
        self.add_object(right_wall_back_bottom)
        
        # Techo
        right_roof_base_1 = Ellipsoid(center=[RIGHT_X, 2.35*SCALE, RIGHT_Z], radii=[3.2*SCALE, 0.3*SCALE, 4.2*SCALE], material=roof_green_dark)
        self.add_object(right_roof_base_1)
        
        right_roof_base_2 = Ellipsoid(center=[RIGHT_X, 2.45*SCALE, RIGHT_Z], radii=[3.0*SCALE, 0.25*SCALE, 4.0*SCALE], material=roof_green)
        self.add_object(right_roof_base_2)
        
        right_roof_border_1 = Torus(center=[RIGHT_X, 2.5*SCALE, RIGHT_Z], major_radius=3.6*SCALE, minor_radius=0.08*SCALE, material=gold_dark)
        self.add_object(right_roof_border_1)
        
        right_roof_mid_1 = Ellipsoid(center=[RIGHT_X, 2.85*SCALE, RIGHT_Z], radii=[2.6*SCALE, 0.28*SCALE, 3.5*SCALE], material=roof_green_dark)
        self.add_object(right_roof_mid_1)
        
        right_roof_mid_2 = Ellipsoid(center=[RIGHT_X, 2.95*SCALE, RIGHT_Z], radii=[2.4*SCALE, 0.23*SCALE, 3.3*SCALE], material=roof_green)
        self.add_object(right_roof_mid_2)
        
        right_roof_border_2 = Torus(center=[RIGHT_X, 3.0*SCALE, RIGHT_Z], major_radius=2.8*SCALE, minor_radius=0.07*SCALE, material=gold_dark)
        self.add_object(right_roof_border_2)
        
        right_roof_top_1 = Ellipsoid(center=[RIGHT_X, 3.3*SCALE, RIGHT_Z], radii=[2.0*SCALE, 0.25*SCALE, 2.6*SCALE], material=roof_green_dark)
        self.add_object(right_roof_top_1)
        
        right_roof_top_2 = Ellipsoid(center=[RIGHT_X, 3.4*SCALE, RIGHT_Z], radii=[1.8*SCALE, 0.2*SCALE, 2.4*SCALE], material=roof_green)
        self.add_object(right_roof_top_2)
        
        right_pinnacle_base = Cylinder(center=[RIGHT_X, 3.65*SCALE, RIGHT_Z], radius=0.15*SCALE, height=0.3*SCALE, axis='y', material=gold_bright)
        self.add_object(right_pinnacle_base)
        
        right_pinnacle_sphere = Ellipsoid(center=[RIGHT_X, 3.9*SCALE, RIGHT_Z], radii=[0.18*SCALE, 0.22*SCALE, 0.18*SCALE], material=gold_bright)
        self.add_object(right_pinnacle_sphere)
        
        right_pinnacle_top = Cylinder(center=[RIGHT_X, 4.15*SCALE, RIGHT_Z], radius=0.08*SCALE, height=0.25*SCALE, axis='y', material=gold_bright)
        self.add_object(right_pinnacle_top)
        
        # Ornamentos
        right_corner_positions = [
            [RIGHT_X - 2.8*SCALE, 2.55*SCALE, RIGHT_Z - 3.5*SCALE],
            [RIGHT_X - 2.8*SCALE, 2.55*SCALE, RIGHT_Z + 3.5*SCALE],
            [RIGHT_X + 2.8*SCALE, 2.55*SCALE, RIGHT_Z - 3.5*SCALE],
            [RIGHT_X + 2.8*SCALE, 2.55*SCALE, RIGHT_Z + 3.5*SCALE],
        ]
        
        for orn_pos in right_corner_positions:
            right_orn_base = Cylinder(center=[orn_pos[0], orn_pos[1] - 0.2*SCALE, orn_pos[2]], radius=0.12*SCALE, height=0.3*SCALE, axis='y', material=bronze)
            self.add_object(right_orn_base)
            
            right_orn_torus = Torus(center=orn_pos, major_radius=0.28*SCALE, minor_radius=0.09*SCALE, material=gold_bright)
            self.add_object(right_orn_torus)
            
            right_orn_sphere = Ellipsoid(center=orn_pos, radii=[0.15*SCALE, 0.15*SCALE, 0.15*SCALE], material=gold_dark)
            self.add_object(right_orn_sphere)
            
            right_orn_top = Cylinder(center=[orn_pos[0], orn_pos[1] + 0.25*SCALE, orn_pos[2]], radius=0.06*SCALE, height=0.2*SCALE, axis='y', material=gold_bright)
            self.add_object(right_orn_top)
        

        
        # ========== MURO TRASERO ==========
        
        print("   🧱 Construyendo muro...")
        
        wall_height = 5.0 * SCALE
        wall_y = 1.2 * SCALE
        wall_z = -10.5 * SCALE
        
        back_wall_main = OBB(center=[0, wall_y, wall_z], half_extents=[100.0, wall_height, 0.4], rotation_angles=(0, 0, 0), material=wall_gray_light)
        self.add_object(back_wall_main)
        
        num_pillars = 12
        pillar_spacing = 200.0 / (num_pillars - 1)
        
        for i in range(num_pillars):
            pillar_x = -100.0 + i * pillar_spacing
            pillar = Cylinder(center=[pillar_x, wall_y, wall_z + 0.6], radius=0.45, height=wall_height * 2.0, axis='y', material=wall_gray_light)
            self.add_object(pillar)
        
        roof_wall_y = wall_y + wall_height + 0.2
        
        wall_roof_base = Ellipsoid(center=[0, roof_wall_y + 0.3, wall_z], radii=[102.0, 0.5, 1.5], material=roof_graphite)
        self.add_object(wall_roof_base)
        
        wall_roof_top = Ellipsoid(center=[0, roof_wall_y + 0.65, wall_z], radii=[101.5, 0.4, 1.3], material=roof_graphite)
        self.add_object(wall_roof_top)
        
        wall_roof_ridge = OBB(center=[0, roof_wall_y + 1.0, wall_z], half_extents=[100.0, 0.12, 0.2], rotation_angles=(0, 0, 0), material=roof_graphite)
        self.add_object(wall_roof_ridge)
        
        # ========== ILUMINACIÓN ==========
        
        sun = Light(position=[0, 8*SCALE, 0], color=(1.0, 0.98, 0.9), intensity=1.5)
        self.add_light(sun)
        
        key_light = Light(position=[0, 3*SCALE, 5*SCALE], color=(1.0, 0.95, 0.85), intensity=1.0)
        self.add_light(key_light)
        
        drum_light = Light(position=[0, 2*SCALE, -5.5*SCALE], color=(1.0, 0.9, 0.7), intensity=1.2)
        self.add_light(drum_light)
        
        for pos in lantern_positions:
            lantern_light = Light(position=[pos[0], pos[1] + 0.6*SCALE, pos[2]], color=(1.0, 0.85, 0.6), intensity=0.7)
            self.add_light(lantern_light)
        
        left_temple_light = Light(position=[LEFT_X + 2*SCALE, 3*SCALE, LEFT_Z], color=(1.0, 0.9, 0.7), intensity=1.1)
        self.add_light(left_temple_light)
        
        right_temple_light = Light(position=[RIGHT_X - 2*SCALE, 3*SCALE, RIGHT_Z], color=(1.0, 0.9, 0.7), intensity=1.1)
        self.add_light(right_temple_light)
        
        fill_left = Light(position=[-8*SCALE, 2*SCALE, -2*SCALE], color=(0.8, 0.85, 1.0), intensity=0.6)
        self.add_light(fill_left)
        
        fill_right = Light(position=[8*SCALE, 2*SCALE, -2*SCALE], color=(0.8, 0.85, 1.0), intensity=0.6)
        self.add_light(fill_right)
        
        wall_light = Light(position=[0, 6*SCALE, -8*SCALE], color=(0.95, 0.95, 1.0), intensity=0.9)
        self.add_light(wall_light)
        
        ambient = Light(position=[0, 0, 0], color=(0.45, 0.45, 0.5), intensity=0.35)
        self.add_light(ambient)
        
        print(f"✓ Objetos: {len(self.objects)} | Luces: {len(self.lights)}")
        print(f"✓ Escena: 3 templos + modelos .obj (con texturas) + muro")
    
    def cast_ray(self, ray_origin, ray_direction, recursion_depth=0):
        """Ray casting con environment map"""
        if recursion_depth > 3:
            return [0, 0, 0]
        
        closest_t = float('inf')
        closest_object = None
        
        for obj in self.objects:
            t = obj.ray_intersect(ray_origin, ray_direction)
            if t is not None and t > 0.001 and t < closest_t:
                closest_t = t
                closest_object = obj
        
        if closest_object is None:
            if self.environment_map and self.environment_map.loaded:
                return self.environment_map.sample(ray_direction)
            else:
                return [0.4, 0.6, 0.85]
        
        intersection_point = [ray_origin[i] + closest_t * ray_direction[i] for i in range(3)]
        normal = closest_object.get_normal(intersection_point)
        
        color = self.calculate_lighting_optimized(intersection_point, normal, ray_direction, closest_object.material)
        
        if closest_object.material.reflectivity > 0.05 and recursion_depth < 3:
            reflected_dir = reflect_vector(ray_direction, normal)
            reflected_origin = vector_add(intersection_point, vector_multiply(normal, 0.001))
            reflected_color = self.cast_ray(reflected_origin, reflected_dir, recursion_depth + 1)
            
            for i in range(3):
                color[i] = lerp(color[i], reflected_color[i], closest_object.material.reflectivity)
        
        if closest_object.material.transparency > 0.05 and recursion_depth < 3:
            refracted_dir = refract_vector(ray_direction, normal, closest_object.material.refractive_index)
            if refracted_dir:
                refracted_origin = vector_subtract(intersection_point, vector_multiply(normal, 0.001))
                refracted_color = self.cast_ray(refracted_origin, refracted_dir, recursion_depth + 1)
                
                for i in range(3):
                    color[i] = lerp(color[i], refracted_color[i], closest_object.material.transparency)
        
        return color
    
    def calculate_lighting_optimized(self, point, normal, view_direction, material):
        """Cálculo de iluminación"""
        color = [0, 0, 0]
        
        for light in self.lights:
            if light.intensity <= 0:
                continue
                
            light_direction = vector_normalize(vector_subtract(light.position, point))
            distance_to_light = vector_magnitude(vector_subtract(light.position, point))
            
            if distance_to_light > 0.01:
                attenuation = 1.0 / (1.0 + 0.05 * distance_to_light + 0.01 * distance_to_light * distance_to_light)
            else:
                attenuation = 1.0
            
            in_shadow = False
            if distance_to_light < 20:
                in_shadow = self.is_in_shadow_fast(point, light_direction, light.position)
            shadow_factor = 0.3 if in_shadow else 1.0
            
            diffuse_intensity = max(0, dot_product(normal, light_direction))
            
            specular_intensity = 0.0
            if material.shininess > 1:
                half_vector = vector_normalize(vector_add(light_direction, vector_multiply(view_direction, -1)))
                specular_intensity = max(0, dot_product(normal, half_vector))
                specular_intensity = specular_intensity ** (material.shininess / 2)
            
            effective_intensity = light.intensity * attenuation * shadow_factor
            
            for i in range(3):
                diffuse = material.diffuse[i] * light.color[i] * diffuse_intensity * effective_intensity
                specular = material.specular[i] * light.color[i] * specular_intensity * effective_intensity
                color[i] += diffuse + specular
        
        for i in range(3):
            color[i] += material.ambient[i]
            color[i] = clamp(color[i], 0.0, 1.0)
        
        return color
    
    def is_in_shadow_fast(self, point, light_direction, light_position):
        """Detección de sombras"""
        distance_to_light = vector_magnitude(vector_subtract(light_position, point))
        shadow_ray_origin = vector_add(point, vector_multiply(light_direction, 0.001))
        
        for obj in self.objects:
            if not isinstance(obj, Plane):
                t = obj.ray_intersect(shadow_ray_origin, light_direction)
                if t is not None and 0.001 < t < distance_to_light - 0.001:
                    return True
        return False
    
    def get_ray_direction(self, x, y):
        """Calcula la dirección del rayo"""
        px = (2.0 * x / self.render_width) - 1.0
        py = 1.0 - (2.0 * y / self.render_height)
        
        px *= self.aspect_ratio * math.tan(math.radians(self.fov / 2.0))
        py *= math.tan(math.radians(self.fov / 2.0))
        
        direction = vector_normalize([px, py, -1])
        return direction
    
    def glClear(self):
        """Limpia la pantalla"""
        self.screen.fill((18, 18, 22))
    
    def glRender(self):
        """Renderiza la escena"""
        if self.raytracing_completed:
            if self.rendered_surface:
                scaled = pygame.transform.scale(self.rendered_surface, (self.width, self.height))
                self.screen.blit(scaled, (0, 0))
            return
        
        if self.rendered_surface is None:
            self.rendered_surface = pygame.Surface((self.render_width, self.render_height))
        
        lines_per_frame = 10
        
        for line_offset in range(lines_per_frame):
            if self.current_line >= self.render_height:
                self.raytracing_completed = True
                print("\n✨ Renderizado completado!")
                break
            
            y = self.current_line
            
            for x in range(self.render_width):
                ray_direction = self.get_ray_direction(x + 0.5, y + 0.5)
                color = self.cast_ray(self.camera_position, ray_direction)
                
                gamma_corrected = [pow(clamp(color[i], 0.0, 1.0), 1.0/2.2) for i in range(3)]
                pygame_color = [int(gamma_corrected[i] * 255) for i in range(3)]
                
                self.rendered_surface.set_at((x, y), pygame_color)
            
            self.current_line += 1
        
        if self.rendered_surface:
            current_height = min(self.current_line, self.render_height)
            if current_height > 0:
                current_surface = self.rendered_surface.subsurface((0, 0, self.render_width, current_height))
                scaled = pygame.transform.scale(current_surface, (self.width, int(current_height * self.render_scale)))
                self.screen.blit(scaled, (0, 0))
    
    def save_bmp(self, filename):
        """Guarda la imagen"""
        if self.rendered_surface and self.raytracing_completed:
            pygame.image.save(self.rendered_surface, filename)
            print(f"\n✨ Imagen guardada: {filename}")
        else:
            pygame.image.save(self.screen, filename)
            print(f"⚠ Imagen parcial guardada: {filename}")
    
    def reset_render(self):
        """Reinicia el renderizado"""
        self.raytracing_completed = False
        self.rendered_surface = None
        self.current_line = 0
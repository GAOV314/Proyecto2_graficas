"""
Laboratorio #8 - Ray Tracer - Templo Asiático
GAOV314 - 2025-10-15 03:23:19 UTC
"""
import pygame
import os
from gl import *

width = 1280
height = 720

pygame.init()
screen = pygame.display.set_mode((width, height), pygame.SCALED)
clock = pygame.time.Clock()
rend = Renderer(screen)

print("\n" + "="*60)
print("🏯 RAY TRACER - TEMPLO ASIÁTICO")
print(f"   GAOV314 - 2025-10-15 03:23:19 UTC")
print("="*60)

# Crear escena
rend.create_temple_scene()
rend.set_camera((0, 1.0, 6))

# ===== DEBUG Y CARGA DE ENVIRONMENT MAP =====
print("\n🔍 DEBUG: Buscando environment map...")
print(f"📂 Directorio actual: {os.getcwd()}")

# Listar TODOS los archivos de imagen en el directorio
print("\n📸 Archivos de imagen encontrados:")
try:
    all_files = os.listdir('.')
    image_files = [f for f in all_files if os.path.isfile(f) and f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.hdr'))]
    
    if image_files:
        for img_file in sorted(image_files):
            size_mb = os.path.getsize(img_file) / (1024 * 1024)
            print(f"   • {img_file} ({size_mb:.2f} MB)")
    else:
        print("   (Ninguno encontrado)")
except Exception as e:
    print(f"   Error al listar: {e}")

# Lista de nombres a buscar (en orden de prioridad)
print("\n🌄 Intentando cargar environment map:")
env_candidates = [
    'eviroment_map.jpg',
    'environment_map.jpg',
    'eviroment_map.png',
    'environment_map.png',
    'eviroment_map.jpeg',
    'environment_map.jpeg',
    'background.jpg',
    'background.png',
    'sky.jpg',
    'sky.png',
    'envmap.jpg',
    'envmap.png'
]

env_loaded = False
loaded_file = None

for env_file in env_candidates:
    exists = os.path.exists(env_file)
    
    if exists:
        size_mb = os.path.getsize(env_file) / (1024 * 1024)
        print(f"   ✓ Encontrado: {env_file} ({size_mb:.2f} MB)")
        print(f"   → Intentando cargar...")
        
        if rend.load_environment_map(env_file):
            env_loaded = True
            loaded_file = env_file
            print(f"   ✅ Environment map cargado exitosamente!")
            break
        else:
            print(f"   ✗ Falló al cargar (archivo corrupto?)")
    else:
        print(f"   ✗ No encontrado: {env_file}")

if not env_loaded:
    print("\n" + "="*60)
    print("⚠️  ADVERTENCIA: No se cargó environment map")
    print("="*60)
    print("El fondo será un cielo azul por defecto.")
    print("\nPara agregar un environment map:")
    print("  1. Coloca una imagen JPG o PNG en esta carpeta:")
    print(f"     {os.getcwd()}")
    print("  2. Nómbrala: eviroment_map.jpg")
    print("  3. Vuelve a ejecutar el programa")
    print("="*60)
else:
    print("\n" + "="*60)
    print(f"✅ Environment map activo: {loaded_file}")
    print("   Se usará para reflejos y fondo del cielo")
    print("="*60)

print("\n⌨️  Controles:")
print("   ESC     = Salir")
print("   ENTER   = Guardar imagen BMP")
print("   R       = Re-renderizar")
print("\n⏳ Iniciando render...\n")

running = True
start_time = pygame.time.get_ticks()

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                running = False
            elif e.key == pygame.K_RETURN:
                timestamp = pygame.time.get_ticks()
                filename = f"templo_GAOV314_{rend.render_width}x{rend.render_height}_{timestamp}.bmp"
                rend.save_bmp(filename)
            elif e.key == pygame.K_r:
                rend.reset_render()
                start_time = pygame.time.get_ticks()
                print("\n🔄 Re-renderizando...")

    rend.glClear()
    rend.glRender()

    if rend.raytracing_completed:
        elapsed = (pygame.time.get_ticks() - start_time) / 1000.0
        mins = int(elapsed // 60)
        secs = elapsed % 60
        time_str = f"{mins}m {secs:.1f}s" if mins > 0 else f"{secs:.1f}s"
        
        env_status = "✓" if env_loaded else "✗"
        title = f"✓ Completado en {time_str} | ENV:{env_status} | ENTER=Guardar"
    else:
        progress = (rend.current_line / rend.render_height) * 100
        elapsed = (pygame.time.get_ticks() - start_time) / 1000.0
        
        if progress > 3:
            total = (elapsed / progress) * 100
            remaining = max(0, total - elapsed)
            mins = int(remaining // 60)
            secs = int(remaining % 60)
            time_str = f"~{mins}m {secs}s"
        else:
            time_str = "..."
        
        env_status = "✓" if env_loaded else "✗"
        title = f"🏯 {progress:.1f}% | {time_str} | ENV:{env_status}"
    
    pygame.display.set_caption(title)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
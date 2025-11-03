import sys
from pathlib import Path
import numpy as np

# Asegurar que la carpeta raíz del proyecto está en sys.path
BASE_DIR = Path(__file__).resolve().parent
CODE_DIR = BASE_DIR / "code"
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Importar módulos como paquete (requiere code/__init__.py)
from code.MatrizDistancias import calcular_matriz_distancias
from code.AG import algoritmo_chu_beasley, crear_poblacion, distancia_total
from code.MapaRuta import generar_mapa

# =====================================================
# CONFIGURACIÓN DEL ALGORITMO
# =====================================================
CONFIG = {
    'poblacion': 100,          # Tamaño población (50-150 recomendado)
    'generaciones': 500,       # Número de generaciones (300-1000)
    'tasa_cruce': 0.85,        # Probabilidad de cruce (0.7-0.9)
    'tasa_mutacion': 0.15,     # Probabilidad de mutación (0.1-0.3)
    'elitismo': 3,             # Número de mejores a preservar
    'verbose': True            # Mostrar progreso
}

# ---- Configuración de rutas ----
data_path = BASE_DIR / "data" / "tiendas_ara.csv"
view_path = BASE_DIR / "View" / "ruta_optima.html"

print("="*70)
print(" OPTIMIZACIÓN DE RUTAS CON ALGORITMO CHU-BEASLEY")
print("="*70)

# ---- Paso 1: Calcular matriz de distancias ----
print("\n-Calculando matriz de distancias...")
data, distancias = calcular_matriz_distancias(str(data_path))
print(f"✔ {len(data)} tiendas cargadas correctamente.")
print(f"✔ Bodega principal: {data.nombre.iloc[0]}")

# Estadísticas de distancias
print("\n-Estadísticas de la matriz (km):")
distancias_flat = distancias[np.triu_indices_from(distancias, k=1)]
print(f"  • Distancia mínima:  {distancias_flat.min():.2f} km")
print(f"  • Distancia media:   {distancias_flat.mean():.2f} km")
print(f"  • Distancia máxima:  {distancias_flat.max():.2f} km")

# ---- Paso 2: Ejecutar algoritmo genético ----
print(f"\n-Ejecutando Chu-Beasley con configuración:")
print(f"  • Población:    {CONFIG['poblacion']} individuos")
print(f"  • Generaciones: {CONFIG['generaciones']}")
print(f"  • Tasa cruce:   {CONFIG['tasa_cruce']:.0%}")
print(f"  • Tasa mutación:{CONFIG['tasa_mutacion']:.0%}")
print(f"  • Elitismo:     {CONFIG['elitismo']} mejores\n")

print("-"*70)
poblacion = crear_poblacion(CONFIG['poblacion'], len(data))
mejor_ruta, historial = algoritmo_chu_beasley(
    poblacion=poblacion,
    distancias=distancias,
    generaciones=CONFIG['generaciones'],
    tasa_cruce=CONFIG['tasa_cruce'],
    tasa_mutacion=CONFIG['tasa_mutacion'],
    elitismo=CONFIG['elitismo'],
    verbose=CONFIG['verbose']
)
print("-"*70)

# ---- Paso 3: Mostrar resultados ----
distancia_final = distancia_total(mejor_ruta, distancias)

print("\n -Mejor ruta encontrada:")
print(f"  Distancia total: {distancia_final:.2f} km\n")
print("  Secuencia de visita:")

ruta_nombres = [data.nombre.iloc[i] for i in mejor_ruta]
for i, (idx, nombre) in enumerate(zip(mejor_ruta, ruta_nombres), 1):
    if i == 1:
        print(f"  {i:2d}. 🏭 {nombre} (BODEGA)")
    else:
        print(f"  {i:2d}. 🏪 {nombre}")

print(f"  {len(ruta_nombres)+1:2d}. 🏭 {ruta_nombres[0]} (RETORNO)\n")

# Análisis de mejora
print("-Análisis de optimización:")
muestras_aleatorias = []
for _ in range(50):
    ruta_aleatoria = list(range(len(data)))
    np.random.shuffle(ruta_aleatoria[1:])
    muestras_aleatorias.append(distancia_total(ruta_aleatoria, distancias))

promedio_aleatorio = np.mean(muestras_aleatorias)
mejora = ((promedio_aleatorio - distancia_final) / promedio_aleatorio) * 100
mejora_interna = ((historial[0] - historial[-1]) / historial[0]) * 100

print(f"  • Ruta aleatoria promedio: {promedio_aleatorio:.2f} km")
print(f"  • Mejora vs aleatorio:     {mejora:.1f}%")
print(f"  • Mejora durante ejecución:{mejora_interna:.1f}%")

# ---- Paso 4: Generar mapa ----
print(f"\n-Generando mapa interactivo...")
generar_mapa(data, mejor_ruta, str(view_path))
print(f"✔ Mapa guardado en: {view_path}")
print("✔ Abre el archivo HTML en tu navegador para ver la ruta.\n")

# ---- Paso 5: Guardar resultados ----
resultados_path = BASE_DIR / "View" / "resultados.txt"
with open(resultados_path, 'w', encoding='utf-8') as f:
    f.write("RESULTADOS OPTIMIZACIÓN - ALGORITMO CHU-BEASLEY\n")
    f.write("="*60 + "\n\n")
    f.write(f"Distancia total: {distancia_final:.2f} km\n")
    f.write(f"Mejora vs ruta aleatoria: {mejora:.1f}%\n")
    f.write(f"Mejora durante optimización: {mejora_interna:.1f}%\n\n")
    f.write("CONFIGURACIÓN UTILIZADA:\n")
    f.write(f"  • Población: {CONFIG['poblacion']}\n")
    f.write(f"  • Generaciones: {CONFIG['generaciones']}\n")
    f.write(f"  • Tasa cruce: {CONFIG['tasa_cruce']}\n")
    f.write(f"  • Tasa mutación: {CONFIG['tasa_mutacion']}\n")
    f.write(f"  • Elitismo: {CONFIG['elitismo']}\n\n")
    f.write("RUTA ÓPTIMA:\n")
    for i, nombre in enumerate(ruta_nombres, 1):
        f.write(f"{i:2d}. {nombre}\n")
    f.write(f"{len(ruta_nombres)+1:2d}. {ruta_nombres[0]} (RETORNO)\n\n")
    f.write(f"Índices de ruta: {mejor_ruta}\n")

print(f"✔ Resultados guardados en: {resultados_path}")
print("\n" + "="*70)
print(" ✅ PROCESO COMPLETADO EXITOSAMENTE")
print("="*70 + "\n")
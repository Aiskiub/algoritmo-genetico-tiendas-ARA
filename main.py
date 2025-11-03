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
from code.AG import algoritmo_genetico, crear_poblacion, distancia_total
from code.MapaRuta import generar_mapa

# ---- Configuración de rutas ----
data_path = BASE_DIR / "data" / "tiendas_ara.csv"
view_path = BASE_DIR / "View" / "ruta_optima.html"

# ---- Paso 1: Calcular matriz de distancias ----
print("-Calculando matriz de distancias...")
data, distancias = calcular_matriz_distancias(str(data_path))
print(f"✔ {len(data)} tiendas cargadas correctamente.\n")
print("-Matriz de distancias (km):")
print(np.round(distancias, 2))
print("\n")

# ---- Paso 2: Ejecutar algoritmo genético ----
print("-Ejecutando AG (optimizando rutas)...")
poblacion = crear_poblacion(80, len(data))
mejor = algoritmo_genetico(poblacion, distancias)
print("\n -Mejor ruta encontrada:")
print(" → ".join(data.nombre[i] for i in mejor))
print(f"Distancia total: {distancia_total(mejor, distancias):.2f} km\n")

# ---- Paso 3: Generar mapa ----
print("-Generando mapa interactivo...")
generar_mapa(data, mejor, str(view_path))
print(f"-Mapa guardado en: {view_path}")
print("Abre el archivo HTML en tu navegador para ver la ruta.")

import random
from typing import List
import matplotlib.pyplot as plt


def distancia_total(ruta: List[int], distancias) -> float:
    """Calcula la distancia total de una ruta usando la matriz de distancias."""
    total = 0
    for i in range(len(ruta) - 1):
        total += distancias[ruta[i], ruta[i + 1]]
    total += distancias[ruta[-1], ruta[0]]
    return total


def crear_poblacion(n_individuos: int = 50, n_tiendas: int = None):
    poblacion = []
    for _ in range(n_individuos):
      puntos = list(range(1, n_tiendas))  # todas las tiendas excepto la bodega
      random.shuffle(puntos)
      individuo = [0] + puntos  # iniciar en la bodega
      poblacion.append(individuo)  # <-- AQUÍ estaba el error
    return poblacion


def cruzar(p1, p2):
    punto = random.randint(2, len(p1) - 2)  # evita cortar en 0 o 1
    hijo = [0] + p1[1:punto] + [x for x in p2 if x not in p1[:punto]]
    return hijo


def mutar(ruta):
    i, j = random.sample(range(1, len(ruta)), 2)
    ruta[i], ruta[j] = ruta[j], ruta[i]
    return ruta


def algoritmo_genetico(poblacion, distancias, generaciones: int = 300, verbose=True):
    """Ejecuta el algoritmo genético y devuelve la mejor ruta encontrada."""
    historial = []  # para guardar la mejor distancia de cada generación

    for gen in range(generaciones):
        # Evaluar y ordenar población
        poblacion.sort(key=lambda r: distancia_total(r, distancias))
        mejor_actual = distancia_total(poblacion[0], distancias)
        historial.append(mejor_actual)

        # Mostrar progreso
        if verbose and gen % 20 == 0:
            print(f"Generación {gen:3d} → Mejor distancia: {mejor_actual:.2f} km")

        # Reproducción
        nueva = poblacion[:10]  # elitismo: mantener los mejores
        while len(nueva) < len(poblacion):
            padres = random.sample(poblacion[:20], 2)
            hijo = cruzar(padres[0], padres[1])
            if random.random() < 0.2:
                hijo = mutar(hijo)
            nueva.append(hijo)
        poblacion = nueva

    # Mostrar resumen final
    mejor_ruta = min(poblacion, key=lambda r: distancia_total(r, distancias))
    mejor_distancia = distancia_total(mejor_ruta, distancias)
    print(f"\n🏁 Ruta final más corta: {mejor_distancia:.2f} km")

    # === Graficar convergencia ===
    plt.figure(figsize=(8, 4))
    plt.plot(historial, '-b', linewidth=2)
    plt.title("Convergencia del Algoritmo Genético")
    plt.xlabel("Generaciones")
    plt.ylabel("Distancia (km)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    return mejor_ruta


__all__ = [
    "distancia_total",
    "crear_poblacion",
    "algoritmo_genetico",
]

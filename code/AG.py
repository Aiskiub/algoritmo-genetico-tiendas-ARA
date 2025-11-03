import random
from typing import List, Tuple
import matplotlib.pyplot as plt


def distancia_total(ruta: List[int], distancias) -> float:
    """Calcula la distancia total de una ruta usando la matriz de distancias."""
    total = 0
    for i in range(len(ruta) - 1):
        total += distancias[ruta[i], ruta[i + 1]]
    total += distancias[ruta[-1], ruta[0]]
    return total


def crear_poblacion(n_individuos: int, n_tiendas: int) -> List[List[int]]:
    """Crea población inicial con rutas aleatorias válidas."""
    poblacion = []
    for _ in range(n_individuos):
        puntos = list(range(1, n_tiendas))
        random.shuffle(puntos)
        individuo = [0] + puntos
        poblacion.append(individuo)
    return poblacion


def seleccion_torneo(poblacion: List[List[int]], distancias, k: int = 3) -> List[int]:
    """
    Selección por torneo - clave en Chu-Beasley.
    Selecciona k individuos al azar y devuelve el mejor.
    """
    competidores = random.sample(poblacion, k)
    ganador = min(competidores, key=lambda r: distancia_total(r, distancias))
    return ganador.copy()


def cruce_ox(p1: List[int], p2: List[int]) -> List[int]:
    """
    Cruce OX (Order Crossover) - muy efectivo y robusto para TSP.
    Preserva el orden relativo de las ciudades.
    """
    size = len(p1)
    
    # Seleccionar dos puntos de corte (excluyendo posición 0 = bodega)
    punto1, punto2 = sorted(random.sample(range(1, size), 2))
    
    # Crear hijo con None
    hijo = [None] * size
    hijo[0] = 0  # bodega siempre en posición 0
    
    # Copiar segmento del padre 1
    hijo[punto1:punto2] = p1[punto1:punto2]
    
    # Llenar el resto con elementos de p2 en orden
    elementos_usados = set(hijo[punto1:punto2])
    elementos_p2 = [x for x in p2[1:] if x not in elementos_usados]
    
    # Llenar posiciones vacías
    idx_p2 = 0
    for i in range(1, size):
        if hijo[i] is None:
            hijo[i] = elementos_p2[idx_p2]
            idx_p2 += 1
    
    return hijo


def mutacion_inversion(ruta: List[int], tasa: float = 0.2) -> List[int]:
    """
    Mutación por inversión de segmento - más efectiva que swap.
    Invierte un subsegmento de la ruta.
    """
    if random.random() > tasa:
        return ruta
    
    ruta = ruta.copy()
    i, j = sorted(random.sample(range(1, len(ruta)), 2))
    ruta[i:j+1] = reversed(ruta[i:j+1])
    return ruta


def mutacion_swap(ruta: List[int], tasa: float = 0.1) -> List[int]:
    """Mutación por intercambio simple."""
    if random.random() > tasa:
        return ruta
    
    ruta = ruta.copy()
    i, j = random.sample(range(1, len(ruta)), 2)
    ruta[i], ruta[j] = ruta[j], ruta[i]
    return ruta


def calcular_diversidad(poblacion: List[List[int]]) -> float:
    """Calcula diversidad como % de individuos únicos."""
    unique = len({tuple(ind) for ind in poblacion})
    return unique / len(poblacion)


def algoritmo_chu_beasley(
    poblacion: List[List[int]], 
    distancias, 
    generaciones: int = 500,
    tasa_cruce: float = 0.85,
    tasa_mutacion: float = 0.15,
    elitismo: int = 2,
    verbose: bool = True
) -> Tuple[List[int], List[float]]:
    """
    Implementación CORRECTA del algoritmo Chu-Beasley para TSP.
    
    Características clave:
    - Selección por torneo
    - Cruce OX (Order Crossover) - robusto para TSP
    - Mutación por inversión y swap
    - Elitismo
    - Reemplazo generacional
    - Mutación adaptativa según diversidad
    
    Parámetros:
        poblacion: Lista de rutas (cada ruta es una lista de índices)
        distancias: Matriz de distancias numpy
        generaciones: Número de iteraciones
        tasa_cruce: Probabilidad de cruce (0.7-0.9 recomendado)
        tasa_mutacion: Probabilidad de mutación (0.1-0.3 recomendado)
        elitismo: Número de mejores individuos a preservar
        verbose: Mostrar progreso cada 50 generaciones
        
    Retorna:
        mejor_ruta: Lista con los índices de la mejor ruta encontrada
        historial: Lista con la mejor distancia en cada generación
    """
    
    n_poblacion = len(poblacion)
    historial = []
    historial_diversidad = []
    
    for gen in range(generaciones):
        # Evaluar fitness
        fitness = [(ind, distancia_total(ind, distancias)) for ind in poblacion]
        fitness.sort(key=lambda x: x[1])
        
        mejor_actual = fitness[0][1]
        historial.append(mejor_actual)
        
        diversidad = calcular_diversidad(poblacion)
        historial_diversidad.append(diversidad)
        
        # ELITISMO: preservar los mejores
        nueva_poblacion = [ind for ind, _ in fitness[:elitismo]]
        
        # GENERACIÓN DE DESCENDENCIA
        while len(nueva_poblacion) < n_poblacion:
            # Selección por torneo
            p1 = seleccion_torneo(poblacion, distancias, k=3)
            p2 = seleccion_torneo(poblacion, distancias, k=3)
            
            # Cruce OX (más robusto que PMX)
            if random.random() < tasa_cruce:
                hijo = cruce_ox(p1, p2)
            else:
                hijo = p1.copy()
            
            # Mutación adaptativa (más mutación si hay poca diversidad)
            tasa_mutacion_adaptativa = tasa_mutacion * (1.5 if diversidad < 0.5 else 1.0)
            hijo = mutacion_inversion(hijo, tasa_mutacion_adaptativa)
            hijo = mutacion_swap(hijo, tasa_mutacion_adaptativa * 0.5)
            
            nueva_poblacion.append(hijo)
        
        poblacion = nueva_poblacion[:n_poblacion]
        
        # Verbose
        if verbose and gen % 50 == 0:
            print(f"Gen {gen:3d} → Mejor: {mejor_actual:.2f} km | Diversidad: {diversidad:.2%}")
    
    # Resultado final
    mejor_ruta = min(poblacion, key=lambda r: distancia_total(r, distancias))
    mejor_distancia = distancia_total(mejor_ruta, distancias)
    
    if verbose:
        print(f"\n🏁 RESULTADO FINAL")
        print(f"   Mejor distancia: {mejor_distancia:.2f} km")
    
    # Gráficas de convergencia
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 4))
    
    ax1.plot(historial, '-b', linewidth=2, label='Mejor distancia')
    ax1.set_title("Convergencia Chu-Beasley")
    ax1.set_xlabel("Generaciones")
    ax1.set_ylabel("Distancia (km)")
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    ax2.plot(historial_diversidad, '-r', linewidth=2, label='Diversidad')
    ax2.set_title("Diversidad poblacional")
    ax2.set_xlabel("Generaciones")
    ax2.set_ylabel("% individuos únicos")
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    plt.tight_layout()
    plt.show()
    
    return mejor_ruta, historial


# Mantener compatibilidad con versión anterior (sin historial)
def algoritmo_chu_beasley_legacy(poblacion, distancias, generaciones=500, verbose=True):
    """
    Versión legacy que solo retorna la mejor ruta (sin historial).
    Para mantener compatibilidad con código existente.
    """
    mejor_ruta, _ = algoritmo_chu_beasley(
        poblacion=poblacion,
        distancias=distancias,
        generaciones=generaciones,
        verbose=verbose
    )
    return mejor_ruta


__all__ = [
    "distancia_total",
    "crear_poblacion",
    "algoritmo_chu_beasley",
    "seleccion_torneo",
    "cruce_ox",
    "mutacion_inversion",
    "mutacion_swap",
]
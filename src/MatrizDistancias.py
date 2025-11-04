import pandas as pd
import numpy as np
from math import radians, sin, cos, sqrt, atan2

def calcular_matriz_distancias(csv_path):
    data = pd.read_csv(csv_path)
    n = len(data)
    R = 6371  # Radio de la Tierra en km

    def distancia(lat1, lon1, lat2, lon2):
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
        return 2 * R * atan2(sqrt(a), sqrt(1 - a))

    distancias = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            distancias[i][j] = distancia(
                data.latitud[i], data.longitud[i],
                data.latitud[j], data.longitud[j]
            )

    return data, distancias

if __name__ == "__main__":
    # Ejecución directa de prueba (requiere pasar la ruta del CSV)
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", help="ruta al csv de tiendas")
    args = parser.parse_args()
    data, dist = calcular_matriz_distancias(args.csv)
    print("Matriz de distancias (km):")
    print(np.round(dist, 2))

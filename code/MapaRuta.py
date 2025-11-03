# code/MapaRuta.py
import folium
from folium.plugins import AntPath
import openrouteservice
from openrouteservice import convert

def generar_mapa(data, mejor, save_path):
    """
    Genera un mapa interactivo con la ruta óptima calculada por el algoritmo genético.

    Parámetros:
        data (DataFrame): contiene las columnas nombre, latitud, longitud
        mejor (list): lista con los índices del recorrido óptimo
        save_path (str): ruta donde se guardará el archivo HTML del mapa
    """
    #Configurición
    API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6ImQ3MmM3NGU3ZjVkYzQyZWY5NzEyMDE5YTAxMzdkN2U1IiwiaCI6Im11cm11cjY0In0="
    client = openrouteservice.Client(key=API_KEY)
    
    mapa = folium.Map(location=[4.813, -75.698], zoom_start=12, tiles="OpenStreetMap")

    # === Marcadores ===
    for i, idx in enumerate(mejor):
        fila = data.iloc[idx]
        color = "green" if i == 0 else "red"
        icon = "home" if i == 0 else "shopping-cart"
        folium.Marker(
            location=[fila.latitud, fila.longitud],
            popup=f"{i+1}. {fila.nombre}",
            icon=folium.Icon(color=color, icon=icon)
        ).add_to(mapa)

    print("📍 Solicitando rutas reales a OpenRouteService...")

    # === Rutas de ida (azul) ===
    all_coords = []  # para la animación con AntPath
    for i in range(len(mejor) - 1):
        start = (data.longitud[mejor[i]], data.latitud[mejor[i]])
        end = (data.longitud[mejor[i + 1]], data.latitud[mejor[i + 1]])

        try:
            route = client.directions(
                coordinates=[start, end],
                profile='driving-car',
                format='geojson'
            )
            # Dibujar la ruta real
            folium.GeoJson(
                route,
                name=f"Tramo {i+1}",
                style_function=lambda x: {'color': 'blue', 'weight': 4, 'opacity': 0.8}
            ).add_to(mapa)

            # Extraer coordenadas de la ruta
            coords = route['features'][0]['geometry']['coordinates']
            all_coords += [(lat, lon) for lon, lat in coords]  # convertir a (lat, lon)
        except Exception as e:
            print(f"⚠️ Error tramo {i+1}: {e}")

    # === Vuelta a la bodega (rojo) ===
    start = (data.longitud[mejor[-1]], data.latitud[mejor[-1]])
    end = (data.longitud[mejor[0]], data.latitud[mejor[0]])
    try:
        vuelta = client.directions(
            coordinates=[start, end],
            profile='driving-car',
            format='geojson'
        )
        folium.GeoJson(
            vuelta,
            name="Vuelta",
            style_function=lambda x: {'color': 'red', 'weight': 3, 'opacity': 0.8}
        ).add_to(mapa)
        coords_vuelta = vuelta['features'][0]['geometry']['coordinates']
        all_coords += [(lat, lon) for lon, lat in coords_vuelta]
    except Exception as e:
        print(f"⚠️ Error en vuelta: {e}")

    # === Animación (AntPath) sobre toda la ruta ===
    if all_coords:
        AntPath(
            locations=all_coords,
            color='yellow',
            pulse_color='orange',
            weight=5,
            delay=1000
        ).add_to(mapa)

    # === Guardar mapa ===
    mapa.save(save_path)
    print(f"✅ Mapa generado con rutas reales y animación: {save_path}")
# Proyecto 4: Rutas más cortas con SQLite y Streamlit

**Autor:** Elias Israel Sierra Rangel

**Materia:** Programación III

## Descripción del sistema

Esta aplicación web presenta de forma interactiva el funcionamiento del algoritmo de Dijkstra,
uno de los tantos algoritmos de búsqueda del camino más corto desde un nodo de origen
hacia todos los demás nodos de un grafo con pesos positivos.

El sistema simula una aplicación de navegación, como Google Maps o Waze, en la que el usuario
elige un punto de inicio y uno de destino, y el algoritmo se encarga de calcular el camino
más "barato". La diferencia con una aplicación convencional de mapas digitales es que no calcula
sobre un "mapa abierto", sino que el sistema guarda una red de lugares conectados entre sí, con
un "peso" en cada tramo. Esta es una condición del algoritmo, si los puntos (nodos) agregados no
están conectados a la red (grafo), no es posible calcular una "ruta".

Al abrir la aplicación, el usuario se ubica en la pestaña "Ruta más corta". Lo primero que ve es
la "red por defecto", un grafo preestablecido que exhibe la persistencia del proyecto, los datos
viven en una base de datos SQLite (`nodos.db`), por lo que siguen ahí aunque se cierre la
aplicación. A la izquierda encuentra un formulario para agregar un tramo nuevo, conformado por
dos puntos y su costo. En el panel principal elige el punto de partida y el de llegada en listas
desplegables. Al pulsar "Calcular ruta" se presenta el camino, el costo total, las indicaciones
paso a paso y un mapa donde la ruta se resalta, con dos vistas: "Mapa" y "Satélite". Una segunda
pestaña, "Red actual", muestra una tabla con todas las conexiones guardadas.

Cada tramo nuevo se guarda en la base de datos, que rechaza costos menores o iguales a cero,
nombres vacíos y conexiones de un punto consigo mismo. Si algo falla, como un dato inválido o
una base de datos que no se puede abrir, la aplicación muestra un aviso comprensible y sigue
funcionando.

## Herramientas utilizadas

- **Python 3.13**
- **Streamlit 1.67.0:** la interfaz web.
- **SQLite** (módulo `sqlite3` de Python): la base de datos `nodos.db`.
- **pandas 2.2.3:** para leer las conexiones de la base como tabla.
- **flake8 7.5.0:** revisión del estilo del código (PEP 8).
- **DBeaver 26.2.5:** para revisar las tablas, las llaves foráneas y los
  registros guardados en `nodos.db`.
- **Git y GitHub:** control de versiones.

## Cómo ejecutarlo

Desde la carpeta `proyecto_4_sqlite`:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Estructura del proyecto

```
proyecto_4_sqlite/
├── app.py            # Interfaz en Streamlit (sin SQL ni pandas)
├── db_handler.py     # Todo el acceso a SQLite y pandas
├── grafos.py         # Clases Nodo y Grafo, y el algoritmo de Dijkstra
├── mapa.py           # Dibujo esquemático de la red en SVG
├── nodos.db          # Base de datos SQLite con registros de prueba
├── requirements.txt  # Librerías con su versión exacta
├── README.md
└── .streamlit/
    └── config.toml   # Tema de color de la interfaz
```

## Base de datos

La base `nodos.db` está normalizada en dos tablas relacionadas:

- **`nodos`:** cada ubicación aparece una sola vez (`id_nodo`, `nombre`).
- **`conexiones`:** cada tramo guarda `id_origen` e `id_destino`, que son
  llaves foráneas hacia `nodos`, y su `peso`.

Las reglas de integridad las hace cumplir la propia base: `PRIMARY KEY`,
`FOREIGN KEY`, `NOT NULL`, `UNIQUE` y `CHECK(peso > 0)`. Las consultas usan
`JOIN` para obtener los nombres en lugar de los ids, y marcadores `?` para
pasar los valores.

## Migración inicial desde el CSV

Los datos de prueba se pasaron del `nodos.csv` del proyecto anterior a la
base con un script de una sola vez, que leía cada fila del CSV y la guardaba
con `guarda_conexion`. El script ya no forma parte del proyecto, pero esta
fue su lógica:

```python
import csv

from db_handler import guarda_conexion, inicializa_bd

inicializa_bd()
with open("nodos.csv", newline="", encoding="utf-8") as archivo:
    for fila in csv.DictReader(archivo):
        guarda_conexion(fila["Origen"], fila["Destino"], float(fila["Peso"]))
```

El resultado fue una base con 5 nodos y 6 conexiones.

## Conclusión del curso

Este curso me sirvió para reforzar conceptos básicos que, lamentablemente, en niveles
anteriores no quedaron claros. El mayor aprendizaje fue entender la lógica y las ventajas
de la programación modular, el enfoque que se aplicó a lo largo de todo el curso. Además,
la aplicación de buenas prácticas, el manejo de excepciones, la integración de bases de
datos en el entorno de Python, el diseño de funciones y el uso práctico de conceptos
básicos (listas, diccionarios, ciclos, etc.) hicieron de este un curso muy completo de
programación. Por último, el uso de Git para el control de versiones no solo me permitió
practicar, sino que reforzó una habilidad de gran importancia en el ámbito profesional.

Me gustó el enfoque práctico, el repaso que tuvimos de lo "básico" y la apertura del profesor
para detenerse a explicar cualquier duda. Lo único que agregaría serían ejercicios de lógica y
algoritmia. En todos los niveles nos han tratado de enseñar a escribir código, cuando, desde mi
perspectiva, lo que realmente nos limita es no tener la capacidad de pensar soluciones antes de
llevarlas al código. Hoy sé la sintaxis, las buenas prácticas y los elementos que componen una
función, pero si me ponen un problema específico, no sabría formular una buena función para
resolverlo.
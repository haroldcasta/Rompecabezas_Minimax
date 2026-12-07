
# importar libreria gráfica
import tkinter as tk
# importar para trabajar imagenes como el logo
from PIL import Image, ImageTk
from pathlib import Path
import random
import heapq
# Crear la ventana principal
ventana = tk.Tk()

# Configurar la ventana
ventana.title("Rompecabezas - Minimax")
ventana.geometry("750x850")
ventana.configure(bg="#ffffff")
ventana.resizable(True, True)

# Cargar el logo de la universidad
ruta = Path(__file__).resolve().parent
ruta_logo = ruta / "img" / "Logo-Universidad-Manuela-Beltran.webp"

imagen = Image.open(ruta_logo)

# Ajustar el tamaño conservando las proporciones
imagen.thumbnail((180, 120))

logo = ImageTk.PhotoImage(imagen)

# Mostrar el logo
etiqueta_logo = tk.Label(
    ventana,
    image=logo,
    bg="#ffffff"
)
etiqueta_logo.pack(pady=8)

# Crear el título
titulo = tk.Label(
    ventana,
    text="ROMPECABEZAS MINIMAX",
    font=("Arial", 24, "bold"),
    bg="#ffffff",
    fg="black"
)
titulo.pack(pady=10)

# Crear el subtítulo
subtitulo = tk.Label(
    ventana,
    text="Proyecto de Inteligencia Artificial By Harold Castañeda",
    font=("Arial", 14),
    bg="#ffffff",
    fg="#080808"
)
subtitulo.pack(pady=5)


# Estado inicial del rompecabezas
tablero = [
    [1, 2, 3],
    [4, 0, 6],
    [7, 5, 8]
]

# Estado objetivo
objetivo = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 0]
]
estado_inicial = [fila.copy() for fila in tablero]
# Contador de movimientos
movimientos = 0
# Variables del modo competitivo
modo_competitivo = False
turno_actual = "MAX"
limite_movimientos = 30
posicion_anterior = None
partida_terminada = False
ultimo_valor_minimax = None
animando = False

# Matriz para almacenar los botones
botones = []
# Convertir una matriz en un estado identificable
def convertir_estado(estado):

    return tuple(
        tuple(fila) for fila in estado
    )
# Funcion heuristica: distancia Manhattan
def distancia_manhattan(estado):

    distancia = 0

    for fila in range(3):

        for columna in range(3):

            numero = estado[fila][columna]

            # No contar el espacio vacio
            if numero != 0:

                fila_objetivo = (numero - 1) // 3
                columna_objetivo = (numero - 1) % 3

                distancia += (
                    abs(fila - fila_objetivo) +
                    abs(columna - columna_objetivo)
                )

    return distancia


# Funcion para encontrar el espacio vacio
def encontrar_vacio():
    for fila in range(3):
        for columna in range(3):
            if tablero[fila][columna] == 0:
                return fila, columna


# Funcion para mover una ficha
def mover_ficha(fila, columna, agente="MIN"):
    global movimientos, turno_actual, posicion_anterior, partida_terminada

    if tablero == objetivo or partida_terminada:
        return

    if modo_competitivo and agente != turno_actual:
        return

    fila_vacia, columna_vacia = encontrar_vacio()
    anterior = posicion_anterior if modo_competitivo else None
    if (fila, columna) not in obtener_movimientos(tablero, anterior):
        return

    tablero[fila_vacia][columna_vacia] = tablero[fila][columna]
    tablero[fila][columna] = 0
    movimientos += 1

    if modo_competitivo:
        posicion_anterior = (fila_vacia, columna_vacia)
        partida_terminada = tablero == objetivo or movimientos >= limite_movimientos
        turno_actual = "MIN" if turno_actual == "MAX" else "MAX"

    actualizar_tablero()


# Funcion para actualizar la interfaz
def actualizar_tablero():

    for fila in range(3):
        for columna in range(3):

            numero = tablero[fila][columna]

            botones[fila][columna].config(
                text=str(numero) if numero != 0 else "",
                bg="#FFFFFF" if numero != 0 else "#79020C"
            )
    contador.config(
    text=f"Movimientos: {movimientos}",
    fg="#a60311"
    )
    # Actualizar la distancia Manhattan
    distancia = distancia_manhattan(tablero)

    indicador_manhattan.config(
        text=f"Distancia Manhattan: {distancia}",
        fg="#198754" if distancia == 0 else "#a60311"
    )

    # Verificar si el rompecabezas fue resuelto
    if tablero == objetivo:
        contador.config(
            text=f"¡Rompecabezas resuelto en {movimientos} movimientos!",
            fg="#198754"
        )

    if animando:
        return

    # Mostrar turnos y bloquear acciones incompatibles con la partida.
    if modo_competitivo:
        contador.config(text=f"Movimientos: {movimientos}/{limite_movimientos}")
        if tablero == objetivo:
            mensaje = "Gana MAX: rompecabezas resuelto"
        elif partida_terminada:
            mensaje = "Gana MIN: limite de movimientos alcanzado"
        else:
            mensaje = "Turno MAX: pulsa Jugada IA" if turno_actual == "MAX" else "Turno MIN: mueve una ficha"
        indicador_turno.config(text=mensaje)
        boton_ia.config(state="normal" if turno_actual == "MAX" and not partida_terminada else "disabled")
        boton_resolver.config(state="disabled")
    else:
        indicador_turno.config(text="Modo libre: resolucion manual o A*")
        boton_ia.config(state="disabled")
        boton_resolver.config(state="normal")
    for f in range(3):
        for c in range(3):
            permitido = not modo_competitivo or (turno_actual == "MIN" and not partida_terminada and (f,c) in obtener_movimientos(tablero, posicion_anterior))
            botones[f][c].config(state="normal" if permitido else "disabled", disabledforeground="#a60311")


# Funcion para mezclar el rompecabezas
def mezclar_tablero():

    global tablero, movimientos, estado_inicial

    # Partir del estado objetivo
    tablero = [fila.copy() for fila in objetivo]

    posicion_anterior = None

    # Realizar 15 movimientos legales aleatorios
    for _ in range(15):

        fila, columna = encontrar_vacio()

        opciones = []

        direcciones = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1)
        ]

        for df, dc in direcciones:

            nueva_fila = fila + df
            nueva_columna = columna + dc

            if 0 <= nueva_fila < 3 and 0 <= nueva_columna < 3:

                posicion = (nueva_fila, nueva_columna)

                if posicion != posicion_anterior:
                    opciones.append(posicion)

        # Seleccionar un movimiento aleatorio
        nf, nc = random.choice(opciones)

        # Intercambiar la ficha con el espacio vacio
        tablero[fila][columna] = tablero[nf][nc]
        tablero[nf][nc] = 0

        posicion_anterior = (fila, columna)

    # Guardar la nueva configuracion inicial
    estado_inicial = [fila.copy() for fila in tablero]

    movimientos = 0
    reiniciar_control()

    actualizar_tablero()


# Funcion para reiniciar la partida
def reiniciar_partida():

    global tablero, movimientos


    tablero = [fila.copy() for fila in estado_inicial]

    movimientos = 0
    reiniciar_control()

    actualizar_tablero()


# Obtener todos los movimientos legales de un estado
def obtener_movimientos(estado, anterior=None):

    opciones = []

    # Encontrar el espacio vacio
    for fila in range(3):
        for columna in range(3):
            if estado[fila][columna] == 0:
                fv = fila
                cv = columna

    direcciones = [
        (-1, 0), #arriba
        (1, 0), #abajo
        (0, -1), #derecha
        (0, 1) #izquierda
    ]

    # Verificar los movimientos disponibles
    for df, dc in direcciones:

        nf = fv + df
        nc = cv + dc

        if 0 <= nf < 3 and 0 <= nc < 3:
            if (nf, nc) != anterior:
                opciones.append((nf, nc))

    return opciones


# Simular un movimiento sin modificar el tablero real
def simular_movimiento(estado, fila, columna):

    nuevo_estado = [f.copy() for f in estado]

    # Encontrar el espacio vacio
    for i in range(3):
        for j in range(3):
            if nuevo_estado[i][j] == 0:
                fv = i
                cv = j

    # Realizar el intercambio
    nuevo_estado[fv][cv] = nuevo_estado[fila][columna]
    nuevo_estado[fila][columna] = 0

    return nuevo_estado

# Algoritmo Minimax
def minimax(estado, profundidad, maximizando, anterior=None, restantes=30):
    # La victoria tiene prioridad, incluso en el ultimo movimiento.
    if estado == objetivo:
        return 1000 + profundidad
    if restantes == 0:
        return -1000
    if profundidad == 0:
        return -distancia_manhattan(estado)

    opciones = obtener_movimientos(estado, anterior)
    vacio = next((f,c) for f in range(3) for c in range(3) if estado[f][c] == 0)

    if maximizando:
        mejor_valor = float("-inf")
        for fila, columna in opciones:
            nuevo_estado = simular_movimiento(estado, fila, columna)
            valor = minimax(nuevo_estado, profundidad - 1, False, vacio, restantes - 1)
            mejor_valor = max(mejor_valor, valor)
        return mejor_valor
    else:
        peor_valor = float("inf")
        for fila, columna in opciones:
            nuevo_estado = simular_movimiento(estado, fila, columna)
            valor = minimax(nuevo_estado, profundidad - 1, True, vacio, restantes - 1)
            peor_valor = min(peor_valor, valor)
        return peor_valor

# Seleccionar la mejor jugada mediante Minimax
def mejor_movimiento_ia():
    global ultimo_valor_minimax
    if not modo_competitivo or turno_actual != "MAX" or partida_terminada or tablero == objetivo:
        return

    mejor_valor = float("-inf")
    mejor_jugada = None
    opciones = obtener_movimientos(tablero, posicion_anterior)
    vacio = encontrar_vacio()
    restantes = limite_movimientos - movimientos - 1

    for fila, columna in opciones:
        nuevo_estado = simular_movimiento(tablero, fila, columna)
        valor = minimax(nuevo_estado, min(5, restantes), False, vacio, restantes)
        if valor > mejor_valor:
            mejor_valor = valor
            mejor_jugada = (fila, columna)

    if mejor_jugada is not None:
        fila, columna = mejor_jugada
        ultimo_valor_minimax = mejor_valor
        print("Movimiento seleccionado:", tablero[fila][columna])
        print("Valor Minimax:", mejor_valor)
        mover_ficha(fila, columna, "MAX")
        print("Distancia Manhattan:", distancia_manhattan(tablero))
    
# Crear el contenedor del tablero

# Algoritmo A* para resolver el rompecabezas
def algoritmo_a_estrella(estado):

    cola = []
    visitados = set()
    costos = {}

    estado_original = convertir_estado(estado)
    costos[estado_original] = 0

    heapq.heappush(
        cola,
        (
            distancia_manhattan(estado),
            0,
            estado_original,
            []
        )
    )

    while cola:

        prioridad, costo, actual, camino = heapq.heappop(cola)

        if actual in visitados:
            continue

        visitados.add(actual)

        estado_actual = [list(fila) for fila in actual]

        # Verificar si encontramos la solucion
        if estado_actual == objetivo:

            print("Solucion encontrada")
            print("Movimientos necesarios:", len(camino))
            print("Estados explorados:", len(visitados))

            return camino

        # Explorar los movimientos posibles
        for fila, columna in obtener_movimientos(estado_actual):

            nuevo_estado = simular_movimiento(
                estado_actual,
                fila,
                columna
            )

            clave = convertir_estado(nuevo_estado)

            nuevo_costo = costo + 1

            if clave in visitados:
                continue

            if nuevo_costo < costos.get(clave, float("inf")):

                costos[clave] = nuevo_costo

                heuristica = distancia_manhattan(nuevo_estado)

                prioridad = nuevo_costo + heuristica

                heapq.heappush(
                    cola,
                    (
                        prioridad,
                        nuevo_costo,
                        clave,
                        camino + [(fila, columna)]
                    )
                )

    return None


# Ejecutar los movimientos de forma animada
def animar_solucion(camino, indice=0):
    global animando

    # Verificar si termino la solucion
    if indice >= len(camino):

        boton_mezclar.config(state="normal")
        boton_reiniciar.config(state="normal")
        boton_ia.config(state="normal")
        boton_resolver.config(state="normal")

        for fila_botones in botones:
            for boton in fila_botones:
                boton.config(state="normal")

        animando = False
        actualizar_tablero()
        boton_competitivo.config(state="normal")
        print("Resolucion automatica finalizada")

        return

    # Obtener el siguiente movimiento
    fila, columna = camino[indice]

    # Ejecutar el movimiento
    mover_ficha(fila, columna)

    # Esperar 500 milisegundos
    ventana.after(
        500,
        lambda: animar_solucion(camino, indice + 1)
    )


marco_tablero = tk.Frame(
    ventana,
    bg="#79020C",
    padx=8,
    pady=8
)

marco_tablero.pack(pady=10)



# Crear los botones del rompecabezas
for fila in range(3):

    fila_botones = []

    for columna in range(3):

        numero = tablero[fila][columna]

        boton = tk.Button(
            marco_tablero,
            text=str(numero) if numero != 0 else "",
            font=("Arial", 26, "bold"),
            width=4,
            height=2,
            bg="#FFFFFF" if numero != 0 else "#79020C",
            fg="#a60311",
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            command=lambda f=fila, c=columna: mover_ficha(f, c)
        )

        boton.grid(
            row=fila,
            column=columna,
            padx=4,
            pady=4
        )

        fila_botones.append(boton)

    botones.append(fila_botones)


# Mostrar el contador de movimientos
contador = tk.Label(
    ventana,
    text="Movimientos: 0",
    font=("Arial", 14, "bold"),
    bg="#FFFFFF",
    fg="#a60311"
)

contador.pack(pady=4)

# Indicador de la distancia Manhattan
indicador_manhattan = tk.Label(
    ventana,
    text=f"Distancia Manhattan: {distancia_manhattan(tablero)}",
    font=("Arial", 14, "bold"),
    bg="#FFFFFF",
    fg="#a60311"
)

indicador_manhattan.pack(pady=5)
indicador_turno = tk.Label(ventana, font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#333333")
indicador_turno.pack(pady=3)


# Contenedor de los botones de control
marco_controles = tk.Frame(
    ventana,
    bg="#FFFFFF"
)

marco_controles.pack(pady=4)


# Boton para mezclar
boton_mezclar = tk.Button(
    marco_controles,
    text="Mezclar",
    font=("Arial", 12, "bold"),
    bg="#a60311",
    fg="#FFFFFF",
    width=12,
    height=2,
    relief="flat",
    cursor="hand2",
    command=mezclar_tablero
)

boton_mezclar.grid(
    row=0,
    column=0,
    padx=10
)


# Boton para reiniciar
boton_reiniciar = tk.Button(
    marco_controles,
    text="Reiniciar",
    font=("Arial", 12, "bold"),
    bg="#333333",
    fg="#FFFFFF",
    width=12,
    height=2,
    relief="flat",
    cursor="hand2",
    command=reiniciar_partida
)

boton_reiniciar.grid(
    row=0,
    column=1,
    padx=10
)
# Mantener la ventana abierta


# Boton para ejecutar una jugada de la IA
boton_ia = tk.Button(
    marco_controles,
    text="Jugada IA",
    font=("Arial", 12, "bold"),
    bg="#198754",
    fg="#FFFFFF",
    width=12,
    height=2,
    relief="flat",
    cursor="hand2",
    command=mejor_movimiento_ia
)

boton_ia.grid(
    row=0,
    column=2,
    padx=10
)

# Funcion provisional para la resolucion automatica

# Resolver automaticamente el rompecabezas
def resolver_automaticamente():
    global animando
    if modo_competitivo or animando:
        return

    if tablero == objetivo:
        print("El rompecabezas ya esta resuelto.")
        return

    print("-----------------------------")
    print("Iniciando resolucion con A*...")

    camino = algoritmo_a_estrella(tablero)

    if camino is None:

        print("No se encontro una solucion.")

        return

    animando = True
    boton_competitivo.config(state="disabled")
    # Bloquear los botones durante la animacion
    boton_mezclar.config(state="disabled")
    boton_reiniciar.config(state="disabled")
    boton_ia.config(state="disabled")
    boton_resolver.config(state="disabled")

    for fila_botones in botones:
        for boton in fila_botones:
            boton.config(state="disabled")

    # Iniciar la animacion
    animar_solucion(camino)



# Boton para resolver automaticamente
boton_resolver = tk.Button(
    marco_controles,
    text="Resolver automaticamente (A*)",
    font=("Arial", 12, "bold"),
    bg="#174A7E",
    fg="#FFFFFF",
    width=28,
    height=2,
    relief="flat",
    cursor="hand2",
    command=resolver_automaticamente
)

boton_resolver.grid(
    row=1,
    column=0,
    columnspan=3,
    pady=10
)
# Restablecer las variables de competencia al iniciar una partida.
def reiniciar_control():
    global turno_actual, posicion_anterior, partida_terminada, ultimo_valor_minimax
    turno_actual = "MAX"
    posicion_anterior = None
    partida_terminada = False
    ultimo_valor_minimax = None


def activar_modo_competitivo():
    global modo_competitivo
    modo_competitivo = not modo_competitivo
    reiniciar_partida()
    boton_competitivo.config(text="Volver al modo libre" if modo_competitivo else "Modo competitivo (Minimax)")


boton_competitivo = tk.Button(
    marco_controles, text="Modo competitivo (Minimax)",
    font=("Arial", 12, "bold"), bg="#a60311", fg="#FFFFFF",
    width=28, height=2, relief="flat", cursor="hand2",
    command=activar_modo_competitivo
)
boton_competitivo.grid(row=2, column=0, columnspan=3, pady=3)
actualizar_tablero()
ventana.mainloop()

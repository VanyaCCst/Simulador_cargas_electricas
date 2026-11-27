import math
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.figure_factory as ff

K = 8.99e9  # constante de coulomb

# Entradas y validación
def pedirNum(mensaje):
    while True:
        try:
            val = float(input(mensaje))
            if math.isfinite(val):  # Evita valores infinitos
                return val
            print("No se permiten valores infinitos.")
        except ValueError:
            print("Ingresa un valor numérico válido.")

def pedirEntero(mensaje, minimo, maximo=None):
    while True:
        try:
            val = int(input(mensaje))
            if val < minimo or (maximo is not None and val > maximo):
                rango = f"entre {minimo} y {maximo}" if maximo else f"mayor o igual a {minimo}"
                print(f"El número debe ser {rango}.")
                continue
            return val
        except ValueError:
            print("Ingresa un número entero válido.")

def calculoFuerzas(cargas, id_obj):
    q_obj, x_obj, y_obj = cargas[id_obj]
    fx_total, fy_total = 0.0, 0.0
    detalles = []

    for i, (q_i, x_i, y_i) in enumerate(cargas):
        if i == id_obj:
            continue  # Evita que la fuerza de una carga caiga sobre sí misma
        dx = x_obj - x_i
        dy = y_obj - y_i
        r = math.hypot(dx, dy)

        fuerza_Magnitud = K * abs(q_obj * q_i) / (r ** 2)
        fuerza_signo = (K * q_obj * q_i) / (r ** 2)
        fuerza_x = fuerza_signo * (dx / r)
        fuerza_y = fuerza_signo * (dy / r)

        fx_total += fuerza_x
        fy_total += fuerza_y

        tipo = "Repulsiva" if (q_obj * q_i) > 0 else ("Atracción" if (q_obj * q_i) < 0 else "Nula")

        detalles.append({
            "indice": i + 1,
            "distancia": r,
            "magnitud": fuerza_Magnitud,
            "fx": fuerza_x,
            "fy": fuerza_y,
            "tipo": tipo
        })
    return detalles, fx_total, fy_total

def calculoCampo(cargas, px, py):
    ex_total, ey_total = 0.0, 0.0
    for q_i, x_i, y_i in cargas:
        dx = px - x_i
        dy = py - y_i
        r = math.hypot(dx, dy)
        e_signo = (K * q_i) / (r ** 2)
        ex_total += e_signo * (dx / r)
        ey_total += e_signo * (dy / r)
    return ex_total, ey_total

def graficar(cargas, id_obj, fx_total, fy_total, puntoc):
    fig = go.Figure()
    xs = [c[1] for c in cargas] + [puntoc[0]]
    ys = [c[2] for c in cargas] + [puntoc[1]]
    margen = 2.0
    x_min, x_max = min(xs) - margen, max(xs) + margen 
    y_min, y_max = min(ys) - margen, max(ys) + margen 

    #campo electrico vectores
    grid_x, grid_y = np.meshgrid(np.linspace(x_min, x_max, 18), np.linspace(y_min, y_max, 18))
    u = np.zeros_like(grid_x)
    v = np.zeros_like(grid_y)

    for i in range(grid_x.shape[0]):   
        for j in range(grid_x.shape[1]):
            if any(math.hypot(grid_x[i, j] - cx, grid_y[i, j] - cy  ) < 0.25 for _, cx, cy in cargas):
                continue
            ex , ey,  = calculoCampo(cargas, grid_x[i, j], grid_y[i, j])
            mag = math.hypot(ex, ey)
            if mag > 0:
                u[i, j] = ex / mag
                v[i, j] = ey / mag

    quiver = ff.create_quiver(
        grid_x, grid_y, u , v, 
        scale = 0.25,
        arrow_scale = 0.3, 
        name = "Campo Elctrico", 
        line = dict (color = "lightgray")
    )
    fig.add_traces (quiver.data)            

    # cargas puntuales 
    for idx, (q, x, y ) in enumerate (cargas):
        color = "red" if q > 0 else ("blue" if q < 0 else "gray")
        signo = "+" if q > 0 else ("-" if q < 0 else " 0")
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode = "markers+text",
            marker = dict(size = 20, color = color, line = dict( width = 2, color = "black")),
            text = [f"q{idx+1} ({signo})"],
            textposition = "top center",
            name = f"q{idx+1}: {q:.2e} C"
        ))



def main():
    print("Simulador de cargas")
    a = pedirEntero("¿Cuántas cargas desea ingresar? (Mínimo 2): ", minimo=2)
    cargas = []

    for i in range(a):
        print(f"\nDatos de la carga {i + 1}")
        q = pedirNum("Valor de la carga q en Coulombs: ")
        while True:
            x = pedirNum("Posición de X en metros: ")
            y = pedirNum("Posición de Y en metros: ")
            if any(math.hypot(x - cx, y - cy) == 0 for _, cx, cy in cargas):
                print("Ya existe una carga en esa posición. Ingrese coordenadas distintas.")
            else:
                break
        cargas.append((q, x, y))

    # Cálculo de fuerza sobre una carga
    id_obj = pedirEntero(f"\n¿A qué carga le vamos a calcular la fuerza resultante? (1 a {a}): ", 1, a) - 1
    detalles, fx, fy = calculoFuerzas(cargas, id_obj)
    f_res = math.hypot(fx, fy)
    angulo = math.degrees(math.atan2(fy, fx))

    print("\nFuerza sobre la carga elegida")
    for d in detalles:
        print(f"Respecto a q{d['indice']}: r = {d['distancia']:.3f} m | Fuerza = {d['magnitud']:.3e} N ({d['tipo']})")
    print(f"Fuerza Total = Fx = {fx:.3e} N, Fy = {fy:.3e} N Fuerza total = {f_res:.3e} N (θ = {angulo:.2f}°)")

    # Cálculo de campo eléctrico
    print("\nCálculo del campo eléctrico en un punto P")
    while True:
        px = pedirNum("Posición de X en metros: ")
        py = pedirNum("Posición de Y en metros: ")
        if any(math.hypot(px - cx, py - cy) == 0 for _, cx, cy in cargas):
            print("El punto P coincide con una carga. Ingrese otras coordenadas.")
        else:
            break

    ex, ey = calculoCampo(cargas, px, py)
    e_res = math.hypot(ex, ey)
    angulo_e = math.degrees(math.atan2(ey, ex))
    print(f"Campo Total en P({px}, {py}) = Ex = {ex:.3e} N/C, Ey = {ey:.3e} N/C | E = {e_res:.3e} N/C (θ = {angulo_e:.2f}°)")

if __name__ == "__main__":
    main()
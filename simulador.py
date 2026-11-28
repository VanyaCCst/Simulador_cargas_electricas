import math
import numpy as np
import plotly.graph_objects as go
import plotly.figure_factory as ff

K = 8.99e9  # Constante de Coulomb (N*m^2/C^2)

def pedir_flotante(mensaje):
    while True:
        try:
            valor = float(input(mensaje))
            if not math.isnan(valor) and not math.isinf(valor):
                return valor
            print("Error: ingresa un número real válido.")
        except ValueError:
            print("Error: formato numérico incorrecto.")

def pedir_entero(mensaje, minimo, maximo=None):
    while True:
        try:
            valor = int(input(mensaje))
            if valor < minimo:
                print(f"El valor debe ser al menos {minimo}.")
            elif maximo is not None and valor > maximo:
                print(f"El valor no puede ser mayor a {maximo}.")
            else:
                return valor
        except ValueError:
            print("Error: debes ingresar un número entero.")

def existe_carga_en(cargas, x, y, tolerancia=0.0):
    for c in cargas:
        dist = math.hypot(x - c[1], y - c[2])
        if dist <= tolerancia:
            return True
    return False

def calcular_fuerzas(cargas, idx_objetivo):
    q_obj, x_obj, y_obj = cargas[idx_objetivo]
    fx_total = 0.0
    fy_total = 0.0
    lista_fuerzas = []

    for i in range(len(cargas)):
        if i == idx_objetivo:
            continue

        q_i, x_i, y_i = cargas[i]
        dx = x_obj - x_i
        dy = y_obj - y_i
        r = math.hypot(dx, dy)

        magnitud = K * abs(q_obj * q_i) / (r ** 2)
        f_con_signo = (K * q_obj * q_i) / (r ** 2)

        fx = f_con_signo * (dx / r)
        fy = f_con_signo * (dy / r)

        fx_total += fx
        fy_total += fy

        if q_obj * q_i > 0:
            interaccion = "Repulsión"
        elif q_obj * q_i < 0:
            interaccion = "Atracción"
        else:
            interaccion = "Nula"

        lista_fuerzas.append((i + 1, r, magnitud, interaccion))

    return lista_fuerzas, fx_total, fy_total

def calcular_campo(cargas, px, py):
    ex_total = 0.0
    ey_total = 0.0

    for i in range(len(cargas)):
        q_i, x_i, y_i = cargas[i]
        dx = px - x_i
        dy = py - y_i
        r = math.hypot(dx, dy)

        e_i = (K * q_i) / (r ** 2)
        ex_total += e_i * (dx / r)
        ey_total += e_i * (dy / r)

    return ex_total, ey_total

def graficar_simulacion(cargas, idx_objetivo, fx_total, fy_total, punto_p):
    fig = go.Figure()

    # Definir límites del plano con un margen de 2 metros
    lista_x = [punto_p[0]]
    lista_y = [punto_p[1]]
    for c in cargas:
        lista_x.append(c[1])
        lista_y.append(c[2])

    x_min, x_max = min(lista_x) - 2.0, max(lista_x) + 2.0
    y_min, y_max = min(lista_y) - 2.0, max(lista_y) + 2.0

    # Malla de vectores normalizados para el campo eléctrico
    malla_x, malla_y = np.meshgrid(np.linspace(x_min, x_max, 18), np.linspace(y_min, y_max, 18))
    u = np.zeros_like(malla_x)
    v = np.zeros_like(malla_y)

    filas, cols = malla_x.shape
    for i in range(filas):
        for j in range(cols):
            px_malla = malla_x[i, j]
            py_malla = malla_y[i, j]
            if existe_carga_en(cargas, px_malla, py_malla, tolerancia=0.25):
                continue
            ex, ey = calcular_campo(cargas, px_malla, py_malla)
            mag_e = math.hypot(ex, ey)
            if mag_e > 0:
                u[i, j] = ex / mag_e
                v[i, j] = ey / mag_e

    campo_vec = ff.create_quiver(
        malla_x, malla_y, u, v,
        scale=0.25,
        arrow_scale=0.3,
        name="Dirección del Campo E",
        line=dict(color="lightgray")
    )
    fig.add_traces(campo_vec.data)

    # Dibujar cargas
    for i in range(len(cargas)):
        q, x, y = cargas[i]
        if q > 0:
            color_carga, signo = "red", "+"
        elif q < 0:
            color_carga, signo = "blue", "-"
        else:
            color_carga, signo = "gray", "0"

        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode="markers+text",
            marker=dict(size=20, color=color_carga, line=dict(width=2, color="black")),
            text=[f"q{i+1} ({signo})"],
            textposition="top center",
            name=f"q{i+1} = {q:.2e} C"
        ))

    # Vector de fuerza neta sobre la carga elegida
    mag_f = math.hypot(fx_total, fy_total)
    if mag_f > 0:
        _, x_obj, y_obj = cargas[idx_objetivo]
        escala_f = 1.2 / mag_f
        fig.add_annotation(
            x=x_obj + fx_total * escala_f,
            y=y_obj + fy_total * escala_f,
            ax=x_obj, ay=y_obj,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=3, arrowsize=1.5, arrowwidth=3, arrowcolor="green"
        )

    # Punto P y vector de campo eléctrico en P
    px, py = punto_p
    ex_p, ey_p = calcular_campo(cargas, px, py)
    mag_ep = math.hypot(ex_p, ey_p)

    fig.add_trace(go.Scatter(
        x=[px], y=[py],
        mode="markers+text",
        marker=dict(size=12, symbol="x", color="purple"),
        text=[f"P({px}, {py})"],
        textposition="bottom center",
        name=f"Punto P ({mag_ep:.2e} N/C)"
    ))

    if mag_ep > 0:
        escala_e = 1.2 / mag_ep
        fig.add_annotation(
            x=px + ex_p * escala_e,
            y=py + ey_p * escala_e,
            ax=px, ay=py,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=3, arrowsize=1.5, arrowwidth=3, arrowcolor="purple"
        )

    # Animación de desplazamiento inicial de la carga objetivo
    if mag_f > 0:
        _, x0, y0 = cargas[idx_objetivo]
        fig.add_trace(go.Scatter(
            x=[x0], y=[y0],
            mode="markers",
            marker=dict(size=22, color="gold", line=dict(width=2, color="black")),
            name=f"Movimiento q{idx_objetivo+1} (F = {mag_f:.2e} N)"
        ))
        traza_anim = len(fig.data) - 1
        paso_x = (fx_total / mag_f) * 0.12
        paso_y = (fy_total / mag_f) * 0.12

        cuadros = []
        for k in range(25):
            cuadros.append(go.Frame(
                data=[go.Scatter(x=[x0 + paso_x * k], y=[y0 + paso_y * k])],
                traces=[traza_anim]
            ))

        fig.frames = cuadros
        fig.update_layout(
            updatemenus=[dict(
                type="buttons",
                showactive=False,
                x=0.0, y=1.18,
                buttons=[dict(
                    label="Simular movimiento",
                    method="animate",
                    args=[None, dict(frame=dict(duration=50, redraw=True), fromcurrent=True)]
                )]
            )]
        )

    fig.update_layout(
        title="Simulador de cargas electricas (Verde: Fuerza neta, Morado: Campo en P)",
        xaxis_title="X (m)",
        yaxis_title="Y (m)",
        yaxis=dict(scaleanchor="x", scaleratio=1),
        template="plotly_white"
    )

    fig.write_html("simulacion_cargas.html", auto_open=True)

def main():
    print("Simulador")
    num_cargas = pedir_entero("¿Cuántas cargas deseas ingresar? (Mínimo 2): ", minimo=2)
    cargas = []

    for i in range(num_cargas):
        print(f"\n Carga {i + 1} ")
        q = pedir_flotante("Valor de la carga q (en Coulombs, ej. 1e-6): ")
        while True:
            x = pedir_flotante("Coordenada X en metros: ")
            y = pedir_flotante("Coordenada Y en metros: ")
            if existe_carga_en(cargas, x, y):
                print("Ya hay un valor en esas coordenadas. Ingresa otras coordenadas.")
            else:
                break
        cargas.append((q, x, y))

    idx_objetivo = pedir_entero(f"\n¿Sobre qué carga deseas calcular la fuerza neta? (1 a {num_cargas}): ", 1, num_cargas) - 1
    detalles, fx, fy = calcular_fuerzas(cargas, idx_objetivo)
    f_neta = math.hypot(fx, fy)
    angulo_f = math.degrees(math.atan2(fy, fx))

    print(f"\nResultados de fuerza sobre q{idx_objetivo + 1}:")
    for idx_otra, dist, mag, tipo in detalles:
        print(f"  - Con q{idx_otra}: r = {dist:.3f} m | |F| = {mag:.3e} N ({tipo})")
    print(f"  Fuerza resultante: Fx = {fx:.3e} N, Fy = {fy:.3e} N | |F| = {f_neta:.3e} N (θ = {angulo_f:.2f}°)")

    print("\n Cálculo de Campo Eléctrico en un punto P")
    while True:
        px = pedir_flotante("Coordenada X del punto P en metros: ")
        py = pedir_flotante("Coordenada Y del punto P en metros: ")
        if existe_carga_en(cargas, px, py):
            print("El punto P no puede estar encima de una carga.")
        else:
            break

    ex, ey = calcular_campo(cargas, px, py)
    e_neto = math.hypot(ex, ey)
    angulo_e = math.degrees(math.atan2(ey, ex))
    print(f"Campo en P({px}, {py}): Ex = {ex:.3e} N/C, Ey = {ey:.3e} N/C | |E| = {e_neto:.3e} N/C (θ = {angulo_e:.2f}°)")

    graficar_simulacion(cargas, idx_objetivo, fx, fy, (px, py))

if __name__ == "__main__":
    main()

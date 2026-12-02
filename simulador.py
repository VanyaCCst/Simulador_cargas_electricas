import math
import numpy as np
import plotly.graph_objects as go
import plotly.figure_factory as ff

# Constante de Coulomb
k = 8.99e9

def leer_float(texto):
    while True:
        try:
            num = float(input(texto))
            if not math.isnan(num) and not math.isinf(num):
                return num
            print("Ingresa un numero valido.")
        except ValueError:
            print("Formato incorrecto, intenta de nuevo.")

def leer_int(texto, minimo, maximo=None):
    while True:
        try:
            num = int(input(texto))
            if num < minimo:
                print(f"Debe ser minimo {minimo}.")
            elif maximo is not None and num > maximo:
                print(f"No puede ser mayor a {maximo}.")
            else:
                return num
        except ValueError:
            print("Ingresa un numero entero.")

def punto_ocupado(cargas, x, y, margen=0.0):
    for c in cargas:
        if math.hypot(x - c[1], y - c[2]) <= margen:
            return True
    return False

def sentido_1d(fx):
    if fx > 1e-15:
        return "derecha (+X)"
    elif fx < -1e-15:
        return "izquierda (-X)"
    return "nulo"

def fuerzas_sobre_carga(cargas, objetivo):
    q_obj, x_obj, y_obj = cargas[objetivo]
    fx_neta = 0.0
    fy_neta = 0.0
    resultados = []

    for i in range(len(cargas)):
        if i == objetivo:
            continue

        q_i, x_i, y_i = cargas[i]
        dx = x_obj - x_i
        dy = y_obj - y_i
        r = math.hypot(dx, dy)

        # Magnitud y componentes con signo
        f_mag = k * abs(q_obj * q_i) / (r ** 2)
        f_signo = (k * q_obj * q_i) / (r ** 2)

        fx = f_signo * (dx / r)
        fy = f_signo * (dy / r)

        fx_neta += fx
        fy_neta += fy

        if q_obj * q_i > 0:
            tipo = "Repulsion"
        elif q_obj * q_i < 0:
            tipo = "Atraccion"
        else:
            tipo = "Nula"

        resultados.append((i + 1, r, f_mag, fx, fy, tipo))

    return resultados, fx_neta, fy_neta

def campo_en_punto(cargas, px, py):
    ex_total = 0.0
    ey_total = 0.0

    for q_i, x_i, y_i in cargas:
        dx = px - x_i
        dy = py - y_i
        r = math.hypot(dx, dy)

        e = (k * q_i) / (r ** 2)
        ex_total += e * (dx / r)
        ey_total += e * (dy / r)

    return ex_total, ey_total

def hacer_grafica(cargas, objetivo, det_fuerzas, fx_neta, fy_neta, puntos):
    fig = go.Figure()

    # Sacar limites de la grafica con un margen de 2m
    xs = [p[0] for p in puntos] + [c[1] for c in cargas]
    ys = [p[1] for p in puntos] + [c[2] for c in cargas]
    x_min, x_max = min(xs) - 2.0, max(xs) + 2.0
    y_min, y_max = min(ys) - 2.0, max(ys) + 2.0

    # Malla de fondo para el campo electrico
    gx, gy = np.meshgrid(np.linspace(x_min, x_max, 18), np.linspace(y_min, y_max, 18))
    u = np.zeros_like(gx)
    v = np.zeros_like(gy)

    for i in range(gx.shape[0]):
        for j in range(gx.shape[1]):
            if punto_ocupado(cargas, gx[i, j], gy[i, j], margen=0.25):
                continue
            ex, ey = campo_en_punto(cargas, gx[i, j], gy[i, j])
            mag = math.hypot(ex, ey)
            if mag > 0:
                u[i, j] = ex / mag
                v[i, j] = ey / mag

    quiver = ff.create_quiver(
        gx, gy, u, v,
        scale=0.25,
        arrow_scale=0.3,
        name="Campo E (direccion)",
        line=dict(color="lightgray")
    )
    fig.add_traces(quiver.data)

    # Graficar las cargas
    for i, (q, x, y) in enumerate(cargas):
        if q > 0:
            color, signo = "red", "+"
        elif q < 0:
            color, signo = "blue", "-"
        else:
            color, signo = "gray", "0"

        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode="markers+text",
            marker=dict(size=20, color=color, line=dict(width=2, color="black")),
            text=[f"q{i+1} ({signo})"],
            textposition="top center",
            name=f"q{i+1} = {q:.2e} C"
        ))

    # Flechas de fuerzas individuales (naranja)
    _, x_obj, y_obj = cargas[objetivo]
    for num_q, _, f_mag, fxi, fyi, _ in det_fuerzas:
        if f_mag > 0:
            esc = 0.9 / f_mag
            xf = x_obj + fxi * esc
            yf = y_obj + fyi * esc
            fig.add_annotation(
                x=xf, y=yf, ax=x_obj, ay=y_obj,
                xref="x", yref="y", axref="x", ayref="y",
                showarrow=True, arrowhead=2, arrowsize=1.2, arrowwidth=2, arrowcolor="orange"
            )
            fig.add_trace(go.Scatter(
                x=[x_obj, xf], y=[y_obj, yf],
                mode="lines",
                line=dict(color="orange", width=2, dash="dot"),
                name=f"F de q{num_q} ({f_mag:.2e} N)"
            ))

    # Flecha de fuerza neta (verde)
    f_total = math.hypot(fx_neta, fy_neta)
    if f_total > 0:
        esc_f = 1.3 / f_total
        fig.add_annotation(
            x=x_obj + fx_neta * esc_f,
            y=y_obj + fy_neta * esc_f,
            ax=x_obj, ay=y_obj,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=3, arrowsize=1.5, arrowwidth=3.5, arrowcolor="green"
        )

    # Puntos P y su vector de campo (morado)
    for i, (px, py) in enumerate(puntos):
        ex_p, ey_p = campo_en_punto(cargas, px, py)
        e_mag = math.hypot(ex_p, ey_p)

        fig.add_trace(go.Scatter(
            x=[px], y=[py],
            mode="markers+text",
            marker=dict(size=11, symbol="x", color="purple"),
            text=[f"P{i+1}({px}, {py})"],
            textposition="bottom center",
            name=f"P{i+1}: |E| = {e_mag:.2e} N/C"
        ))

        if e_mag > 0:
            esc_e = 1.1 / e_mag
            fig.add_annotation(
                x=px + ex_p * esc_e,
                y=py + ey_p * esc_e,
                ax=px, ay=py,
                xref="x", yref="y", axref="x", ayref="y",
                showarrow=True, arrowhead=3, arrowsize=1.4, arrowwidth=2.5, arrowcolor="purple"
            )

    # Animacion del movimiento inicial
    if f_total > 0:
        fig.add_trace(go.Scatter(
            x=[x_obj], y=[y_obj],
            mode="markers",
            marker=dict(size=22, color="gold", line=dict(width=2, color="black")),
            name=f"Fuerza Neta q{objetivo+1} ({f_total:.2e} N)"
        ))
        idx_anim = len(fig.data) - 1
        dx_anim = (fx_neta / f_total) * 0.12
        dy_anim = (fy_neta / f_total) * 0.12

        frames = [
            go.Frame(
                data=[go.Scatter(x=[x_obj + dx_anim * step], y=[y_obj + dy_anim * step])],
                traces=[idx_anim]
            )
            for step in range(25)
        ]

        fig.frames = frames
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
        title="Simulador de Cargas (Naranja: F individual | Verde: F neta | Morado: Campo E)",
        xaxis_title="X (m)",
        yaxis_title="Y (m)",
        yaxis=dict(scaleanchor="x", scaleratio=1),
        template="plotly_white"
    )

    fig.show()

def main():
    print("--- Simulador de Cargas y Campo Electrico ---")
    dim = leer_int("Elige dimension (1 para 1D, 2 para 2D): ", 1, 2)
    
    min_cargas = 2 if dim == 1 else 3
    n = leer_int(f"Numero de cargas (minimo {min_cargas}): ", min_cargas)
    cargas = []

    for i in range(n):
        print(f"\nCarga {i + 1}:")
        q = leer_float("Valor en Coulombs (ej. 2e-6): ")
        while True:
            x = leer_float("Posicion X (m): ")
            y = 0.0 if dim == 1 else leer_float("Posicion Y (m): ")
            if punto_ocupado(cargas, x, y):
                print("Ya hay una carga ahi, pon otras coordenadas.")
            else:
                break
        cargas.append((q, x, y))

    objetivo = leer_int(f"\nCarga sobre la que quieres calcular la fuerza (1 a {n}): ", 1, n) - 1
    det_fuerzas, fx, fy = fuerzas_sobre_carga(cargas, objetivo)
    f_neta = math.hypot(fx, fy)
    ang_f = math.degrees(math.atan2(fy, fx))

    print(f"\n--- Resultados de fuerza sobre q{objetivo + 1} ---")
    for num_q, dist, mag, fxi, fyi, tipo in det_fuerzas:
        if dim == 1:
            print(f"Con q{num_q}: r = {dist:.3f} m | |F| = {mag:.3e} N | Fx = {fxi:.3e} N ({tipo}, hacia {sentido_1d(fxi)})")
        else:
            print(f"Con q{num_q}: r = {dist:.3f} m | |F| = {mag:.3e} N | Fx = {fxi:.3e} N, Fy = {fyi:.3e} N ({tipo})")

    if dim == 1:
        print(f"Fuerza neta: Fx = {fx:.3e} N | |F| = {f_neta:.3e} N | Sentido: {sentido_1d(fx)}")
    else:
        print(f"Fuerza neta: Fx = {fx:.3e} N, Fy = {fy:.3e} N | |F| = {f_neta:.3e} N | Angulo: {ang_f:.2f} grados")

    print("\n--- Calculo de Campo Electrico ---")
    n_puntos = leer_int("Cuantos puntos P vas a evaluar (minimo 3): ", 3)
    puntos = []

    for j in range(n_puntos):
        print(f"\nPunto P{j + 1}:")
        while True:
            px = leer_float("Coordenada X (m): ")
            py = 0.0 if dim == 1 else leer_float("Coordenada Y (m): ")
            if punto_ocupado(cargas, px, py):
                print("No puedes poner el punto encima de una carga.")
            else:
                break
        puntos.append((px, py))

    print("\n--- Resultados del Campo Electrico ---")
    for j, (px, py) in enumerate(puntos):
        ex, ey = campo_en_punto(cargas, px, py)
        e_neto = math.hypot(ex, ey)
        ang_e = math.degrees(math.atan2(ey, ex))
        if dim == 1:
            print(f"P{j+1}({px}, {py}): Ex = {ex:.3e} N/C | |E| = {e_neto:.3e} N/C | Sentido: {sentido_1d(ex)}")
        else:
            print(f"P{j+1}({px}, {py}): Ex = {ex:.3e} N/C, Ey = {ey:.3e} N/C | |E| = {e_neto:.3e} N/C | Angulo: {ang_e:.2f} grados")

    hacer_grafica(cargas, objetivo, det_fuerzas, fx, fy, puntos)

if __name__ == "__main__":
    main()

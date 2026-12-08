# Simulador de cargas eléctricas puntuales

Proyecto final de **Mecánica y Electromagnetismo** — ESCOM-IPN, grupo **2CV2**
Profesor: Dr. David Correa Coyac

## Integrantes

- Vanya Castillo Castillo
- Ángel Adrián Hernández Luna
- Abel Pineda Godinez
- Sara Mariana Ugalde Puebla

## Descripción

Programa en Python que simula un sistema de cargas eléctricas puntuales usando la
**ley de Coulomb** y el **principio de superposición**. Se abre una ventana interactiva
donde el usuario elige **1D o 2D**, coloca las cargas con el mouse (o escribiendo sus
coordenadas) y el programa recalcula todo al instante:

- La **distancia** y la **fuerza** que cada carga ejerce sobre una carga elegida, indicando
  si la interacción es de **atracción** o **repulsión**.
- Las **componentes Fx y Fy** de cada fuerza (en 2D) o su **sentido +x / −x** (en 1D).
- La **fuerza neta** por suma vectorial: componentes, magnitud y dirección (ángulo en 2D,
  sentido en 1D), con una comprobación mediante F = qE.
- El **campo eléctrico total** en varios puntos P definidos por el usuario (al menos 3):
  componentes, magnitud y dirección.
- Una gráfica con las cargas (rojo = positiva, azul = negativa), las fuerzas individuales,
  la fuerza neta, el vector de campo en cada punto P y el mapa de dirección del campo.

Modelo físico (unidades SI):

$$F = k\frac{|q_1 q_2|}{r^2} \qquad E = k\frac{|q|}{r^2} \qquad \vec F = q\vec E \qquad k = 8.99\times10^{9}\ \mathrm{N\,m^2/C^2}$$

## Lenguaje y bibliotecas

| Herramienta           | Uso                                                               |
| --------------------- | ----------------------------------------------------------------- |
| Python 3.9 o superior | Lenguaje del programa                                             |
| NumPy                 | Malla de puntos para el mapa de dirección del campo               |
| Matplotlib            | Ventana interactiva: gráfica, botones, cuadros de texto y clics   |

## Instalación

1. Instala Python 3 desde <https://www.python.org/downloads/> (en Windows marca _Add Python to PATH_).
2. Clona el repositorio y entra a la carpeta:

   ```bash
   git clone https://github.com/VanyaCCst/Simulador_cargas_electricas.git
   cd Simulador_cargas_electricas
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

   (si `pip` no se reconoce, usa `python -m pip install -r requirements.txt`)

   En Linux, si aparece un error de `tkinter`, instálalo con `sudo apt install python3-tk`
   (Ubuntu/Debian). En Windows y macOS ya viene incluido con Python.

## Ejecución

```bash
python simulador.py
```

En macOS/Linux puede ser `python3 simulador.py`. Se abre la ventana
**"Simulador de cargas eléctricas"**: a la izquierda el plano, a la derecha los resultados
y abajo los controles.

## Cómo se usa

| Acción                                                            | Resultado                                                        |
| ----------------------------------------------------------------- | ---------------------------------------------------------------- |
| Elegir **1D** o **2D** en _Dimensión_                             | En 1D todo queda sobre el eje x (y = 0)                          |
| Escribir el valor en **Carga q (C)** y dar **clic izquierdo** en el plano | Agrega una carga ahí (la posición se redondea según el zoom: a 0.1 m con la vista inicial) |
| Escribir las coordenadas en los cuadros **x (m)** y **y (m)** y pulsar **Agregar carga en (x, y)** | Agrega la carga en coordenadas exactas (en 1D solo aparece el cuadro x) |
| Elegir **Agregar carga** o **Agregar punto P** en _¿Qué quieres agregar?_ | Arriba de la gráfica se indica qué agrega el clic y el botón cambia a _Agregar punto P en (x, y)_; con puntos P se oculta el cuadro de q |
| Pulsar **Enter** en un cuadro                                     | Pasa al siguiente cuadro (q → x → y); en el último agrega la carga o el punto y regresa al primero. **Tab** solo cambia de cuadro |
| **Clic izquierdo sobre una carga**                                | La elige como carga objetivo (aro dorado)                        |
| Elegir **Agregar punto P** y dar clic (o escribir x, y)          | Agrega un punto donde se calcula el campo                        |
| **Clic derecho** sobre una carga o un punto                       | Lo borra                                                         |
| **Ajustar vista**                                                 | Encuadra todas las cargas y puntos                               |
| **Borrar todo**                                                   | Empieza de nuevo                                                 |

Se necesitan al menos **2 cargas en 1D**, **3 cargas en 2D** y **3 puntos P**; el panel
de resultados indica lo que falta. Máximo: 6 cargas y 5 puntos.

En la gráfica el **largo de cada flecha es proporcional a su magnitud** (las fuerzas y el
campo usan escalas distintas). Las flechas grises solo indican la dirección del campo.
En 1D las fuerzas individuales se dibujan arriba del eje y los vectores de campo abajo,
para que no se encimen. Con el ícono de guardar (disquete) de la barra de la ventana se guarda la imagen.

### Unidades

- Cargas en **coulombs (C)**. Notación científica permitida: `1e-6` = 1 µC, `-2e-6` = −2 µC.
- Posiciones y distancias en **metros (m)**.
- Fuerzas en **newtons (N)** y campo en **N/C**. Los ángulos se miden en grados desde el eje +x.

### Validaciones

- Solo se aceptan valores numéricos en la carga y en las coordenadas x, y; si no, aparece un mensaje de error.
- No se permiten dos cargas en la misma posición: deben estar separadas al menos **1 µm** (10⁻⁶ m).
- No se permite un punto P sobre una carga ni a menos de 1 µm de ella (tampoco una carga sobre un punto P), así que el
  campo nunca se calcula en la posición de una carga.
- No se calcula la fuerza de una carga sobre sí misma.
- En 1D no se pide y: todas las cargas y puntos quedan sobre el eje x.

Límites de entrada (evitan que los cálculos se desborden a `inf`/`nan` o dividan entre casi 0):

| Dato                         | Rango aceptado                                      |
| ---------------------------- | --------------------------------------------------- |
| Valor de la carga \|q\|       | De 10⁻¹⁸ C a 1000 C, con signo; **q = 0 no se acepta** |
| Formato de q                 | `1e-6`, `-2e-6`, `1x10^-6`, `2*10**-6` o `10^-6`; arriba del cuadro se muestra cómo se leyó (q = +1.000×10⁻⁶ C) |
| Letras y otros símbolos     | Los cuadros no los dejan escribir (solo números, `.`, `+`, `-`, `e`; en q también `x`, `^`, `*`, `(`, `)`) y avisan abajo a la derecha |
| Coordenadas x, y             | De −1 000 000 m a 1 000 000 m                       |
| Separación entre cargas y puntos | Al menos 1 µm (10⁻⁶ m)                          |
| Cantidad                     | Máximo 6 cargas y 5 puntos P                        |

No se aceptan `nan`, `inf` ni números que se desborden (por ejemplo `1e400`). Si un dato
está fuera de rango, el programa lo rechaza y muestra el motivo abajo a la derecha.

## Ejemplo de uso (2D)

Entrada: modo 2D; q1 = 1 µC en (0, 0) m, q2 = −2 µC en (3, 0) m, q3 = 3 µC en (0, 4) m;
fuerza sobre q1; campo en P1(1, 1), P2(2, 3) y P3(−1, 2) m.

1. Escribir `1e-6` en _Carga q_, `0` en _x_, `0` en _y_ y pulsar _Agregar carga en (x, y)_.
2. Repetir con q = `-2e-6` en x = `3`, y = `0` y con q = `3e-6` en x = `0`, y = `4`.
3. Elegir _Agregar punto P_ y aplicar (x, y) = (`1`, `1`), (`2`, `3`) y (`-1`, `2`).

Panel de resultados:

```text
FUERZAS SOBRE q1 (N)
 De   r (m)     Fx           Fy           |F|         Tipo
 q2   3.000     +1.998×10⁻³  0            1.998×10⁻³  Atracción
 q3   4.000     0            -1.686×10⁻³  1.686×10⁻³  Repulsión
 Neta           +1.998×10⁻³  -1.686×10⁻³  2.614×10⁻³  θ = -40.16°
 Comprobación: q1·E = (+1.998×10⁻³, -1.686×10⁻³) N  (F = qE)

CAMPO ELÉCTRICO TOTAL (N/C)
 Punto         Ex           Ey           |E|         θ
 P1(1, 1)      +7.248×10³   -9.883×10²   7.315×10³   -7.8°
 P2(2, 3)      +5.777×10³   -3.543×10³   6.776×10³   -31.5°
 P3(-1, 2)     -2.412×10³   -3.618×10³   4.349×10³   -123.7°
```

Interpretación: q2 es negativa, así que **atrae** a q1 hacia +x; q3 es positiva, así
que la **repele** hacia −y. La fuerza neta apunta hacia abajo a la derecha (−40.16°).

Comprobación manual de la fuerza de q2 sobre q1:
F = (8.99×10⁹)(1×10⁻⁶)(2×10⁻⁶) / 3² = 1.998×10⁻³ N

## Ejemplo de uso (1D)

Entrada: modo 1D; q1 = 2 µC en x = 0, q2 = −3 µC en x = 2, q3 = 1 µC en x = 5 (m);
fuerza sobre q3 (clic sobre ella); campo en x = 1, −2 y 7 m.

```text
FUERZAS SOBRE q3 (N)
 De   r (m)     |F|          Sentido  Tipo
 q1   5.000     7.192×10⁻⁴   +x       Repulsión
 q2   3.000     2.997×10⁻³   -x       Atracción
 Neta           2.277×10⁻³   -x
 Comprobación: q3·E = -2.277×10⁻³ N  (F = qE)

CAMPO ELÉCTRICO TOTAL (N/C)
 Punto        Ex           |E|          Sentido
 P1(1)        +4.439×10⁴   4.439×10⁴    +x
 P2(-2)       -2.993×10³   2.993×10³    -x
 P3(7)        +1.536×10³   1.536×10³    +x
```

Interpretación: q1 (positiva) repele a q3 hacia +x, pero q2 (negativa) está más cerca y
la atrae hacia −x con más fuerza, así que la fuerza neta va hacia −x.

## Estructura del repositorio

```text
Simulador_cargas_electricas/
├── simulador.py         # Programa principal (cálculos y ventana interactiva)
├── requirements.txt     # Dependencias: numpy, matplotlib
├── PRUEBAS.txt          # Plan de pruebas paso a paso (casos 1-3, validaciones, análisis)
├── EXPLICACION_CODIGO.txt  # Explicación de cada parte de simulador.py
├── README.md            # Este archivo
├── LICENSE
├── reporte/
│   └── reporte.tex      # Reporte en LaTeX (genera reporte.pdf)
└── Imágenes/
    ├── Pruebas_imágenes/   # Capturas de cada prueba de PRUEBAS.txt (prueba_N.png)
    └── Reporte_imágenes/   # Logos del IPN y de la ESCOM para la portada del reporte
```

Clases de `simulador.py` (todos los nombres están en español):

| Clase                  | Qué hace                                                                                     |
| ---------------------- | -------------------------------------------------------------------------------------------- |
| `Carga`                | Carga puntual: `valor` (q, en C) y posición `x`, `y` (m)                                     |
| `PuntoCampo`           | Punto donde se calcula el campo eléctrico                                                    |
| `FuerzaIndividual`     | Fuerza de otra carga sobre la elegida: `distancia`, `magnitud`, `componente_x`, `componente_y` e `interaccion` |
| `SistemaCargas`        | Lista de cargas; `calcular_fuerzas_sobre` (Coulomb + superposición) y `calcular_campo_en`    |
| `SimuladorInteractivo` | Ventana: controles, clics, validaciones, gráfica y panel de resultados                       |

## Limitaciones

- Modelo de **cargas puntuales** en el vacío: no considera el tamaño de las cargas ni medios materiales.
- El cálculo es **electrostático**: las cargas están fijas y no se simula su movimiento.
- Cerca de una carga el campo crece sin límite (r → 0); por eso no se calcula sobre ella.

## Uso de inteligencia artificial

Como lo permite el enunciado, usamos una herramienta de inteligencia artificial y aquí
documentamos para qué.

**Herramienta:** Claude Code (asistente de programación de Anthropic, modelo Claude),
dentro de Visual Studio Code.

**Para qué se usó:**

| Tarea | Qué hizo la IA |
| ----- | -------------- |
| Interfaz | Hacer la ventana interactiva con Matplotlib: agregar cargas y puntos con clic o escribiendo x, y; selectores 1D/2D; botones; Enter para avanzar; resultados en notación científica (×10ⁿ) |
| Validaciones y pruebas de estrés | Agregar validaciones (solo números, cargas no encimadas, campo nunca sobre una carga, límites para evitar desbordes) y probar el programa con valores extremos para encontrar y corregir errores |
| Documentación | Redactar este README, `requirements.txt`, el plan de pruebas (`PRUEBAS.txt`) y la explicación del código (`EXPLICACION_CODIGO.txt`) |

**Lo que hizo el equipo:**

- El programa original con los cálculos físicos, del que salieron las fórmulas que se conservaron.
- Decidir qué se pedía, revisar cada cambio y probar el programa en la ventana real.
- Hacer las pruebas de `PRUEBAS.txt`, tomar las capturas de `Imágenes/Pruebas_imágenes/` y comprobar
  a mano que los resultados coinciden con la teoría.
- Elaborar el reporte, el análisis físico y las conclusiones.

Todos los integrantes revisamos el código y la explicación para poder explicar el
funcionamiento del programa, el modelo físico y los resultados.

## Licencia

Ver [LICENSE](LICENSE).

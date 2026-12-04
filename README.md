# Simulador_cargas_electricas
Simulador de cargas eléctricas puntuales: Ley de Coulomb, fuerza neta y campo eléctrico (en 1D y 2D).

# Integrantes
* Castillo Castillo Vanya* Abel
* Pineda Godínez Abel
* Ugalde Puebla Sara Mariana
* Hernandez Luna Angel Adrian
  
# Descripción
Programa interactivo desarrollado en Python para simular sistemas de cargas eléctricas puntuales en una (1D) y dos dimensiones (2D). Utiliza la Ley de Coulomb para calcular las fuerzas electrostáticas individuales (atracción o repulsión), la fuerza neta sobre una carga objetivo y el campo eléctrico resultante en múltiples puntos de prueba $P$. Además, genera una visualización gráfica interactiva con el mapa vectorial del campo eléctrico, los vectores de fuerza y una animación del movimiento inicial de la carga.

# Lenguaje y Librerías
* Lenguaje: Python 3
* Librerías estándar: math
* Librerías externas:
  * `numpy` (generación de mallas y cálculo numérico)
  * `plotly` (`plotly.graph_objects` y `plotly.figure_factory` para gráficas interactivas, vectores y animación)

# Instrucciones de Instalación y Ejecución

1. Clonar el repositorio o descargar los archivos:

git clone https://github.com/VanyaCCst/Simulador_cargas_electricas.git

2. Instalar las dependencias necesarias:
   pip install numpy plotly
   
3.Ejecutar el simulador:
   python simulador.py

# Ejemplo de uso

# Simulador de Cargas y Campo Electrico

Elige dimension (1 para 1D, 2 para 2D): 2
Numero de cargas (minimo 3): 3

* Carga 1:
Valor en Coulombs (ej. 2e-6): 2e-6
Posicion X (m): 0
Posicion Y (m): 0

* Carga 2:
Valor en Coulombs (ej. 2e-6): -3e-6
Posicion X (m): 2
Posicion Y (m): 0

* Carga 3:
Valor en Coulombs (ej. 2e-6): 1.5e-6
Posicion X (m): 0
Posicion Y (m): 2

Carga sobre la que quieres calcular la fuerza (1 a 3): 1

# Calculo de Campo Electrico
Cuantos puntos P vas a evaluar (minimo 3): 3

* Punto P1:
Coordenada X (m): 1
Coordenada Y (m): 1

* Punto P2:
Coordenada X (m): -1
Coordenada Y (m): 1

* Punto P3:
Coordenada X (m): 2
Coordenada Y (m): 2

# Salida en consola:

* Resultados de fuerza sobre q1

Con q2:
   r = 2.000 m 
  |F| = 1.349e-02 N
  Fx = 1.349e-02 N
  Fy = 0.000e+00 N (Atraccion)
  
Con q3: 
  r = 2.000 m  
  |F| = 6.743e-03 N  
  Fx = 0.000e+00 N
  Fy = -6.743e-03 N (Repulsion)
  
Fuerza neta: 
  Fx = 1.349e-02 N
  Fy = -6.743e-03 N 
  |F| = 1.508e-02 N
  Angulo: -26.57 grados

 * Resultados del Campo Electrico
   
P1(1.0, 1.0): 

Ex = 1.988e+04 N/C
Ey = -2.248e+03 N/C 
|E| = 2.001e+04 N/C 
Angulo: -6.45 grados

P2(-1.0, 1.0): 
Ex = -9.354e+03 N/C
Ey = 3.596e+02 N/C 
|E| = 9.361e+03 N/C 
Angulo: 177.80 grados

P3(2.0, 2.0): 
Ex = 4.611e+03 N/C
Ey = -5.611e+03 N/C
|E| = 7.263e+03 N/C 
Angulo: -50.59 grados

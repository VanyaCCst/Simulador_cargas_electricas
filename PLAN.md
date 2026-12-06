# Plan de trabajo – Simulador de cargas eléctricas

Lista de lo que falta para cumplir el enunciado del proyecto final (tercer parcial).
Marquen cada casilla con `[x]` cuando terminen la tarea y suban el cambio al repositorio.
El orden importa: primero el programa, después las pruebas y al final el reporte.

## Ya está hecho

- [x] Ley de Coulomb: fuerza de cada carga sobre la carga elegida, con atracción o repulsión
- [x] Fuerza neta por superposición: Fx, Fy, magnitud y ángulo
- [x] Campo eléctrico total en un punto
- [x] Validación de datos numéricos con `try/except`
- [x] No permitir dos cargas en la misma posición
- [x] No calcular el campo en la posición de una carga
- [x] No calcular la fuerza de una carga sobre sí misma
- [x] Gráfica con cargas (rojo = positiva, azul = negativa), fuerza neta y mapa de campo
- [x] Borrador del README

## 1. Completar el programa

- [x] Menú inicial para elegir **1D o 2D**
- [x] En 1D: pedir solo la coordenada x y mostrar el **sentido** (+x o −x) de cada fuerza, de la fuerza neta y del campo
- [x] Exigir el mínimo de cargas: **2 en 1D y 3 en 2D**
- [x] Calcular el campo en **al menos 3 puntos** definidos por el usuario (no solo uno)
- [x] Mostrar **Fx y Fy de cada fuerza individual**, no solo de la fuerza neta
- [x] Mostrar la distancia de cada carga a la carga elegida (revisar que salga en todos los casos)

## 2. Mejorar la gráfica

- [x] Dibujar las **fuerzas individuales** como flechas, además de la fuerza neta
- [x] Dibujar el vector de campo en **cada uno de los puntos** elegidos
- [x] Ajustar los márgenes de la gráfica según la posición de las cargas y los puntos, para que nada quede fuera ni demasiado pequeño
- [x] Revisar que todas las gráficas tengan título, ejes con unidades (m) y leyenda
- [x] Gráfica para el modo 1D: cargas sobre el eje x con sus flechas de fuerza

## 3. Archivos del repositorio

- [x] Crear `requirements.txt` con las librerías usadas (`numpy`, `matplotlib`)
- [ ] Crear la carpeta `evidencia/` para las capturas

## 4. Pruebas

- [ ] **Caso 1 (1D):** al menos 2 cargas en el eje x; anotar datos, resultados, sentido de la fuerza y guardar captura
- [ ] **Caso 2 (2D):** al menos 3 cargas; anotar fuerzas individuales con componentes, fuerza neta y guardar captura
- [ ] **Caso 3 (campo):** campo total en al menos 3 puntos; anotar componentes y magnitud y guardar captura
- [ ] Hacer **a mano** al menos un cálculo (por ejemplo, una fuerza del caso 2) y comprobar que coincide con el programa
- [ ] Probar entradas inválidas (texto, cargas repetidas, punto sobre una carga) y guardar una captura de que el programa las rechaza

## 5. Reporte PDF

- [ ] Portada con integrantes, grupo (2CV2) y profesor; objetivo breve
- [ ] Fundamento físico: ley de Coulomb, principio de superposición y campo eléctrico (incluir F = qE)
- [ ] Cómo usar el programa y unidades empleadas
- [ ] Los 3 casos: datos de entrada, resultados, capturas, cálculo manual e interpretación física
- [ ] Análisis: atracción o repulsión, efecto del signo y de la distancia, qué representan la fuerza neta y el campo
- [ ] Limitaciones del modelo de cargas puntuales
- [ ] Conclusiones y referencias
- [ ] Librerías y herramientas de inteligencia artificial usadas, y para qué

## 6. README y entrega

- [x] Actualizar el README: integrantes, menú 1D/2D, varios puntos de campo y un ejemplo de uso actualizado
- [ ] Completar la sección de uso de inteligencia artificial del README
- [ ] Probar el programa desde cero siguiendo solo el README (clonar, instalar, ejecutar)
- [ ] Revisar que el código, las capturas y el reporte correspondan a la misma versión
- [ ] Subir la versión final y compartir el enlace del repositorio con el profesor

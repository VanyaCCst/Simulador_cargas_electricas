import math
import re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.widgets import Button, RadioButtons, TextBox

CONSTANTE_COULOMB = 8.99e9  # k (N*m^2/C^2)


def sentido_en_eje_x(componente):
    """Sentido de una componente sobre el eje x (se usa en el modo 1D)."""
    if componente > 0:
        return "+x"
    elif componente < 0:
        return "-x"
    return "nulo"


SUPERINDICES = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def notacion_cientifica(valor, con_signo=False):
    """Escribe el número como 1.234×10⁻⁶ (solo para mostrarlo; no cambia el cálculo)."""
    if valor == 0:
        return "0"
    mantisa, exponente = f"{valor:{'+' if con_signo else ''}.3e}".split("e")
    return f"{mantisa}×10{str(int(exponente)).translate(SUPERINDICES)}"


SUPERINDICES_A_NORMALES = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
# Acepta "1x10^-6", "-2×10^-6", "3*10**-6", "10^-6", "1·10⁻⁶" (además de 1e-6)
PATRON_POR_DIEZ = re.compile(r"([+-]?)(?:(\d+\.?\d*|\.\d+)[x×X*·])?10(?:\^|\*\*)\(?([+-]?\d+)\)?")


def texto_a_numero(texto):
    """Convierte el texto del usuario a número. Lanza ValueError si no es un número válido."""
    texto = texto.strip().replace(" ", "")
    texto = re.sub(r"10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)",
                   lambda encontrado: "10^" + encontrado.group(1).translate(SUPERINDICES_A_NORMALES), texto)
    por_diez = PATRON_POR_DIEZ.fullmatch(texto)
    if por_diez:
        signo, mantisa, exponente = por_diez.groups()
        texto = f"{signo}{mantisa or '1'}e{exponente}"
    numero = float(texto)
    if math.isnan(numero) or math.isinf(numero):
        raise ValueError
    return numero


CARACTERES_COORDENADA = "0123456789.+-eE"
CARACTERES_CARGA = CARACTERES_COORDENADA + "xX×*^()·"  # para escribir 1x10^-6


class CajaNumerica(TextBox):
    """Cuadro de texto que ignora las teclas que no sirven para escribir un número."""

    def __init__(self, ax, etiqueta, caracteres_permitidos, al_rechazar=None, initial=""):
        super().__init__(ax, etiqueta, initial=initial)
        self.caracteres_permitidos = caracteres_permitidos
        self.al_rechazar = al_rechazar  # función que avisa al usuario

    def _keypress(self, evento):
        if self.capturekeystrokes and evento.key is not None and len(evento.key) == 1 \
                and evento.key not in self.caracteres_permitidos:
            if self.al_rechazar is not None:
                self.al_rechazar(evento.key)
            return  # la tecla no se escribe
        super()._keypress(evento)


class Carga:
    """Carga eléctrica puntual: su valor q (en C) y su posición (x, y) en metros."""

    def __init__(self, valor, x, y):
        self.valor = valor
        self.x = x
        self.y = y

    def distancia_a(self, x, y):
        return math.hypot(x - self.x, y - self.y)

    def color_y_signo(self):
        if self.valor > 0:
            return "red", "+"
        elif self.valor < 0:
            return "blue", "-"
        return "gray", "0"


class PuntoCampo:
    """Punto del plano donde se calcula el campo eléctrico total."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def distancia_a(self, x, y):
        return math.hypot(x - self.x, y - self.y)


class FuerzaIndividual:
    """Fuerza que otra carga ejerce sobre la carga elegida (carga objetivo)."""

    def __init__(self, numero_otra_carga, distancia, magnitud, interaccion, componente_x, componente_y):
        self.numero_otra_carga = numero_otra_carga  # 1 para q1, 2 para q2, ...
        self.distancia = distancia
        self.magnitud = magnitud
        self.interaccion = interaccion              # "Atracción", "Repulsión" o "Nula"
        self.componente_x = componente_x
        self.componente_y = componente_y


class SistemaCargas:
    """Conjunto de cargas y cálculos de Coulomb, superposición y campo eléctrico."""

    def __init__(self):
        self.cargas = []

    def __len__(self):
        return len(self.cargas)

    def __getitem__(self, indice):
        return self.cargas[indice]

    def existe_carga_en(self, x, y, tolerancia=0.0):
        for carga in self.cargas:
            if carga.distancia_a(x, y) <= tolerancia:
                return True
        return False

    def agregar_carga(self, carga):
        if self.existe_carga_en(carga.x, carga.y):
            return False
        self.cargas.append(carga)
        return True

    def eliminar_carga(self, indice):
        del self.cargas[indice]

    def borrar_todas(self):
        self.cargas.clear()

    def indice_carga_cercana(self, x, y, tolerancia):
        """Índice de la carga más cercana a (x, y) dentro de la tolerancia, o None si no hay."""
        indice_mas_cercano, distancia_mas_corta = None, tolerancia
        for indice, carga in enumerate(self.cargas):
            distancia = carga.distancia_a(x, y)
            if distancia <= distancia_mas_corta:
                indice_mas_cercano, distancia_mas_corta = indice, distancia
        return indice_mas_cercano

    def calcular_fuerzas_sobre(self, indice_objetivo):
        """Ley de Coulomb y superposición: fuerzas individuales y fuerza neta sobre la carga objetivo."""
        objetivo = self.cargas[indice_objetivo]
        fuerza_neta_x = 0.0
        fuerza_neta_y = 0.0
        lista_fuerzas = []

        for indice, otra in enumerate(self.cargas):
            if indice == indice_objetivo:
                continue  # una carga no ejerce fuerza sobre sí misma

            diferencia_x = objetivo.x - otra.x
            diferencia_y = objetivo.y - otra.y
            distancia = math.hypot(diferencia_x, diferencia_y)

            magnitud = CONSTANTE_COULOMB * abs(objetivo.valor * otra.valor) / (distancia ** 2)
            fuerza_con_signo = (CONSTANTE_COULOMB * objetivo.valor * otra.valor) / (distancia ** 2)

            fuerza_x = fuerza_con_signo * (diferencia_x / distancia)
            fuerza_y = fuerza_con_signo * (diferencia_y / distancia)

            fuerza_neta_x += fuerza_x
            fuerza_neta_y += fuerza_y

            if objetivo.valor * otra.valor > 0:
                interaccion = "Repulsión"
            elif objetivo.valor * otra.valor < 0:
                interaccion = "Atracción"
            else:
                interaccion = "Nula"

            lista_fuerzas.append(FuerzaIndividual(indice + 1, distancia, magnitud, interaccion, fuerza_x, fuerza_y))

        return lista_fuerzas, fuerza_neta_x, fuerza_neta_y

    def calcular_campo_en(self, x, y, indice_excluido=None):
        """Campo eléctrico total en (x, y). 'indice_excluido' omite una carga (para comprobar F = qE)."""
        campo_x = 0.0
        campo_y = 0.0

        for indice, carga in enumerate(self.cargas):
            if indice == indice_excluido:
                continue
            diferencia_x = x - carga.x
            diferencia_y = y - carga.y
            distancia = math.hypot(diferencia_x, diferencia_y)

            campo_de_la_carga = (CONSTANTE_COULOMB * carga.valor) / (distancia ** 2)
            campo_x += campo_de_la_carga * (diferencia_x / distancia)
            campo_y += campo_de_la_carga * (diferencia_y / distancia)

        return campo_x, campo_y


class SimuladorInteractivo:
    """Ventana donde se agregan cargas y puntos con el mouse y se recalcula todo al instante."""

    MINIMO_CARGAS = {"1D": 2, "2D": 3}
    MINIMO_PUNTOS = 3
    MAXIMO_CARGAS = 6
    MAXIMO_PUNTOS = 5
    MODO_AGREGAR_CARGA = "Agregar carga"
    MODO_AGREGAR_PUNTO = "Agregar punto P"
    COLOR_FUERZA_INDIVIDUAL = "darkorange"
    COLOR_FUERZA_NETA = "green"
    COLOR_CAMPO = "purple"
    COLOR_MAPA_CAMPO = "#b0b0b0"
    # Límites de entrada: evitan desbordes numéricos (inf/nan) y divisiones entre casi 0
    CARGA_MINIMA = 1e-18         # |q| mínimo (C); q = 0 no se acepta
    CARGA_MAXIMA = 1e3           # |q| máximo (C)
    COORDENADA_MAXIMA = 1e6      # |x| y |y| máximos (m)
    SEPARACION_MINIMA = 1e-6     # distancia mínima entre cargas y puntos (m)

    def __init__(self):
        self.sistema = SistemaCargas()
        self.puntos = []
        self.indice_objetivo = None
        self.dimension = "2D"
        self.modo = self.MODO_AGREGAR_CARGA

        self.figura = plt.figure(figsize=(14, 8.2))
        if self.figura.canvas.manager is not None:
            self.figura.canvas.manager.set_window_title("Simulador de cargas eléctricas")

        # Zona de la gráfica (izquierda) y zona del panel de resultados (derecha)
        self.grafica = self.figura.add_axes([0.05, 0.265, 0.55, 0.675])
        self.panel_resultados = self.figura.add_axes([0.62, 0.265, 0.37, 0.675])

        self._crear_controles()
        self._ajustar_vista()
        self.figura.canvas.mpl_connect("button_press_event", self._al_hacer_clic)
        self.figura.canvas.mpl_connect("key_press_event", self._al_presionar_tecla)
        self.redibujar()

    # ---------- Propiedades de apoyo ----------

    @property
    def es_una_dimension(self):
        return self.dimension == "1D"

    @property
    def minimo_cargas(self):
        return self.MINIMO_CARGAS[self.dimension]

    @property
    def se_pueden_calcular_fuerzas(self):
        return len(self.sistema) >= self.minimo_cargas and self.indice_objetivo is not None

    def _ancho_vista(self):
        x_minimo, x_maximo = self.grafica.get_xlim()
        return x_maximo - x_minimo

    # ---------- Controles ----------

    def _crear_controles(self):
        self.figura.text(0.02, 0.178, "Dimensión", fontsize=9, weight="bold")
        self.selector_dimension = RadioButtons(self.figura.add_axes([0.02, 0.03, 0.06, 0.14]),
                                               ("1D", "2D"), active=1)
        self.selector_dimension.on_clicked(self._cambiar_dimension)

        self.figura.text(0.095, 0.178, "¿Qué quieres agregar?", fontsize=9, weight="bold")
        self.selector_modo = RadioButtons(self.figura.add_axes([0.095, 0.03, 0.12, 0.14]),
                                          (self.MODO_AGREGAR_CARGA, self.MODO_AGREGAR_PUNTO))
        self.selector_modo.on_clicked(self._cambiar_modo)

        # Tres filas alineadas: cajas de datos (izquierda) y botones (derecha)
        filas_y = (0.128, 0.079, 0.030)
        alto_fila = 0.040

        self.figura.text(0.235, 0.178, "Datos", fontsize=9, weight="bold")
        self.caja_carga = CajaNumerica(self.figura.add_axes([0.31, filas_y[0], 0.12, alto_fila]),
                                       "Carga q (C) ", CARACTERES_CARGA, self._avisar_tecla_rechazada,
                                       initial="1e-6")
        self.caja_x = CajaNumerica(self.figura.add_axes([0.31, filas_y[1], 0.12, alto_fila]),
                                   "x (m) ", CARACTERES_COORDENADA, self._avisar_tecla_rechazada)
        self.caja_y = CajaNumerica(self.figura.add_axes([0.31, filas_y[2], 0.12, alto_fila]),
                                   "y (m) ", CARACTERES_COORDENADA, self._avisar_tecla_rechazada)
        # Vista previa del valor de q en notación científica, junto al título "Datos"
        self.texto_vista_previa = self.figura.text(0.31, 0.178, "", fontsize=9, color="dimgray")
        self.caja_carga.on_text_change(self._actualizar_vista_previa)
        self._actualizar_vista_previa(self.caja_carga.text)
        # En modo "punto P" este aviso ocupa el lugar del cuadro de q (los puntos no llevan carga)
        self.texto_sin_carga = self.figura.text(0.31 + 0.06, filas_y[0] + alto_fila / 2,
                                                "(los puntos P no llevan carga)", fontsize=9,
                                                style="italic", color="gray", ha="center", va="center",
                                                visible=False)

        self.figura.text(0.45, 0.178, "Acciones", fontsize=9, weight="bold")
        self.boton_aplicar = Button(self.figura.add_axes([0.45, filas_y[0], 0.15, alto_fila]),
                                    "Agregar carga en (x, y)")
        self.boton_aplicar.on_clicked(self._al_pulsar_aplicar)
        self.boton_ajustar_vista = Button(self.figura.add_axes([0.45, filas_y[1], 0.15, alto_fila]),
                                          "Ajustar vista")
        self.boton_ajustar_vista.on_clicked(self._al_pulsar_ajustar_vista)
        self.boton_borrar_todo = Button(self.figura.add_axes([0.45, filas_y[2], 0.15, alto_fila]),
                                        "Borrar todo")
        self.boton_borrar_todo.on_clicked(self._al_pulsar_borrar_todo)

        self.texto_mensaje = self.figura.text(0.63, 0.09, "", fontsize=10, color="darkgreen", wrap=True)
        self._actualizar_controles()

    @staticmethod
    def _mostrar_caja(caja, visible):
        """Muestra u oculta un cuadro de texto; si está oculto no recibe clics ni teclas."""
        if not visible:
            caja.stop_typing()
        caja.ax.set_visible(visible)
        caja.set_active(visible)

    def _actualizar_controles(self):
        """Ajusta cuadros y botón según lo que se va a agregar (carga o punto P) y la dimensión."""
        agregando_carga = self.modo == self.MODO_AGREGAR_CARGA
        self._mostrar_caja(self.caja_carga, agregando_carga)
        self.texto_vista_previa.set_visible(agregando_carga)
        self.texto_sin_carga.set_visible(not agregando_carga)
        self._mostrar_caja(self.caja_y, not self.es_una_dimension)  # en 1D no se pide y
        posicion = "(x)" if self.es_una_dimension else "(x, y)"
        que_se_agrega = "carga" if agregando_carga else "punto P"
        self.boton_aplicar.label.set_text(f"Agregar {que_se_agrega} en {posicion}")

    @staticmethod
    def _convertir_a_numero(texto):
        """Convierte el texto a número; rechaza texto no numérico, nan e infinito."""
        return texto_a_numero(texto)

    def _avisar_tecla_rechazada(self, tecla):
        self._mostrar_mensaje(f"'{tecla}' no se acepta: escribe solo números (ej. 1.5, -2, 1e-6).",
                              es_error=True)
        self.figura.canvas.draw_idle()

    def _actualizar_vista_previa(self, texto):
        """Muestra cómo se leyó el valor de q mientras el usuario escribe."""
        if not texto.strip():
            self.texto_vista_previa.set_text("")
        else:
            try:
                valor = self._convertir_a_numero(texto)
                self.texto_vista_previa.set_text(f"q = {notacion_cientifica(valor, con_signo=True)} C")
                self.texto_vista_previa.set_color("dimgray")
            except ValueError:
                self.texto_vista_previa.set_text("q no es un número válido")
                self.texto_vista_previa.set_color("darkred")
        self.figura.canvas.draw_idle()

    def _cajas_en_orden(self):
        """Cajas en el orden en que se recorren con Enter (sin q al agregar puntos; sin y en 1D)."""
        cajas = [self.caja_carga] if self.modo == self.MODO_AGREGAR_CARGA else []
        return cajas + [self.caja_x] + ([] if self.es_una_dimension else [self.caja_y])

    def _escribir_en(self, caja):
        """Pasa el cursor a la caja indicada, al final de su texto."""
        for otra in self._cajas_en_orden():
            if otra is not caja:
                otra.stop_typing()
        if not caja.capturekeystrokes:
            caja.begin_typing()
        caja.cursor_index = len(caja.text)
        caja._rendercursor()

    def _al_presionar_tecla(self, evento):
        """Enter (o Tab) pasa a la siguiente caja; Enter en la última agrega la carga o el punto."""
        if evento.key not in ("enter", "return", "tab"):
            return
        cajas = self._cajas_en_orden()
        caja_activa = next((caja for caja in cajas if caja.capturekeystrokes), None)
        if caja_activa is None:
            return
        posicion = cajas.index(caja_activa)
        if posicion < len(cajas) - 1:
            self._escribir_en(cajas[posicion + 1])
            return
        if evento.key == "tab":
            self._escribir_en(cajas[0])
            return

        elementos_antes = len(self.sistema) + len(self.puntos)
        caja_activa.stop_typing()
        self._al_pulsar_aplicar(None)
        if len(self.sistema) + len(self.puntos) > elementos_antes:
            # Se agregó: se limpian x e y para escribir la siguiente
            self.caja_x.set_val("")
            self.caja_y.set_val("")
            self._escribir_en(self.caja_carga if self.modo == self.MODO_AGREGAR_CARGA else self.caja_x)
        else:
            self._escribir_en(caja_activa)  # hubo un error: se queda en la caja para corregir

    def _mostrar_mensaje(self, texto, es_error=False):
        self.texto_mensaje.set_text(texto)
        self.texto_mensaje.set_color("darkred" if es_error else "darkgreen")

    # ---------- Acciones del usuario ----------

    def _cambiar_dimension(self, dimension_elegida):
        if dimension_elegida == self.dimension:
            return
        hay_algo_fuera_del_eje = (any(carga.y != 0 for carga in self.sistema)
                                  or any(punto.y != 0 for punto in self.puntos))
        if dimension_elegida == "1D" and hay_algo_fuera_del_eje:
            self._borrar_cargas_y_puntos()
            self._mostrar_mensaje("Modo 1D: se borraron las cargas y puntos fuera del eje x.")
        else:
            self._mostrar_mensaje(f"Modo {dimension_elegida}")
        self.dimension = dimension_elegida
        self._actualizar_controles()
        self._ajustar_vista()
        self.redibujar()

    def _cambiar_modo(self, modo_elegido):
        self.modo = modo_elegido
        self._actualizar_controles()
        if modo_elegido == self.MODO_AGREGAR_CARGA:
            self._mostrar_mensaje("Ahora agregas CARGAS: escribe q y da clic en el plano (o escribe x, y).")
        else:
            self._mostrar_mensaje("Ahora agregas PUNTOS P (donde se mide el campo): da clic en el plano "
                                  "(o escribe x, y).")
        self.redibujar()

    def _al_hacer_clic(self, evento):
        if evento.inaxes is not self.grafica or evento.xdata is None:
            return
        barra_herramientas = getattr(self.figura.canvas, "toolbar", None)
        if barra_herramientas is not None and barra_herramientas.mode != "":
            return  # el usuario está usando zoom o desplazamiento

        x = evento.xdata
        y = 0.0 if self.es_una_dimension else evento.ydata
        tolerancia = 0.03 * self._ancho_vista()
        indice_carga = self.sistema.indice_carga_cercana(x, y, tolerancia)
        indice_punto = self._indice_punto_cercano(x, y, tolerancia)

        boton_izquierdo, boton_derecho = 1, 3
        if evento.button == boton_derecho:
            if indice_carga is not None:
                self._eliminar_carga(indice_carga)
            elif indice_punto is not None:
                del self.puntos[indice_punto]
                self._mostrar_mensaje(f"Punto P{indice_punto + 1} eliminado (los demás se renumeran).")
        elif evento.button == boton_izquierdo:
            if indice_carga is not None:
                self.indice_objetivo = indice_carga
                self._mostrar_mensaje(f"Carga objetivo: q{indice_carga + 1}")
            elif indice_punto is not None:
                self._mostrar_mensaje("Ahí ya hay un punto P.", es_error=True)
            else:
                # Redondea según el zoom: con una vista de 10 m, a 0.1 m (el + 0.0 evita "-0")
                decimales = max(0, -math.floor(math.log10(self._ancho_vista() / 100)))
                self._agregar_en_posicion(round(x, decimales) + 0.0, round(y, decimales) + 0.0)
        self.redibujar()

    def _al_pulsar_aplicar(self, _evento):
        """Agrega una carga o un punto en las coordenadas escritas en las cajas x e y."""
        try:
            x = self._convertir_a_numero(self.caja_x.text)
        except ValueError:
            self._mostrar_mensaje("La coordenada x debe ser un número (ej. 3 o -1.5).", es_error=True)
            self.figura.canvas.draw_idle()
            return
        if self.es_una_dimension:
            y = 0.0  # en 1D todo está sobre el eje x
        else:
            try:
                y = self._convertir_a_numero(self.caja_y.text)
            except ValueError:
                self._mostrar_mensaje("La coordenada y debe ser un número (ej. 0 o 2.5).", es_error=True)
                self.figura.canvas.draw_idle()
                return
        self._agregar_en_posicion(x, y)
        if not self._esta_en_vista(x, y):
            self._ajustar_vista()
        self.redibujar()

    def _agregar_en_posicion(self, x, y):
        if self.modo == self.MODO_AGREGAR_CARGA:
            self._agregar_carga(x, y)
        else:
            self._agregar_punto(x, y)

    def _agregar_carga(self, x, y):
        if len(self.sistema) >= self.MAXIMO_CARGAS:
            self._mostrar_mensaje(f"Máximo {self.MAXIMO_CARGAS} cargas.", es_error=True)
            return
        try:
            valor = self._convertir_a_numero(self.caja_carga.text)
        except ValueError:
            self._mostrar_mensaje("El valor de q debe ser un número (ej. 1e-6, -2e-6 o 1x10^-6).", es_error=True)
            return
        if not self.CARGA_MINIMA <= abs(valor) <= self.CARGA_MAXIMA:
            self._mostrar_mensaje(f"|q| debe estar entre {self.CARGA_MINIMA:g} C y {self.CARGA_MAXIMA:g} C "
                                  f"(y no ser 0).", es_error=True)
            return
        if not self._posicion_valida(x, y):
            return
        if self._esta_muy_cerca(x, y, self.puntos):
            self._mostrar_mensaje("Ahí hay un punto P: el campo no se puede calcular sobre una carga.",
                                  es_error=True)
            return
        if self._esta_muy_cerca(x, y, self.sistema) or not self.sistema.agregar_carga(Carga(valor, x, y)):
            self._mostrar_mensaje("Ya hay una carga ahí (deben estar separadas al menos 1 µm).", es_error=True)
            return
        if self.indice_objetivo is None:
            self.indice_objetivo = 0
        self._mostrar_mensaje(f"Carga q{len(self.sistema)} agregada en {self._formatear_posicion(x, y)} m")

    def _agregar_punto(self, x, y):
        if len(self.puntos) >= self.MAXIMO_PUNTOS:
            self._mostrar_mensaje(f"Máximo {self.MAXIMO_PUNTOS} puntos P.", es_error=True)
            return
        if not self._posicion_valida(x, y):
            return
        if self._esta_muy_cerca(x, y, self.sistema):
            self._mostrar_mensaje("El punto P no puede estar encima de una carga (mínimo 1 µm).", es_error=True)
            return
        if self._esta_muy_cerca(x, y, self.puntos):
            self._mostrar_mensaje("Ya hay un punto P en esas coordenadas.", es_error=True)
            return
        self.puntos.append(PuntoCampo(x, y))
        self._mostrar_mensaje(f"Punto P{len(self.puntos)} en {self._formatear_posicion(x, y)} m")

    def _eliminar_carga(self, indice):
        self.sistema.eliminar_carga(indice)
        if len(self.sistema) == 0:
            self.indice_objetivo = None
        elif indice == self.indice_objetivo:
            self.indice_objetivo = 0
        elif indice < self.indice_objetivo:
            self.indice_objetivo -= 1
        self._mostrar_mensaje(f"Carga q{indice + 1} eliminada (las demás se renumeran).")

    def _borrar_cargas_y_puntos(self):
        self.sistema.borrar_todas()
        self.puntos.clear()
        self.indice_objetivo = None

    def _al_pulsar_borrar_todo(self, _evento):
        self._borrar_cargas_y_puntos()
        self._mostrar_mensaje("Se borraron todas las cargas y puntos.")
        self._ajustar_vista()
        self.redibujar()

    def _al_pulsar_ajustar_vista(self, _evento):
        self._ajustar_vista()
        self.redibujar()

    # ---------- Utilidades ----------

    def _posicion_valida(self, x, y):
        if abs(x) > self.COORDENADA_MAXIMA or abs(y) > self.COORDENADA_MAXIMA:
            self._mostrar_mensaje(f"Las coordenadas deben estar entre -{self.COORDENADA_MAXIMA:g} y "
                                  f"{self.COORDENADA_MAXIMA:g} m.", es_error=True)
            return False
        return True

    def _esta_muy_cerca(self, x, y, elementos):
        """True si (x, y) queda a menos de SEPARACION_MINIMA de alguna carga o punto de la lista."""
        return any(elemento.distancia_a(x, y) < self.SEPARACION_MINIMA for elemento in elementos)

    def _indice_punto_cercano(self, x, y, tolerancia):
        for indice, punto in enumerate(self.puntos):
            if punto.distancia_a(x, y) <= tolerancia:
                return indice
        return None

    @staticmethod
    def _formatear_distancia(distancia):
        """3 decimales; notación científica si es muy grande (para que quepa en la tabla)."""
        return f"{distancia:.3f}" if distancia < 1e5 else notacion_cientifica(distancia)

    def _formatear_posicion(self, x, y):
        return f"({x:g})" if self.es_una_dimension else f"({x:g}, {y:g})"

    def _esta_en_vista(self, x, y):
        (x_minimo, x_maximo), (y_minimo, y_maximo) = self.grafica.get_xlim(), self.grafica.get_ylim()
        return x_minimo <= x <= x_maximo and (self.es_una_dimension or y_minimo <= y <= y_maximo)

    def _ajustar_vista(self):
        """Encuadra todas las cargas y puntos con un margen."""
        todas_las_x = [carga.x for carga in self.sistema] + [punto.x for punto in self.puntos]
        todas_las_y = [carga.y for carga in self.sistema] + [punto.y for punto in self.puntos]
        if not todas_las_x:
            todas_las_x, todas_las_y = [-4.0, 4.0], [-4.0, 4.0]

        if self.es_una_dimension:
            margen = max(1.5, 0.25 * (max(todas_las_x) - min(todas_las_x)))
            self.grafica.set_xlim(min(todas_las_x) - margen, max(todas_las_x) + margen)
            self.grafica.set_ylim(-1, 1)
        else:
            lado = max(max(todas_las_x) - min(todas_las_x), max(todas_las_y) - min(todas_las_y))
            margen = max(1.5, 0.25 * lado)
            centro_x = (max(todas_las_x) + min(todas_las_x)) / 2
            centro_y = (max(todas_las_y) + min(todas_las_y)) / 2
            medio_lado = lado / 2 + margen
            self.grafica.set_xlim(centro_x - medio_lado, centro_x + medio_lado)
            self.grafica.set_ylim(centro_y - medio_lado, centro_y + medio_lado)

    # ---------- Dibujo ----------

    def redibujar(self):
        """Vuelve a dibujar la gráfica y el panel de resultados con los datos actuales."""
        limites_x, limites_y = self.grafica.get_xlim(), self.grafica.get_ylim()
        self.grafica.clear()
        self.grafica.set_xlim(limites_x)
        if self.es_una_dimension:
            self.grafica.set_ylim(-1, 1)
            self.grafica.set_aspect("auto")
            self.grafica.set_yticks([])
            self.grafica.axhline(0, color="black", linewidth=1.2, zorder=0)
            titulo = "Simulador de cargas eléctricas — 1D (eje x)"
        else:
            self.grafica.set_ylim(limites_y)
            self.grafica.set_aspect("equal", adjustable="box")
            self.grafica.axhline(0, color="#cccccc", linewidth=0.8, zorder=0)
            self.grafica.axvline(0, color="#cccccc", linewidth=0.8, zorder=0)
            self.grafica.set_ylabel("Y (m)")
            titulo = "Simulador de cargas eléctricas — 2D"
        agregando_carga = self.modo == self.MODO_AGREGAR_CARGA
        self.grafica.set_title(titulo, pad=22)
        self.grafica.text(0.49, 1.015, "Clic izquierdo: agregar " + ("CARGA" if agregando_carga else "PUNTO P"),
                          transform=self.grafica.transAxes, ha="right", va="bottom", fontsize=9,
                          weight="bold", color="firebrick" if agregando_carga else self.COLOR_CAMPO)
        self.grafica.text(0.51, 1.015, "Clic derecho sobre una carga o punto: eliminar",
                          transform=self.grafica.transAxes, ha="left", va="bottom", fontsize=9, color="dimgray")
        self.grafica.set_xlabel("X (m)")
        self.grafica.grid(True, color="#eeeeee")

        if len(self.sistema) > 0:
            self._dibujar_mapa_campo()
        self._dibujar_cargas()
        if self.se_pueden_calcular_fuerzas:
            self._dibujar_fuerzas()
        self._dibujar_puntos()
        self._escribir_resultados()
        self.figura.canvas.draw_idle()

    def _dibujar_flecha(self, x_inicio, y_inicio, componente_x, componente_y, largo, color, grosor):
        """Flecha desde (x_inicio, y_inicio) en la dirección del vector, con el largo indicado."""
        magnitud = math.hypot(componente_x, componente_y)
        if magnitud == 0:
            return
        largo = max(largo, 0.015 * self._ancho_vista())  # que siempre se vea la punta
        x_final = x_inicio + componente_x / magnitud * largo
        y_final = y_inicio + componente_y / magnitud * largo
        self.grafica.annotate("", xy=(x_final, y_final), xytext=(x_inicio, y_inicio),
                              arrowprops=dict(arrowstyle="-|>", color=color, linewidth=grosor,
                                              mutation_scale=10 + 4 * grosor),
                              zorder=6)

    def _dibujar_mapa_campo(self):
        """Flechas grises de igual tamaño: solo indican la dirección del campo en una malla de puntos."""
        (x_minimo, x_maximo), (y_minimo, y_maximo) = self.grafica.get_xlim(), self.grafica.get_ylim()
        ancho = x_maximo - x_minimo
        tolerancia = max(0.025 * ancho, self.SEPARACION_MINIMA)

        if self.es_una_dimension:
            malla_x = np.linspace(x_minimo, x_maximo, 30)
            malla_y = np.zeros_like(malla_x)
        else:
            malla_x, malla_y = np.meshgrid(np.linspace(x_minimo, x_maximo, 18),
                                           np.linspace(y_minimo, y_maximo, 18))
        direccion_x = np.zeros_like(malla_x)
        direccion_y = np.zeros_like(malla_y)

        for posicion in np.ndindex(malla_x.shape):
            x_malla, y_malla = malla_x[posicion], malla_y[posicion]
            if self.sistema.existe_carga_en(x_malla, y_malla, tolerancia):
                continue
            try:
                campo_x, campo_y = self.sistema.calcular_campo_en(x_malla, y_malla)
            except (OverflowError, ZeroDivisionError):
                continue  # vista con zoom extremo: se omite esa flecha del mapa
            magnitud_campo = math.hypot(campo_x, campo_y)
            if magnitud_campo > 0:
                direccion_x[posicion] = campo_x / magnitud_campo
                direccion_y[posicion] = campo_y / magnitud_campo

        largo = 0.6 * ancho / (malla_x.shape[-1] - 1)
        self.grafica.quiver(malla_x, malla_y, direccion_x * largo, direccion_y * largo,
                            color=self.COLOR_MAPA_CAMPO, angles="xy", scale_units="xy", scale=1,
                            width=0.004, zorder=1)

    def _dibujar_cargas(self):
        for indice, carga in enumerate(self.sistema):
            color_carga, signo = carga.color_y_signo()
            if indice == self.indice_objetivo and self.se_pueden_calcular_fuerzas:
                self.grafica.plot(carga.x, carga.y, "o", markersize=26, markerfacecolor="none",
                                  markeredgecolor="gold", markeredgewidth=3, zorder=3)
            self.grafica.plot(carga.x, carga.y, "o", markersize=18, color=color_carga,
                              markeredgecolor="black", markeredgewidth=1.5, zorder=4)
            # annotate (no text) para que no se dibuje si la carga queda fuera de la vista
            self.grafica.annotate(signo, (carga.x, carga.y), ha="center", va="center", color="white",
                                  fontsize=11, weight="bold", zorder=5)
            desplazamiento_etiqueta = -22 if self.es_una_dimension else 14
            self.grafica.annotate(f"q{indice + 1}", (carga.x, carga.y), xytext=(0, desplazamiento_etiqueta),
                                  textcoords="offset points", ha="center", va="center", fontsize=9, zorder=5)

    def _dibujar_fuerzas(self):
        """Fuerzas individuales (naranja) y fuerza neta (verde), con largo proporcional a |F|."""
        fuerzas, fuerza_neta_x, fuerza_neta_y = self.sistema.calcular_fuerzas_sobre(self.indice_objetivo)
        objetivo = self.sistema[self.indice_objetivo]
        magnitud_neta = math.hypot(fuerza_neta_x, fuerza_neta_y)
        fuerza_mayor = max([fuerza.magnitud for fuerza in fuerzas] + [magnitud_neta])
        if fuerza_mayor == 0:
            return
        largo_maximo = 0.2 * self._ancho_vista()

        for numero, fuerza in enumerate(fuerzas):
            # En 1D las fuerzas individuales se apilan arriba del eje para que no se encimen
            y_inicio = 0.3 + 0.15 * numero if self.es_una_dimension else objetivo.y
            largo = largo_maximo * fuerza.magnitud / fuerza_mayor
            self._dibujar_flecha(objetivo.x, y_inicio, fuerza.componente_x, fuerza.componente_y, largo,
                                 self.COLOR_FUERZA_INDIVIDUAL, 2)
            if fuerza.magnitud > 0:
                punta = (objetivo.x + fuerza.componente_x / fuerza.magnitud * largo,
                         y_inicio + fuerza.componente_y / fuerza.magnitud * largo)
                self.grafica.annotate(f"F{fuerza.numero_otra_carga}", punta, xytext=(4, 4),
                                      textcoords="offset points", color=self.COLOR_FUERZA_INDIVIDUAL,
                                      fontsize=8, zorder=7)
            if self.es_una_dimension:
                self.grafica.plot([objetivo.x, objetivo.x], [0, y_inicio], ":",
                                  color=self.COLOR_FUERZA_INDIVIDUAL, linewidth=1)

        self._dibujar_flecha(objetivo.x, objetivo.y, fuerza_neta_x, fuerza_neta_y,
                             largo_maximo * magnitud_neta / fuerza_mayor, self.COLOR_FUERZA_NETA, 3.5)

    def _dibujar_puntos(self):
        """Puntos P con el vector de campo total, de largo proporcional a |E|."""
        if not self.puntos:
            return
        campos = [self.sistema.calcular_campo_en(punto.x, punto.y) for punto in self.puntos]
        campo_mayor = max(math.hypot(campo_x, campo_y) for campo_x, campo_y in campos)
        largo_maximo = 0.15 * self._ancho_vista()

        for indice, (punto, (campo_x, campo_y)) in enumerate(zip(self.puntos, campos)):
            self.grafica.plot(punto.x, punto.y, "x", markersize=11, markeredgewidth=3,
                              color=self.COLOR_CAMPO, zorder=5)
            self.grafica.annotate(f"P{indice + 1}", (punto.x, punto.y), xytext=(0, -16),
                                  textcoords="offset points", ha="center", va="center", fontsize=9,
                                  color=self.COLOR_CAMPO, zorder=5)
            if campo_mayor > 0:
                largo = largo_maximo * math.hypot(campo_x, campo_y) / campo_mayor
                # En 1D el vector de campo se dibuja bajo el eje para que no lo tapen las cargas
                y_inicio = -0.35 - 0.15 * (indice % 3) if self.es_una_dimension else punto.y
                if self.es_una_dimension:
                    self.grafica.plot([punto.x, punto.x], [0, y_inicio], ":", color=self.COLOR_CAMPO, linewidth=1)
                self._dibujar_flecha(punto.x, y_inicio, campo_x, campo_y, largo, self.COLOR_CAMPO, 2.5)

    def _escribir_resultados(self):
        self.panel_resultados.clear()
        self.panel_resultados.axis("off")
        self.panel_resultados.text(0, 1, self._texto_resultados(), va="top", ha="left", family="monospace",
                                   fontsize=8.5, transform=self.panel_resultados.transAxes)
        simbolos_leyenda = [
            Line2D([], [], marker="o", linestyle="", markerfacecolor="red", markeredgecolor="black",
                   markersize=9, label="Carga positiva"),
            Line2D([], [], marker="o", linestyle="", markerfacecolor="blue", markeredgecolor="black",
                   markersize=9, label="Carga negativa"),
            Line2D([], [], marker="o", linestyle="", markerfacecolor="none", markeredgecolor="gold",
                   markeredgewidth=3, markersize=12, label="Carga objetivo"),
            Line2D([], [], color=self.COLOR_FUERZA_INDIVIDUAL, linewidth=2, label="Fuerzas individuales"),
            Line2D([], [], color=self.COLOR_FUERZA_NETA, linewidth=3.5, label="Fuerza neta"),
            Line2D([], [], color=self.COLOR_CAMPO, linewidth=2.5, marker="x", label="Punto P y campo E"),
            Line2D([], [], color=self.COLOR_MAPA_CAMPO, linewidth=2, label="Dirección del campo E"),
        ]
        self.panel_resultados.legend(handles=simbolos_leyenda, loc="lower left", ncol=2, fontsize=8,
                                     title="Largo de flecha ∝ magnitud (fuerzas y campo en escalas distintas)",
                                     title_fontsize=7.5, frameon=True)

    def _texto_resultados(self):
        lineas = []
        faltan_cargas = self.minimo_cargas - len(self.sistema)
        faltan_puntos = self.MINIMO_PUNTOS - len(self.puntos)

        if faltan_cargas > 0 or faltan_puntos > 0:
            lineas += [
                "CÓMO USAR",
                " • Escribe q (C) (ej. 1e-6 o 1x10^-6) y da clic izquierdo",
                "   en el plano para agregar una carga.",
                " • O escribe x, y y pulsa Enter (Enter pasa de caja en caja).",
                " • Clic sobre una carga: carga objetivo. Clic derecho: borrar.",
                " • Elige 'Agregar punto P' para los puntos de campo.",
            ]
            if faltan_cargas > 0:
                lineas.append(f" ► Faltan {faltan_cargas} carga(s) (mínimo {self.minimo_cargas} en {self.dimension}).")
            if faltan_puntos > 0:
                lineas.append(f" ► Faltan {faltan_puntos} punto(s) P (mínimo {self.MINIMO_PUNTOS}).")
            lineas.append("")

        if len(self.sistema) > 0:
            lineas.append("CARGAS")
            for indice, carga in enumerate(self.sistema):
                lineas.append(f" q{indice + 1} = {notacion_cientifica(carga.valor, con_signo=True)} C   en {self._formatear_posicion(carga.x, carga.y)} m")
            lineas.append("")

        if self.se_pueden_calcular_fuerzas:
            lineas += self._lineas_fuerzas()
        if self.puntos and len(self.sistema) > 0:
            lineas += self._lineas_campo()
        return "\n".join(lineas)

    def _lineas_fuerzas(self):
        fuerzas, fuerza_neta_x, fuerza_neta_y = self.sistema.calcular_fuerzas_sobre(self.indice_objetivo)
        objetivo = self.sistema[self.indice_objetivo]
        magnitud_neta = math.hypot(fuerza_neta_x, fuerza_neta_y)
        nombre = f"q{self.indice_objetivo + 1}"
        # Comprobación F = qE: campo de las demás cargas en la posición de la carga objetivo
        campo_x, campo_y = self.sistema.calcular_campo_en(objetivo.x, objetivo.y,
                                                          indice_excluido=self.indice_objetivo)
        cientifica = notacion_cientifica

        lineas = [f"FUERZAS SOBRE {nombre} (N)"]
        if self.es_una_dimension:
            lineas.append(" De   r (m)     |F|          Sentido  Tipo")
            for fuerza in fuerzas:
                lineas.append(f" q{fuerza.numero_otra_carga:<4}{self._formatear_distancia(fuerza.distancia):<10}"
                              f"{cientifica(fuerza.magnitud):<13}{sentido_en_eje_x(fuerza.componente_x):<9}"
                              f"{fuerza.interaccion}")
            lineas.append(f" Neta {'':10}{cientifica(magnitud_neta):<13}{sentido_en_eje_x(fuerza_neta_x)}")
            lineas.append(f" Comprobación: {nombre}·E = {cientifica(objetivo.valor * campo_x, True)} N  (F = qE)")
        else:
            angulo_neta = math.degrees(math.atan2(fuerza_neta_y, fuerza_neta_x))
            lineas.append(" De   r (m)     Fx           Fy           |F|         Tipo")
            for fuerza in fuerzas:
                lineas.append(f" q{fuerza.numero_otra_carga:<4}{self._formatear_distancia(fuerza.distancia):<10}"
                              f"{cientifica(fuerza.componente_x, True):<13}{cientifica(fuerza.componente_y, True):<13}"
                              f"{cientifica(fuerza.magnitud):<12}{fuerza.interaccion}")
            lineas.append(f" Neta {'':10}{cientifica(fuerza_neta_x, True):<13}{cientifica(fuerza_neta_y, True):<13}"
                          f"{cientifica(magnitud_neta):<12}θ = {angulo_neta:.2f}°")
            lineas.append(f" Comprobación: {nombre}·E = ({cientifica(objetivo.valor * campo_x, True)}, "
                          f"{cientifica(objetivo.valor * campo_y, True)}) N  (F = qE)")
        lineas.append("")
        return lineas

    def _lineas_campo(self):
        lineas = ["CAMPO ELÉCTRICO TOTAL (N/C)"]
        if self.es_una_dimension:
            lineas.append(" Punto        Ex           |E|          Sentido")
        else:
            lineas.append(" Punto         Ex           Ey           |E|         θ")
        for indice, punto in enumerate(self.puntos):
            campo_x, campo_y = self.sistema.calcular_campo_en(punto.x, punto.y)
            magnitud_campo = math.hypot(campo_x, campo_y)
            nombre = f"P{indice + 1}{self._formatear_posicion(punto.x, punto.y)}"
            if self.es_una_dimension:
                lineas.append(f" {nombre:<13}{notacion_cientifica(campo_x, True):<13}"
                              f"{notacion_cientifica(magnitud_campo):<13}{sentido_en_eje_x(campo_x)}")
            else:
                angulo_campo = math.degrees(math.atan2(campo_y, campo_x))
                lineas.append(f" {nombre:<14}{notacion_cientifica(campo_x, True):<13}"
                              f"{notacion_cientifica(campo_y, True):<13}"
                              f"{notacion_cientifica(magnitud_campo):<12}{angulo_campo:.1f}°")
        return lineas

    def abrir_ventana(self):
        plt.show()


if __name__ == "__main__":
    SimuladorInteractivo().abrir_ventana()

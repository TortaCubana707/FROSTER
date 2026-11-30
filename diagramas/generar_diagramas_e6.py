"""Diagramas del Manual Técnico (E6) de FROSTER en Excalidraw.

    python3 generar_diagramas_e6.py    -> escribe los .excalidraw junto a este archivo

Mismo estilo que generar_diagramas.py (conexiones de la E1). Se renderizan a PNG con la
skill excalidraw-diagram:
    cd ~/.claude/skills/excalidraw-diagram/references && uv run python render_excalidraw.py <archivo>

Contenido tomado del firmware de este repositorio y de los entregables E3 (app Android) y
E4 (tablero React) del 21 nov 2026.
"""
from generar_diagramas import (Lienzo, leyenda, TITULO, CUERPO, OSCURO, ROJO, NEGRO, AZUL,
                               NARANJA, BASE, ENTRADA, SALIDA, FUENTE, REDUCTOR, MOSFET, CELDA,
                               OPCIONAL)

NUBE = ("#fef9c3", "#a16207")
APP = ("#e0e7ff", "#4338ca")
WEB = ("#cffafe", "#0e7490")
LOCAL = ("#fce7f3", "#be185d")
INICIO = ("#d1fae5", "#065f46")
DECISION = ("#fff7ed", "#c2410c")
MORADO = "#7c3aed"


class Diagrama(Lienzo):
    def nodo(self, x, y, w, h, texto, colores, size=17, dashed=False):
        """Caja con texto centrado. Devuelve los puntos medios de sus lados."""
        self.caja(x, y, w, h, colores, dashed=dashed)
        lineas = texto.count("\n") + 1
        self.texto(x + w / 2, y + (h - lineas * size * 1.25) / 2, texto, size, OSCURO, "center")
        return {"arriba": (x + w / 2, y), "abajo": (x + w / 2, y + h),
                "izq": (x, y + h / 2), "der": (x + w, y + h / 2)}

    def decision(self, cx, cy, w, h, texto, size=15):
        e = self._base("diamond", cx - w / 2, cy - h / 2, w, h, DECISION[1], DECISION[0])
        self.el.append(e)
        lineas = texto.count("\n") + 1
        self.texto(cx, cy - lineas * size * 0.62, texto, size, OSCURO, "center")
        return {"arriba": (cx, cy - h / 2), "abajo": (cx, cy + h / 2),
                "izq": (cx - w / 2, cy), "der": (cx + w / 2, cy)}

    def flecha(self, pts, color=OSCURO, etiqueta=None, sw=2, dashed=False, en=None, doble=False):
        self.linea(pts, color, sw=sw, dashed=dashed)
        e = self.el[-1]
        e["type"] = "arrow"
        e["endArrowhead"] = "arrow"
        if doble:
            e["startArrowhead"] = "arrow"
        if etiqueta:
            (x0, y0), (x1, y1) = pts[0], pts[1]
            ex, ey = en if en else ((x0 + x1) / 2 + 8, (y0 + y1) / 2 - 22)
            self.texto(ex, ey, etiqueta, 13, color)

    def titulo(self, texto, sub):
        self.texto(40, 24, texto, 32, TITULO)
        self.texto(40, 68, sub, 17, CUERPO)


# =============================================================================
#  1 · ESQUEMÁTICO ELÉCTRICO
# =============================================================================
def esquematico():
    c = Diagrama()
    c.titulo("FROSTER · Esquemático eléctrico",
             "Tres dominios de energía: 120 V CA, 12 V CC de potencia y 5 V / 3.3 V de control. "
             "El ESP32 solo manda señales.")
    leyenda(c, 40, 104, [(MORADO, "120 V CA", "linea"), (ROJO, "+12 V", "linea"),
                         (NARANJA, "salida del reductor (5 V, 3 A)", "linea"),
                         (NEGRO, "tierra", "linea"), (AZUL, "señal / PWM", "linea")])

    # ---- 120 V
    toma = c.nodo(40, 190, 200, 80, "Toma 120 V CA\nfase · neutro · tierra", FUENTE, 16)
    foco = c.nodo(40, 360, 200, 100, "Foco incandescente\n(carga de prueba)\napagador propio", CELDA, 15)
    c.linea([toma["abajo"], foco["arriba"]], MORADO, sw=3)
    c.texto(150, 300, "sin conexión\ncon el ESP32", 13, CUERPO)
    fuente = c.nodo(330, 190, 230, 120, "Fuente 12 V · 5 A\n60 W\nV+1/V−1 · V+2/V−2", FUENTE, 16)
    c.linea([toma["der"], fuente["izq"]], MORADO, sw=3)

    # ---- rama de celdas
    for i, (y, letra, gpio) in enumerate(((150, "A", 25), (330, "B", 26))):
        m = c.nodo(660, y, 190, 90, f"D4184 #{i + 1}\nMOSFET + opto", MOSFET, 16)
        r = c.nodo(930, y, 190, 90, f"XL4016 #{i + 1}\nCV 5 V · CC 3 A", REDUCTOR, 16)
        t = c.nodo(1200, y, 190, 90, f"Celda Peltier {letra}\nTEC1-12710", CELDA, 16)
        c.linea([fuente["der"], (610, fuente["der"][1]), (610, y + 30), (660, y + 30)], ROJO, sw=3)
        c.linea([(850, y + 30), (930, y + 30)], ROJO, sw=3)
        c.texto(858, y + 6, "IN−", 12, NEGRO)
        c.linea([(1120, y + 45), (1200, y + 45)], NARANJA, sw=4)
        c.linea([(755, y + 90), (755, y + 120), (1620, y + 120)], AZUL, sw=2, dashed=True)
        c.texto(1460, y + 96, f"PWM ← GPIO {gpio}", 14, AZUL)

    # ---- bomba y ventiladores
    m3 = c.nodo(660, 520, 190, 90, "D4184 #3\nPWM 1 kHz", MOSFET, 16)
    c.linea([(560, 290), (590, 290), (590, 565), (660, 565)], ROJO, sw=3)
    c.texto(598, 420, "V+2 / V−2", 13, ROJO)
    b = c.nodo(930, 470, 190, 80, "Bomba de diafragma\n12 V · 0.5 A\n+ diodo 1N4007", SALIDA, 14)
    v = c.nodo(930, 580, 190, 80, "3 ventiladores 12 V\n(en paralelo)", SALIDA, 15)
    c.linea([(850, 565), (890, 565), (890, 510), (930, 510)], ROJO, sw=3)
    c.linea([(890, 565), (890, 620), (930, 620)], ROJO, sw=3)
    c.linea([(755, 610), (755, 640), (850, 640), (850, 700), (1620, 700)], AZUL, sw=2, dashed=True)
    c.texto(1460, 676, "PWM ← GPIO 27", 14, AZUL)

    # ---- control
    usb = c.nodo(1500, 760, 200, 70, "Power bank / USB-C\n5 V", FUENTE, 15)
    esp = c.nodo(1640, 150, 250, 590, "ESP32 DevKit\nen base de expansión\n(jumper V = 5 V)\n\n"
                 "GPIO 25 · 26 · 27\nPWM a los D4184\n\nTierra aislada por\nel optoacoplador",
                 BASE, 16)
    c.linea([(1600, 760), (1600, 745), (1765, 745), (1765, 740)], ROJO, sw=3)
    sens = [("DHT22 · cámara", "GPIO 4", ENTRADA), ("DS18B20 · bloque frío", "GPIO 18", ENTRADA),
            ("Sensor de fuga (3.3 V)", "AO → GPIO 34", ENTRADA), ("LCD 16×2 I2C", "SDA 21 · SCL 22", SALIDA),
            ("OLED SSD1306 I2C", "SDA 16 · SCL 17", SALIDA), ("LED RGB + 220 Ω", "GPIO 32 · 33 · 13", SALIDA),
            ("Buzzer pasivo", "GPIO 23", SALIDA)]
    for i, (nombre, pin, col) in enumerate(sens):
        y = 150 + i * 86
        n = c.nodo(2000, y, 260, 64, nombre, col, 15)
        c.linea([(1890, y + 32), (2000, y + 32)], AZUL, sw=2)
        c.texto(1900, y + 6, pin, 12, AZUL)
    c.guardar("FROSTER_esquematico.excalidraw")


# =============================================================================
#  2 · ARQUITECTURA GENERAL
# =============================================================================
def arquitectura():
    c = Diagrama()
    c.titulo("FROSTER · Arquitectura del sistema",
             "Un nodo NoSQL compartido: el ESP32 publica, el tablero administra y la app muestra y "
             "controla lo esencial.")
    esp = c.nodo(40, 260, 330, 250, "Prototipo ESP32\nfirmware 2.1\n\nsensores · celdas · bomba\n"
                 "LED · buzzer · LCD · OLED\ncontrol cada 2 s (FreeRTOS)", BASE, 17)
    fb = c.nodo(620, 200, 470, 380, "Firebase Realtime Database\nnodo froster/\n\n"
                "lecturas · estado · eventos\nconfig · ack · dispositivo\nui · roles\n\n"
                "Firebase Authentication\nreglas por papel", NUBE, 17)
    web = c.nodo(1340, 130, 380, 220, "Tablero web (React + Vite)\nadministrador\n\n16 ventanas · control fino\n"
                 "diagnóstico · alarmas", WEB, 17)
    app = c.nodo(1340, 440, 380, 220, "App Android (Java + XML)\nusuario\n\nespejo del panel · objetivo y modo\n"
                 "alertas · notificaciones", APP, 17)
    room = c.nodo(1340, 740, 380, 120, "Room (SQLite en el teléfono)\neventos · lecturas", LOCAL, 17)
    c.flecha([(370, 330), (620, 330)], AZUL, "publica lecturas,\nestado y eventos", en=(400, 280))
    c.flecha([(620, 440), (370, 440)], NARANJA, "stream de config/\n→ confirma en ack/", en=(400, 452))
    c.flecha([(1340, 210), (1090, 280)], NARANJA, "update config + cmd_id\nguarda ui/layout", en=(1120, 180))
    c.flecha([(1090, 330), (1340, 290)], AZUL, "onValue", en=(1170, 330))
    c.flecha([(1090, 470), (1340, 520)], AZUL, "onValue · copia ui/", en=(1110, 520))
    c.flecha([(1340, 610), (1090, 540)], NARANJA, "objetivo y modo\n(control cruzado)", en=(1120, 600))
    c.flecha([(1530, 660), (1530, 740)], LOCAL[1], "guarda (hilo aparte)", en=(1545, 680))
    c.texto(40, 600, "El ESP32 decide solo aunque se caiga la red: la nube informa y ordena,\n"
            "pero el control nunca espera a Firebase.", 15, CUERPO)
    c.guardar("FROSTER_arquitectura.excalidraw")


# =============================================================================
#  3 · FLUJO DEL FIRMWARE
# =============================================================================
def flujo_firmware():
    c = Diagrama()
    c.titulo("FROSTER · Funcionamiento del firmware",
             "Dos hilos: la tarea de control (cada 2 s) y el loop() sin delay(), que atiende todo lo demás.")
    ini = c.nodo(60, 140, 300, 70, "Encender ESP32", INICIO, 18)
    s1 = c.nodo(60, 250, 300, 80, "Salidas en bajo\n(celdas apagadas)", BASE, 16)
    s2 = c.nodo(60, 370, 300, 80, "Iniciar sensores, LCD,\nOLED, LED y buzzer", BASE, 16)
    s3 = c.nodo(60, 490, 300, 80, "Lanzar tarea de control\n(FreeRTOS, prioridad 2)", BASE, 16)
    s4 = c.nodo(60, 610, 300, 80, "WiFiManager: red guardada\no portal ESP32_Emilio", BASE, 16)
    for a, b in ((ini, s1), (s1, s2), (s2, s3), (s3, s4)):
        c.flecha([a["abajo"], b["arriba"]])

    # tarea de control
    c.caja(470, 130, 560, 640, OPCIONAL, dashed=True)
    c.texto(490, 140, "Tarea de control · cada 2 s", 18, TITULO)
    t1 = c.nodo(520, 190, 460, 80, "Leer DHT22 y DS18B20\n(+ calibración, descartar −127 / 85)", ENTRADA, 15)
    t2 = c.decision(750, 340, 400, 110, "¿Fuga, congelamiento,\nsin hielo o falla de sensor?")
    t3 = c.nodo(520, 440, 210, 90, "Protección:\ntodo apagado\n+ alerta", CELDA, 15)
    t4 = c.nodo(770, 440, 210, 90, "Predicción a 2 min\n→ nivel 1, 2 o 3", BASE, 15)
    t5 = c.nodo(520, 600, 460, 90, "Mover salidas: celdas A/B\ny PWM de bomba y ventiladores", SALIDA, 15)
    c.flecha([t1["abajo"], t2["arriba"]])
    c.flecha([t2["izq"], (625, 340), (625, 440)], ROJO, "sí", en=(560, 312))
    c.flecha([t2["der"], (875, 340), (875, 440)], OSCURO, "no", en=(900, 312))
    c.flecha([(625, 530), (625, 600)])
    c.flecha([(875, 530), (875, 600)])
    c.flecha([(980, 645), (1010, 645), (1010, 230), (980, 230)], CUERPO, "siguiente\nvuelta", en=(1016, 400))
    c.flecha([s3["der"], (470, 530)], CUERPO)

    # loop
    c.caja(1110, 130, 600, 640, OPCIONAL, dashed=True)
    c.texto(1130, 140, "loop() · sin delay(), todo con millis()", 18, TITULO)
    pasos = [("vigilarFuga · cada 50 ms", "0.3 s mojado → corta bomba y celdas al instante", CELDA),
             ("vigilarWiFi", "si se cae, reintenta cada 10 s", BASE),
             ("atenderNube", "1) ack del comando  2) config inicial\n3) USB  4) publicar solo cambios", NUBE),
             ("Pantallas", "LCD cada 3 s · OLED cada 1 s", SALIDA),
             ("Señales", "LED por estado · melodía por evento", SALIDA)]
    prev = None
    for i, (nombre, detalle, col) in enumerate(pasos):
        y = 190 + i * 112
        n = c.nodo(1150, y, 520, 86, f"{nombre}\n{detalle}", col, 15)
        if prev:
            c.flecha([prev["abajo"], n["arriba"]])
        prev = n
    c.flecha([(1670, 680), (1690, 680), (1690, 233), (1670, 233)], CUERPO, "repite", en=(1585, 732))
    c.flecha([s4["der"], (1110, 650)], CUERPO)
    c.guardar("FROSTER_flujo_firmware.excalidraw")


# =============================================================================
#  4 · APP ANDROID: ARQUITECTURA
# =============================================================================
def android_arquitectura():
    c = Diagrama()
    c.titulo("App Android · Arquitectura",
             "ui/ solo pinta y reacciona; datos/ concentra Firebase, Room y la lógica en Java puro.")
    c.caja(40, 120, 900, 470, ("#eef2ff", APP[1]), dashed=True)
    c.texto(60, 130, "ui/", 20, APP[1])
    ui = [("LoginActivity", "Firebase Authentication"), ("MainActivity", "insignias, alertas, latido,\nconexión y orden con ack"),
          ("HistorialActivity", "eventos · lecturas · picos\n(RecyclerView)"), ("PanelEspejo", "copia froster/ui/layout"),
          ("GabineteView", "vista propia: aire,\nagua y calor animados"), ("Alarma · Notificaciones\n· Colores", "tono y vibración por alerta")]
    for i, (n, d) in enumerate(ui):
        x, y = 70 + (i % 3) * 290, 180 + (i // 3) * 200
        c.nodo(x, y, 260, 160, f"{n}\n\n{d}", APP, 15)
    c.caja(40, 640, 900, 400, ("#fdf2f8", LOCAL[1]), dashed=True)
    c.texto(60, 650, "datos/", 20, LOCAL[1])
    rep = c.nodo(70, 700, 400, 140, "Repositorio\n\nescuchas de Firebase y órdenes\ncon cmd_id; Room en un hilo aparte", LOCAL, 15)
    con = c.nodo(510, 700, 400, 140, "Contrato · Diagnostico\n\nrutas, alertas y estado de cada\npieza (Java puro, con pruebas)", LOCAL, 15)
    bd = c.nodo(70, 880, 400, 130, "BaseDatos (Room v2)\nLecturaDao · EventoDao\nLectura · Evento", LOCAL, 15)
    c.nodo(510, 880, 400, 130, "FrosterApp\nFirebase sin google-services.json,\ncaché en disco, canal de alertas", LOCAL, 15)
    fb = c.nodo(1100, 560, 380, 160, "Firebase\nfroster/ (Realtime Database)\n+ Authentication", NUBE, 17)
    room = c.nodo(1100, 880, 380, 130, "Room · froster.db\n(en el teléfono)", LOCAL, 17)
    c.flecha([(490, 590), (490, 700)], OSCURO, "datos / órdenes", en=(500, 620))
    c.flecha([(470, 760), (1100, 640)], AZUL, "onValue · updateChildren", en=(700, 650))
    c.flecha([(270, 840), (270, 880)])
    c.flecha([(470, 945), (1100, 945)], LOCAL[1], "insertar / consultar", en=(700, 905))
    c.guardar("FROSTER_android_arquitectura.excalidraw")


# =============================================================================
#  5 · APP ANDROID: FUNCIONAMIENTO
# =============================================================================
def android_flujo():
    c = Diagrama()
    c.titulo("App Android · Funcionamiento",
             "Del inicio de sesión a las alertas, las órdenes confirmadas y el historial sin conexión.")
    a = c.nodo(60, 140, 260, 70, "Abrir la app", INICIO, 18)
    d1 = c.decision(190, 300, 300, 110, "¿Sesión guardada?")
    l = c.nodo(400, 255, 240, 90, "LoginActivity\ncorreo y contraseña", APP, 15)
    m = c.nodo(40, 430, 300, 110, "MainActivity\nescucha lecturas, estado,\neventos, ui/ y conexión", APP, 15)
    c.flecha([a["abajo"], d1["arriba"]])
    c.flecha([d1["der"], l["izq"]], OSCURO, "no", en=(350, 270))
    c.flecha([l["abajo"], (520, 485), m["der"]])
    c.flecha([d1["abajo"], m["arriba"]], OSCURO, "sí", en=(200, 390))

    # tres ramas desde Main
    d2 = c.decision(560, 680, 330, 120, "¿uptime_s cambió\nen 15 s?")
    c.nodo(400, 800, 140, 70, "EN VIVO", SALIDA, 16)
    c.nodo(580, 800, 230, 70, "SIN DATOS\nDEL ESP32", CELDA, 15)
    c.flecha([(190, 540), (190, 680), d2["izq"]])
    c.flecha([(500, 728), (470, 800)], OSCURO, "sí", en=(450, 740))
    c.flecha([(620, 728), (690, 800)], OSCURO, "no", en=(670, 740))

    d3 = c.decision(1040, 300, 330, 120, "¿Alerta nueva?\n(alerta_id > 0)")
    al = c.nodo(1250, 250, 380, 110, "Tono y vibración por tipo\n+ notificación + diálogo\n+ tarjeta roja", CELDA, 15)
    c.flecha([m["der"], (760, 485), (760, 300), d3["izq"]])
    c.flecha([d3["der"], al["izq"]], ROJO, "sí", en=(1215, 270))

    o1 = c.nodo(880, 450, 320, 90, "Usuario cambia\nobjetivo o modo", APP, 15)
    o2 = c.nodo(880, 580, 320, 90, "update config/ + cmd_id\n+ origen \"app\"", NUBE, 15)
    d4 = c.decision(1040, 760, 330, 120, "¿ack del ESP32\nen 5 s?")
    ok = c.nodo(1280, 700, 300, 80, "Snackbar:\nconfirmado en N ms", SALIDA, 15)
    no = c.nodo(1280, 820, 300, 80, "Aviso: sin conexión\no ESP32 no respondió", CELDA, 15)
    c.flecha([o1["abajo"], o2["arriba"]])
    c.flecha([o2["abajo"], d4["arriba"]])
    c.flecha([d4["der"], (1240, 760), (1240, 740), (1280, 740)], OSCURO, "sí", en=(1215, 712))
    c.flecha([(1205, 760), (1240, 760), (1240, 860), (1280, 860)], OSCURO, "no", en=(1215, 800))

    h1 = c.nodo(40, 960, 420, 90, "Cada 30 s: guardar lectura en Room\n(con objetivo y marca de pico)", LOCAL, 15)
    h2 = c.nodo(520, 960, 420, 90, "Menú → Historial: consulta Room\nen un hilo aparte (sirve sin red)", LOCAL, 15)
    c.flecha([(120, 540), (120, 960)], LOCAL[1])
    c.flecha([h1["der"], h2["izq"]], LOCAL[1])
    c.guardar("FROSTER_android_flujo.excalidraw")


# =============================================================================
#  6 · TABLERO WEB: ARQUITECTURA
# =============================================================================
def web_arquitectura():
    c = Diagrama()
    c.titulo("Tablero web (React) · Arquitectura",
             "Los componentes nunca hablan con Firebase directo: piden todo a datos/ y a useFroster.")
    fb = c.nodo(40, 160, 330, 140, "Firebase\nfroster/ + Authentication", NUBE, 17)
    demo = c.nodo(40, 360, 330, 110, "Simulación del ESP32\nsolo con ?demo (marcada DEMO)", OPCIONAL, 15, dashed=True)
    datos = c.nodo(470, 230, 360, 150, "datos/\nfuenteFirebase.js\nfuenteDemo.js", WEB, 16)
    c.flecha([fb["der"], (470, 280)], AZUL, "onValue / update", en=(380, 200))
    c.flecha([demo["der"], (470, 340)], CUERPO)
    hooks = c.nodo(930, 150, 400, 320, "hooks/\n\nuseFroster: nodos, acciones,\najustes y diagnóstico\n"
                   "useComando: cmd_id → ack → ms\nuseAlarma · useAvisos\nuseLatido · useHistorial · useNodo", WEB, 15)
    c.flecha([datos["der"], (930, 305)])
    diag = c.nodo(1430, 150, 330, 130, "diagnostico.js\nestado de cada pieza\n(misma lógica que la app)", WEB, 15)
    son = c.nodo(1430, 330, 330, 110, "sonido.js\nalarma con Web Audio", WEB, 15)
    c.flecha([(1330, 215), diag["izq"]])
    c.flecha([(1330, 385), son["izq"]])
    panel = c.nodo(470, 560, 400, 170, "componentes/\nPanel.jsx: ventanas → froster/ui/layout\nTablero · Encabezado · BannerAlerta\n"
                   "Avisos · Controles · Grafica · Latencia", WEB, 15)
    wid = c.nodo(950, 560, 420, 170, "widgets/\ncatalogo.js · 16 ventanas\nVentanas.jsx · contenido\nGabinete.jsx · SVG animado", WEB, 15)
    app = c.nodo(40, 560, 330, 170, "main.jsx · App.jsx\nLogin o Panel según\nla sesión", WEB, 15)
    c.flecha([app["der"], panel["izq"]])
    c.flecha([panel["der"], wid["izq"]])
    c.flecha([(1130, 470), (1130, 560)], OSCURO, "useFroster()", en=(1145, 500))
    c.guardar("FROSTER_web_arquitectura.excalidraw")


# =============================================================================
#  7 · TABLERO WEB: FUNCIONAMIENTO
# =============================================================================
def web_flujo():
    c = Diagrama()
    c.titulo("Tablero web (React) · Funcionamiento",
             "Datos en vivo, panel de ventanas al estilo pfSense, órdenes confirmadas y alarmas.")
    a = c.nodo(60, 140, 280, 70, "Abrir el tablero", INICIO, 18)
    d1 = c.decision(200, 300, 300, 110, "¿La dirección\nlleva ?demo?")
    sim = c.nodo(420, 255, 260, 90, "Fuente simulada\n(insignia DEMO)", OPCIONAL, 15, dashed=True)
    lg = c.nodo(60, 430, 280, 90, "Inicio de sesión\nFirebase Authentication", WEB, 15)
    c.flecha([a["abajo"], d1["arriba"]])
    c.flecha([d1["der"], sim["izq"]], OSCURO, "sí", en=(360, 270))
    c.flecha([d1["abajo"], lg["arriba"]], OSCURO, "no", en=(210, 385))
    p = c.nodo(60, 580, 280, 110, "useFroster escucha\ntodos los nodos de froster/", WEB, 15)
    v = c.nodo(60, 740, 280, 110, "Pintar las ventanas en el\norden de froster/ui/layout", WEB, 15)
    c.flecha([lg["abajo"], p["arriba"]])
    c.flecha([p["abajo"], v["arriba"]])
    c.flecha([sim["abajo"], (550, 635), p["der"]], CUERPO)

    m1 = c.nodo(480, 740, 330, 110, "El admin mueve, agrega\no quita una ventana", WEB, 15)
    m2 = c.nodo(480, 900, 330, 110, "Guardar froster/ui/layout\n600 ms después del último\ncambio → la app lo copia", NUBE, 15)
    c.flecha([v["der"], m1["izq"]])
    c.flecha([m1["abajo"], m2["arriba"]])

    o1 = c.nodo(900, 160, 360, 90, "Orden: objetivo, modo, PWM,\najuste, prueba de pieza…", WEB, 15)
    o2 = c.nodo(900, 290, 360, 90, "update config/ + cmd_id\n+ origen \"web\"", NUBE, 15)
    d2 = c.decision(1080, 470, 330, 120, "¿ack del ESP32\nen 5 s?")
    ok = c.nodo(1320, 400, 330, 80, "Aviso verde con los ms\n(latencia medida)", SALIDA, 15)
    no = c.nodo(1320, 520, 330, 80, "Aviso rojo: el ESP32\nno confirmó", CELDA, 15)
    c.flecha([o1["abajo"], o2["arriba"]])
    c.flecha([o2["abajo"], d2["arriba"]])
    c.flecha([d2["der"], (1290, 470), (1290, 440), (1320, 440)], OSCURO, "sí", en=(1260, 420))
    c.flecha([(1245, 470), (1290, 470), (1290, 560), (1320, 560)], OSCURO, "no", en=(1260, 508))

    d3 = c.decision(1080, 730, 330, 120, "¿alerta_id nueva?")
    al = c.nodo(1320, 680, 330, 110, "Alarma Web Audio, aviso,\nnotificación y título\n+ pieza en rojo", CELDA, 15)
    ok2 = c.nodo(1320, 830, 330, 80, "Aviso: alerta resuelta", SALIDA, 15)
    c.flecha([p["der"], (420, 600), (420, 120), (1080, 120), (1080, 160)], CUERPO)
    c.flecha([(340, 640), (880, 640), (880, 730), d3["izq"]], CUERPO)
    c.flecha([d3["der"], (1290, 730), (1290, 735), (1320, 735)], ROJO, "sí", en=(1255, 700))
    c.flecha([d3["abajo"], (1080, 870), (1320, 870)], OSCURO, "se resolvió", en=(1090, 840))
    c.guardar("FROSTER_web_flujo.excalidraw")


# =============================================================================
#  8 · MODELO ENTIDAD-RELACIÓN (ROOM)
# =============================================================================
def er_room():
    c = Diagrama()
    c.titulo("Base local (Room) · Modelo entidad-relación",
             "froster.db, versión 2. Las dos tablas se llenan desde Firebase; no se relacionan por llave foránea.")

    def entidad(x, y, nombre, cols, nota):
        w, fila = 520, 40
        c.caja(x, y, w, 56, ("#be185d", "#9d174d"))
        c.texto(x + w / 2, y + 14, nombre, 22, "#ffffff", "center")
        for i, (col, tipo, marca) in enumerate(cols):
            yy = y + 56 + i * fila
            c.caja(x, yy, w, fila, ("#fdf2f8" if i % 2 else "#ffffff", "#be185d"), sw=1)
            c.texto(x + 16, yy + 10, ("PK  " if marca == "PK" else "    ") + col, 16, OSCURO)
            c.texto(x + 300, yy + 10, tipo, 15, CUERPO)
            if marca and marca != "PK":
                c.texto(x + w - 14, yy + 10, marca, 13, "#be185d", "right")
        c.texto(x, y + 56 + len(cols) * fila + 14, nota, 14, CUERPO)
        return y + 56 + len(cols) * fila

    entidad(60, 150, "eventos", [
        ("clave", "TEXT · NOT NULL", "PK"), ("tipo", "TEXT", "nivel/alerta/pico/sistema"), ("texto", "TEXT", ""),
        ("nivel", "INTEGER", ""), ("camara", "REAL", "°C"), ("setpoint", "REAL", "°C"),
        ("ts", "INTEGER", "ms (servidor)")],
        "Llave = id del push de Firebase:\nel mismo evento nunca se guarda dos veces.")
    entidad(760, 150, "lecturas", [
        ("id", "INTEGER · autoincremento", "PK"), ("ts", "INTEGER", "ms (NTP del ESP32)"),
        ("ambiente", "REAL", "°C"), ("humedad", "REAL", "%"), ("placaFria", "REAL", "°C"),
        ("fugaPct", "REAL", "%"), ("nivel", "INTEGER", ""), ("alertaId", "INTEGER", ""),
        ("objetivo", "REAL", "v2"), ("excede", "INTEGER (0/1)", "v2 · pico")],
        "Una fila cada 30 s como máximo.\nv1 → v2: ALTER TABLE agrega objetivo y excede\nsin borrar el historial.")

    c.nodo(260, 740, 900, 110, "Firebase froster/\neventos/{id} → tabla eventos      lecturas/ + estado/ → tabla lecturas", NUBE, 16)
    c.flecha([(520, 740), (520, 486)], LOCAL[1], "onChildAdded", en=(530, 640))
    c.flecha([(1200, 740), (1200, 606)], LOCAL[1], "cada 30 s", en=(1080, 700))
    c.texto(60, 880, "DAO: EventoDao.insertar (IGNORE) · ultimos(n) · picos()     "
            "LecturaDao.insertar · ultimas(n) · excedidas(n)", 15, OSCURO)
    c.guardar("FROSTER_room_er.excalidraw")


# =============================================================================
#  9 · ÁRBOL DE NODOS DE FIREBASE
# =============================================================================
def arbol():
    c = Diagrama()
    c.titulo("Firebase Realtime Database · Árbol de nodos",
             "Proyecto IoTConNodeMCU, firmware 2.1. Desnormalizado por quién escribe; las reglas validan cada tipo.")
    leyenda(c, 40, 104, [(AZUL, "número", "punto"), ("#7c3aed", "booleano", "punto"),
                         ("#15803d", "texto", "punto"), (CUERPO, "objeto / lista", "punto")])
    COL = {"n": AZUL, "b": "#7c3aed", "t": "#15803d", "o": CUERPO}
    raiz = c.nodo(40, 170, 200, 60, "froster/", NUBE, 20)
    nodos = [
        ("lecturas/", "ESP32", [("ambiente · humedad · punto_rocio · placa_fria", "n"),
                               ("fuga_pct · fuga_raw · pendiente · prediccion · ts", "n")]),
        ("estado/", "ESP32", [("nivel · setpoint · alerta_id · fallas · uptime_s", "n"),
                             ("pwm_fans · pwm_pct_manual · pwm_hz · horas_a · horas_b", "n"),
                             ("celda_a · celda_b · bomba · condensa · carga_alta · fuga", "b"),
                             ("pwm_auto · silencio · congelado · sin_hielo · esperando", "b"),
                             ("modo · motivo · alerta · prueba · prueba_resultado", "t"),
                             ("ajustes/  (los valores que está usando)", "o")]),
        ("config/", "admin y ESP32 · app: setpoint, modo, origen, cmd_id", [
            ("setpoint · cmd_id · pwm_pct · accion_id", "n"),
            ("manual_a · manual_b · carga_alta · pwm_auto · silencio", "b"),
            ("modo · accion · origen (\"app\" / \"web\")", "t"),
            ("ajustes/  congela_* · fuga_umbral · t_* · pwm_n1..n3 · pwm_hz · cal_*", "o")]),
        ("ack/", "ESP32", [("cmd_id · recibido_ms · aplicado_en_ms", "n")]),
        ("dispositivo/", "ESP32", [("rssi · canal · caidas_wifi · temp_chip · cpu_mhz", "n"),
                                  ("heap_libre_kb · heap_min_kb · sketch_kb · sketch_libre_kb", "n"),
                                  ("uptime_s · ultima_conexion (servidor)", "n"),
                                  ("ip · ssid · mac · firmware · ultimo_reinicio", "t")]),
        ("eventos/{id}", "ESP32 (push)", [("tipo (nivel · alerta · pico · sistema) · texto", "t"),
                                         ("nivel · camara · setpoint · ts", "n")]),
        ("ui/layout", "admin (tablero)", [("lista de { id, w (1 a 4), min }: ventanas del panel", "o")]),
    ]
    y = 260
    for nombre, quien, hijos in nodos:
        c.linea([(140, 230), (140, y + 22), (200, y + 22)], CUERPO, sw=2)
        c.caja(200, y, 230, 44, ("#fef9c3", "#a16207"))
        c.texto(214, y + 10, nombre, 18, OSCURO)
        c.texto(450, y + 12, "escribe: " + quien, 14, CUERPO)
        y += 52
        for texto, tipo in hijos:
            c.linea([(260, y - 8), (260, y + 12), (300, y + 12)], CUERPO, sw=1)
            c.punto(312, y + 12, COL[tipo], 11)
            c.texto(328, y + 2, texto, 15, OSCURO)
            y += 30
        y += 14
    y += 20
    c.nodo(40, y, 200, 60, "roles/", NUBE, 20)
    c.linea([(140, y + 60), (140, y + 92), (200, y + 92)], CUERPO, sw=2)
    c.caja(200, y + 70, 230, 44, ("#fef9c3", "#a16207"))
    c.texto(214, y + 80, "{uid}", 18, OSCURO)
    c.texto(450, y + 82, "escribe: nadie desde las apps (consola)", 14, CUERPO)
    c.punto(312, y + 140, COL["t"], 11)
    c.texto(328, y + 130, "\"admin\" para quien administra; cada cuenta solo lee el suyo", 15, OSCURO)
    c.guardar("FROSTER_arbol_firebase.excalidraw")


if __name__ == "__main__":
    for f in (esquematico, arquitectura, flujo_firmware, android_arquitectura, android_flujo,
              web_arquitectura, web_flujo, er_room, arbol):
        f()

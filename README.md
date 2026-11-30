# FROSTER — enfriamiento termoeléctrico inteligente

**Proyecto 1: Sistema de Enfriamiento para Servidor** · Bases de datos móviles · Equipo 01

Un ESP32 controla dos celdas Peltier, una bomba y tres ventiladores en tres niveles de
enfriamiento. Las lecturas y los eventos se publican en **Firebase Realtime Database**. Un
**tablero web en React** y una **app Android con Room** las muestran en vivo y le mandan órdenes a
la placa. Se prueba en una cámara donde un foco incandescente simula el calor de un servidor.

![Arquitectura de FROSTER](diagramas/FROSTER_arquitectura.png)

## Equipo

| Integrante | GitHub |
|---|---|
| Emilio Garduño Servin | [TortaCubana707](https://github.com/TortaCubana707) |
| Kevin Alvarez De Jesus | [Snowzero53](https://github.com/Snowzero53) |
| Valeria Monserrat Benitez Alvarez | — |
| Jesus Emmanuel Garcia Rodriguez | — |

## Documentación

| Documento | Contenido |
|---|---|
| [Manual Técnico (E6)](docs/E6_Manual_Tecnico_FROSTER.pdf) | Diagramas esquemáticos y de conexión, flujos y arquitectura de la web y de Android, modelo ER de Room y árbol de nodos de Firebase |
| [E1](docs/E1_Entregable_FROSTER.pdf) · [E2](docs/E2_Entregable_FROSTER.pdf) · [E3](docs/E3_Entregable_FROSTER.pdf) · [E4](docs/E4_Entregable_FROSTER.pdf) · [E5](docs/E5_Entregable_FROSTER.pdf) | Reportes de cada entregable |
| [docs/PROTOTIPO.md](docs/PROTOTIPO.md) | Hardware: cómo funciona, materiales, alimentación, pines y señales |
| [docs/CONTRATO_FIREBASE.md](docs/CONTRATO_FIREBASE.md) | Rutas, tipos y órdenes que comparten el ESP32, la app y la web |
| [docs/GUIA_EQUIPO.md](docs/GUIA_EQUIPO.md) | Cómo trabajar en el repositorio: ramas, commits y Pull Requests |
| [docs/E3_ANDROID.md](docs/E3_ANDROID.md) · [docs/E4_REACT.md](docs/E4_REACT.md) | Detalle de la app y del tablero |
| [FROSTER_Guia_Conexiones.md](FROSTER_Guia_Conexiones.md) | Armado paso a paso |

## Estructura del repositorio

```
firmware/FROSTER_Control/   Firmware del ESP32 (Arduino, C++): control, sensores, pantallas y nube
  pruebas/                  63 verificaciones de la lógica que corren en la computadora
firebase/                   Reglas por rol (database.rules.json) y una muestra del árbol
android/                    App Android en Java: Room, Firebase, notificaciones y gabinete animado
web/                        Tablero en React + Vite con el SDK modular de Firebase
dashboard/                  Primer tablero en JavaScript simple (referencia de la E2)
diagramas/                  Diagramas .excalidraw y su PNG; generar_diagramas*.py los dibuja
docs/                       Manual técnico, reportes de entregables y guías
evidencias/, video_e1/      Fotos y video del prototipo real
```

## Cómo se repartió el trabajo

Según los commits y Pull Requests de este repositorio:

| Parte | Quién | Rama | Evidencia |
|---|---|---|---|
| Prototipo físico y firmware 1.x/2.0 (E1) | Emilio | `e1-prototipo-firmware` | commits de Emilio |
| Firebase en tiempo real, ack y telemetría (E2) | Emilio | `e2-firebase` | PR #4 |
| Firmware 2.1: ajustes en vivo, acciones y diagnóstico | Kevin | `firmware-2.1` | PR #3 |
| App Android con Room y resiliencia offline (E3, E5) | Kevin | `e3-android` | PR #1 |
| Tablero React (E4) | Kevin | `e4-react` | PR #2 |
| Revisión de los PR y corrección de las reglas de Firebase | Emilio | `e2-firebase` | commit `941b51a` |
| Documentación técnica y diagramas (E6) | Emilio | `e6-documentacion` | PR #5 |

## Ramas y Pull Requests

Cada entregable se trabajó en su propia rama y entró a `main` por Pull Request, con merge commit
para que la historia de cada rama quede visible.

| PR | Rama → destino | Autor | Qué trae |
|---|---|---|---|
| [#3](https://github.com/TortaCubana707/FROSTER/pull/3) | `firmware-2.1` → `e2-firebase` | Kevin | Firmware 2.1 y reglas por rol |
| [#4](https://github.com/TortaCubana707/FROSTER/pull/4) | `e2-firebase` → `main` | Emilio | E2 con el firmware 2.1 ya integrado |
| [#1](https://github.com/TortaCubana707/FROSTER/pull/1) | `e3-android` → `main` | Kevin | App Android (E3) y resiliencia offline (E5) |
| [#2](https://github.com/TortaCubana707/FROSTER/pull/2) | `e4-react` → `main` | Kevin | Tablero React (E4) |
| [#5](https://github.com/TortaCubana707/FROSTER/pull/5) | `e6-documentacion` → `main` | Emilio | Manual técnico, diagramas y este README |

Los commits siguen el formato `tipo: descripción` (`feat`, `fix`, `docs`, `chore`).

## Cómo ejecutarlo

Ningún archivo con contraseñas está en el repositorio: `secretos.h`, `.env.local` y
`local.properties` están en `.gitignore`. Cada quien los crea a partir de su archivo de ejemplo.

### Firmware (ESP32)

1. Copiar `firmware/FROSTER_Control/secretos.ejemplo.h` como `secretos.h` y llenar la clave de API,
   la URL de la base y el usuario de la placa (`esp32@correo.com`).
2. Abrir `FROSTER_Control.ino` en Arduino IDE con la placa **ESP32 Dev Module** y, en
   *Herramientas → Partition Scheme*, **Minimal SPIFFS** (con la partición de fábrica no cabe).
3. Subir. La primera vez abre el portal de WiFiManager para elegir la red.

La lógica de control se prueba sin placa con `bash firmware/FROSTER_Control/pruebas/probar.sh`.

### Tablero web

```bash
cd web
cp .env.example .env.local     # poner los datos del proyecto de Firebase del equipo
npm ci
npm run dev
```

`npm run build` deja la versión publicable en `web/dist/`.

### App Android

Abrir la carpeta `android/` en Android Studio y ejecutar en un teléfono. Los datos de Firebase se
cambian en `local.properties` (ver `local.properties.example`). El correo y la contraseña se
escriben en la pantalla de inicio de la app.

### Reglas de Firebase

`firebase/database.rules.json` se pega en *Realtime Database → Reglas*:

- Leer: cualquier usuario con sesión.
- `lecturas`, `estado`, `ack`, `dispositivo` y `eventos`: solo la placa (`esp32@correo.com`).
- `config/setpoint`, `config/modo` y `config/cmd_id`: cualquier usuario con sesión.
- El resto de `config` (celdas manuales, PWM, acciones y ajustes) y `ui/layout`: solo un administrador (`roles/{uid} = "admin"`).
- `roles`: cada quien lee solo el suyo y nadie lo escribe desde la app.

## Pines del ESP32

| GPIO | Conexión | GPIO | Conexión |
|---|---|---|---|
| 4 | DHT22 (ambiente) | 25 / 26 | D4184 celda A / celda B |
| 18 | DS18B20 (placa fría) | 27 | D4184 bomba y ventiladores (PWM 1 kHz) |
| 21 / 22 | LCD I2C | 34 | Sensor de fuga (analógico) |
| 16 / 17 | OLED I2C | 32 / 33 / 13 | LED RGB |
| 23 | Buzzer | 5 | Libre |

Detalle completo en [docs/PROTOTIPO.md](docs/PROTOTIPO.md).

# Configuración de `devcontainer.json` para Playwright con interfaz gráfica (GUI) en Linux

Esta guía documenta la función de cada parámetro añadido a `.devcontainer/devcontainer.json` para ejecutar navegadores basados en Chromium (Playwright) con `headless=False` dentro de un Dev Container en Linux (X11), **sin necesidad de añadir argumentos específicos del entorno al código Python**.

---

## 1. Bloque `runArgs` (Argumentos de ejecución de Docker)

Estos parámetros definen cómo Docker crea y conecta el contenedor con el sistema anfitrión (host).

| Argumento | ¿Qué hace? | ¿Por qué es necesario? |
| :--- | :--- | :--- |
| `"--env-file", ".env"` | Carga variables de entorno desde el archivo `.env` local al contenedor. | Permite gestionar secretos o configuración del proyecto fuera del repositorio. *(Nota: si el `.env` define `DISPLAY` o similares, puede sobrescribir los valores de `containerEnv`)*. |
| `"--ipc=host"` | Comparte el espacio de memoria IPC (*Inter-Process Communication*) del host con el contenedor. | Evita el límite por defecto de Docker en `/dev/shm` (64 MB) y permite la comunicación de memoria compartida entre los procesos internos de Chromium y el servidor X11, previniendo bloqueos o *timeouts* al renderizar/capturar. |
| `"--volume=/tmp/.X11-unix:/tmp/.X11-unix:rw"` | Monta el socket del servidor gráfico X11 del host dentro del contenedor en modo lectura/escritura (`rw`). | Es el canal físico por el que las aplicaciones dentro del contenedor envían las instrucciones para dibujar ventanas en tu monitor del host. |
| `"--volume=/home/pope/.Xauthority:/home/dev/.Xauthority:ro"` | Monta el archivo de cookies de autenticación X11 del usuario del host en el directorio del usuario del contenedor en solo lectura (`ro`). | Permite que el contenedor se autentique ante el servidor X11 de forma segura usando las credenciales de tu sesión. *(Si cambias de máquina o usuario, ajusta las rutas `pope` y `dev`)*. |

---

## 2. Bloque `containerEnv` (Variables de entorno dentro del contenedor)

Estas variables se inyectan dentro del contenedor para controlar cómo se comportan el servidor gráfico, los drivers Mesa y Chromium.

### Conexión con el entorno gráfico
* **`"DISPLAY": ":0"`**
  * **Función:** Indica a las aplicaciones gráficas a qué pantalla (servidor X) deben conectarse.
  * **Por qué `:0`:** Debe coincidir con la salida de `echo $DISPLAY` en tu host Linux para que la ventana aparezca en tu sesión principal.

### Renderizado por software (Drivers Mesa)
En un contenedor sin acceso directo a la GPU (`/dev/dri`), Mesa intenta cargar drivers de hardware (como `crocus` para Intel) y falla, dejando el renderizado o las capturas colgadas. Estas tres variables fuerzan el renderizado por CPU de forma limpia:

* **`"LIBGL_ALWAYS_SOFTWARE": "1"`**
  * Obliga a la librería OpenGL/GLX a usar renderizado por software en lugar de intentar usar aceleración por hardware.
* **`"MESA_LOADER_DRIVER_OVERRIDE": "llvmpipe"`**
  * Fuerza al cargador de Mesa a ignorar la autodetección de GPU y cargar directamente `llvmpipe` (el renderizador por CPU de Mesa).
* **`"GALLIUM_DRIVER": "llvmpipe"`**
  * Asegura que la arquitectura Gallium3D utilice también `llvmpipe`, evitando intentos fallidos de abrir DRI3/DRM en el contenedor.

### Flags de Chromium (`PLAYWRIGHT_CHROMIUM_ARGS`)
Playwright lee automáticamente esta variable de entorno al lanzar Chromium, manteniendo el código Python limpio y portable entre entornos.

| Flag | ¿Qué hace? |
| :--- | :--- |
| `--no-sandbox` | Desactiva el sandbox interno de Chromium. Necesario en muchos contenedores Docker porque no tienen habilitados todos los *namespaces* de seguridad del kernel requeridos por Chromium. |
| `--disable-dev-shm-usage` | Hace que Chromium use `/tmp` en lugar de `/dev/shm` para archivos temporales de memoria compartida, como medida extra de seguridad ante contenedores con poca memoria compartida. |
| `--disable-gpu-sandbox` | Desactiva el sandbox específico del proceso GPU de Chromium para evitar bloqueos al usar renderizado por software dentro de Docker. |
| `--use-gl=angle` | Indica a Chromium que use ANGLE como capa de abstracción gráfica. |
| `--use-angle=swiftshader` | Selecciona SwiftShader (implementación OpenGL por software de Google) como backend de ANGLE. |
| `--enable-unsafe-swiftshader` | Habilita explícitamente SwiftShader en versiones recientes de Chromium, que lo desactivan por defecto si no se declara este flag. |

---

## 3. Referencia rápida para el host Linux

Si en algún momento montas esto en un equipo Linux nuevo con X11, recuerda estos dos puntos en el **host** (fuera del contenedor):

1. **Comprobar que el host usa X11 y cuál es su display:**
   ```bash
   echo $XDG_SESSION_TYPE   # Debe devolver: x11
   echo $DISPLAY            # Normalmente: :0
   ```
2. **Si no usas `.Xauthority` o tienes problemas de permisos al abrir ventanas:**
   Puedes autorizar al contenedor en la sesión actual con:
   ```bash
   DISPLAY=:0 xhost +local:docker
   ```
   *(Este permiso se reinicia al apagar el PC).*

---

## 4. Plantilla limpia de referencia

```json
{
  "runArgs": [
    "--env-file",
    ".env",
    "--ipc=host",
    "--volume=/tmp/.X11-unix:/tmp/.X11-unix:rw",
    "--volume=/home/pope/.Xauthority:/home/dev/.Xauthority:ro"
  ],
  "containerEnv": {
    "DISPLAY": ":0",
    "LIBGL_ALWAYS_SOFTWARE": "1",
    "MESA_LOADER_DRIVER_OVERRIDE": "llvmpipe",
    "GALLIUM_DRIVER": "llvmpipe",
    "PLAYWRIGHT_CHROMIUM_ARGS": "--no-sandbox --disable-dev-shm-usage --disable-gpu-sandbox --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader"
  }
}
```
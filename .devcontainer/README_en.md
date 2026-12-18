# Configuring `devcontainer.json` for Playwright with GUI on Linux

This guide documents the purpose of each parameter added to `.devcontainer/devcontainer.json` to run Chromium-based browsers (Playwright) with `headless=False` inside a Dev Container on Linux (X11), **without needing to add environment-specific arguments to the Python code**.

## 1. `runArgs` Block (Docker Run Arguments)

These parameters define how Docker creates and connects the container to the host system.

| Argument | What does it do? | Why is it necessary? |
| :--- | :--- | :--- |
| `"--env-file", ".env"` | Loads environment variables from the local `.env` file into the container. | Allows managing secrets or project configuration outside the repository. *(Note: if `.env` defines `DISPLAY` or similar variables, it may override `containerEnv` values)*. |
| `"--ipc=host"` | Shares the host's IPC (*Inter-Process Communication*) memory namespace with the container. | Bypasses Docker's default `/dev/shm` limit (64 MB) and enables shared memory communication between Chromium's internal processes and the X11 server, preventing hangs or timeouts during rendering/screenshots. |
| `"--volume=/tmp/.X11-unix:/tmp/.X11-unix:rw"` | Mounts the host's X11 graphical server socket inside the container in read/write mode (`rw`). | It is the physical channel through which applications inside the container send instructions to draw windows on your host monitor. |
| `"--volume=/home/pope/.Xauthority:/home/dev/.Xauthority:ro"` | Mounts the host user's X11 authentication cookie file into the container user's directory in read-only mode (`ro`). | Allows the container to securely authenticate against the X11 server using your session credentials. *(If you switch machines or users, adjust the `pope` and `dev` paths)*. |

## 2. `containerEnv` Block (Environment Variables Inside the Container)

These variables are injected into the container to control how the graphical server, Mesa drivers, and Chromium behave.

### Connection to the Graphical Environment

* **`"DISPLAY": ":0"`**
  * **Purpose:** Tells graphical applications which display (X server) to connect to.
  * **Why `:0`:** It must match the output of `echo $DISPLAY` on your Linux host so the window appears in your main session.

### Software Rendering (Mesa Drivers)

In a container without direct access to the GPU (`/dev/dri`), Mesa tries to load hardware drivers (such as `crocus` for Intel) and fails, leaving rendering or screenshots hanging. These three variables cleanly force CPU rendering:

* **`"LIBGL_ALWAYS_SOFTWARE": "1"`**
  * Forces the OpenGL/GLX library to use software rendering instead of attempting hardware acceleration.
* **`"MESA_LOADER_DRIVER_OVERRIDE": "llvmpipe"`**
  * Forces the Mesa loader to skip GPU auto-detection and directly load `llvmpipe` (Mesa's CPU renderer).
* **`"GALLIUM_DRIVER": "llvmpipe"`**
  * Ensures that the Gallium3D architecture also uses `llvmpipe`, avoiding failed attempts to open DRI3/DRM inside the container.

### Chromium Flags (`PLAYWRIGHT_CHROMIUM_ARGS`)

Playwright automatically reads this environment variable when launching Chromium, keeping the Python code clean and portable across environments.

| Flag | What does it do? |
| :--- | :--- |
| `--no-sandbox` | Disables Chromium's internal sandbox. Required in many Docker containers because they do not have all the kernel security namespaces required by Chromium enabled. |
| `--disable-dev-shm-usage` | Makes Chromium use `/tmp` instead of `/dev/shm` for temporary shared memory files, as an extra safeguard against containers with limited shared memory. |
| `--disable-gpu-sandbox` | Disables the specific sandbox for Chromium's GPU process to prevent hangs when using software rendering inside Docker. |
| `--use-gl=angle` | Tells Chromium to use ANGLE as the graphics abstraction layer. |
| `--use-angle=swiftshader` | Selects SwiftShader (Google's software OpenGL implementation) as the ANGLE backend. |
| `--enable-unsafe-swiftshader` | Explicitly enables SwiftShader in recent versions of Chromium, which disable it by default unless this flag is declared. |

## 3. Quick Reference for the Linux Host

If you ever set this up on a new Linux machine with X11, remember these two points on the **host** (outside the container):

1. **Check that the host uses X11 and verify its display:**
   ```bash
   echo $XDG_SESSION_TYPE   # Should return: x11
   echo $DISPLAY            # Usually: :0
   ```

2. **If you don't use `.Xauthority` or encounter permission issues opening windows:**
   You can authorize the container for the current session with:
   ```bash
   DISPLAY=:0 xhost +local:docker
   ```
   *(This permission resets when the PC is rebooted).*

## 4. Clean Reference Template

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
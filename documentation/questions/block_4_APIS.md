## Teoría del bloque 4
### APIRequestContext y peticiones HTTP
#### Preguntas
1. ¿Qué es APIRequestContext?
   - `APIRequestContext` es una abstracción de Playwright para realizar peticiones HTTP directamente. Permite ejecutar métodos como GET, POST, PUT, PATCH y DELETE, enviar headers, parámetros y cuerpos de petición, y analizar las respuestas recibidas. Puede crearse de forma independiente o utilizarse mediante `page.request`, asociado al contexto del navegador.
2. API testing frente a E2E
   - Una prueba API ataca directamente al backend expuesto. Una prueba E2E utiliza la interfaz grafica de una aplicación que dispone de backend. API testing comprueba directamente el contrato y comportamiento del servicio, mientras que E2E verifica un flujo completo desde la perspectiva del usuario, normalmente incluyendo frontend, backend y otros componentes integrados.
3. ¿Por qué no basta con comprobar que `response.ok` es verdadero?
   - Porque no es condicion suficiente aunque si necesaria. `response.ok` indica que el estado HTTP está dentro del rango satisfactorio 200–299. No garantiza que el contenido, los datos o el comportamiento de negocio sean correctos.
4. ¿Qué ventajas tiene preparar datos de prueba mediante API?
   - Ahorra tiempo y recursos y las pruebas pueden llegar a ser más exhaustivas al probar todo y no solo a lo que está conectado la UX. También permite preparar escenarios que serían complicados o costosos de generar desde la interfaz.
5. ¿Qué significa combinar pruebas API y E2E en un mismo framework?
   - Significa un testeo mas exhaustivo y fiable, al comprobar frontend, backend e integración entre ambos.
6. ¿Qué diferencia existe entre `page.route()` y `browser_context.route()`?
   - `page.route()` intercepta las peticiones realizadas por una página concreta. `browser_context.route()` intercepta las peticiones de todas las páginas pertenecientes a ese contexto.
   Esto incluye las distintas pestañas que compartan el contexto. Es útil cuando queremos aplicar una política de interceptación común a toda una sesión, sin registrar handlers individualmente en cada página.
7. ¿Qué ventajas tiene interceptar a nivel de contexto?
   - Centralizar la lógica de interceptación.
   - Aplicarla a múltiples páginas.
   - Evitar duplicar handlers.
   - Controlar el tráfico de una sesión completa.
   - Preparar escenarios comunes de autenticación o mocking.
8. ¿Qué diferencia hay entre cookies y `localStorage`?
   - Las cookies se asocian a dominios, rutas y políticas de seguridad.
   - Se envían automáticamente en las peticiones HTTP cuando cumplen sus reglas de ámbito.
   - Pueden tener atributos como `HttpOnly`, `Secure` y `SameSite`.
   - `localStorage` almacena pares clave-valor accesibles mediante JavaScript.
   - Está aislado por origen (protocolo, dominio y puerto) y por contexto del navegador.
   - Las páginas del mismo origen dentro de un contexto pueden compartirlo.
   - Dos `BrowserContext` independientes no comparten automáticamente sus cookies ni su `localStorage`.
   - `HttpOnly` impide que JavaScript acceda directamente a una cookie.
   - `localStorage` no se envía automáticamente al servidor.
   - La aplicación normalmente debe leerlo y añadir su contenido a las peticiones, por ejemplo, como un token Bearer.
   - Las cookies suelen utilizarse para sesiones gestionadas por servidor.
   - `localStorage` puede utilizarse para persistir información del lado del cliente.
   - Ambos mecanismos pueden contener información sensible.
   - Ninguno debe considerarse seguro simplemente por el lugar donde se almacena.
   - La estrategia de testing depende de cómo la aplicación implemente su autenticación.
9. ¿Qué información conserva `storage_state`?
   No conserva todo el estado del `BrowserContext`. Conserva principalmente:
   - Cookies del contexto.
   - Datos de `localStorage` de los orígenes correspondientes.
   - Opcionalmente, datos de IndexedDB si se solicita expresamente mediante `indexed_db=True`.
   No conserva automáticamente:
   - `sessionStorage`.
   - Pestañas abiertas.
   - DOM de las páginas.
   - Variables JavaScript en memoria.
   - Historial de navegación.
   - Estado completo de ejecución de la aplicación.
   Por tanto, es una representación del estado de almacenamiento necesario para restaurar parte de una sesión, no una copia completa del navegador.
10. ¿Por qué `sessionStorage` no se conserva automáticamente?\
   `sessionStorage` no está asociado al `BrowserContext` como unidad de almacenamiento compartida: está asociado al origen y al contexto de navegación de nivel superior, normalmente una pestaña.\
   Dos pestañas del mismo origen tienen almacenes `sessionStorage` separados. Además, `storage_state` no lo incluye de forma nativa. Si la aplicación depende de él para autenticarse, debemos implementar una estrategia específica para guardar y restaurar esos valores, por ejemplo, mediante código JavaScript controlado.
11. Diferencia entre `page.request` y `playwright.request.new_context()`()\
   `page.request` utiliza el APIRequestContext asociado al `BrowserContext` de la página. Por eso comparte el almacenamiento de cookies con ese contexto: si una petición API recibe una cookie válida, puede quedar disponible para las siguientes peticiones del navegador.\
   En cambio, `playwright.request.new_context()`() crea un contexto API independiente, con su propio almacenamiento de cookies. No comparte automáticamente la sesión del navegador.\
   Ambos realizan peticiones HTTP directamente, sin ejecutar la interfaz de usuario ni simular clics. La diferencia principal está en el aislamiento y en la gestión del estado.\
   Utilizaría `page.request` cuando necesite preparar o consultar datos manteniendo la sesión del navegador, por ejemplo, autenticar al usuario antes de acceder al dashboard. Utilizaría `playwright.request.new_context()`() cuando quiera probar una API de manera independiente, con credenciales o cookies propias.\
   También es importante cerrar los contextos API independientes mediante `dispose()` para liberar sus recursos.
12. ¿Qué riesgos de seguridad implica guardar estados de autenticación?
    - Que las claves puedan ser robadas y reutilizadas.
    - Robo de cookies de sesión.
    - Robo de tokens de acceso.
    - Suplantación de identidad mediante reutilización de sesiones.
    - Acceso a cuentas con privilegios elevados.
    - Exposición de datos personales o empresariales.
    - Filtración accidental en Git.
    - Publicación involuntaria en logs o artefactos CI/CD.
    - Uso de estados caducados o revocados.
    - Compartición de sesiones entre entornos o usuarios.
    - Acceso no autorizado si los ficheros tienen permisos demasiado amplios.
    
    Un fichero de `storage_state` debe tratarse como una credencial. Debe estar excluido del repositorio, protegido en el sistema de archivos y gestionado cuidadosamente en CI/CD.
13. ¿Qué es `storage_state` y cuándo lo utilizarías?\
Es una representación serializada de parte del estado de almacenamiento de un `BrowserContext`, principalmente cookies y `localStorage`, con posibilidad de incluir IndexedDB. Lo utilizaría para guardar una sesión autenticada y reutilizarla en nuevos contextos, evitando repetir el login en cada test. Es especialmente útil en suites E2E grandes, donde el objetivo de muchos tests no es comprobar la autenticación, sino otras funcionalidades protegidas. No representa una copia completa del navegador y no conserva automáticamente `sessionStorage`.
14. ¿Cómo compartirías una sesión autenticada entre tests?\
Realizaría la autenticación una vez, guardaría el estado mediante `storage_state` y crearía un nuevo `BrowserContext` por test utilizando ese fichero. De este modo, los tests parten de una sesión autenticada, pero mantienen aislamiento en sus cookies y almacenamiento mutable. También controlaría la caducidad del estado y regeneraría la sesión cuando fuese necesario. No compartiría directamente una única instancia de `BrowserContext` entre todos los tests.
15. ¿Por qué no compartir un único `BrowserContext`?\
Porque todos los tests compartirían cookies, almacenamiento y configuración de sesión. Una modificación realizada por un test podría afectar a otro, generando falsos positivos, falsos negativos y dependencia del orden de ejecución. También dificultaría probar diferentes usuarios y roles simultáneamente. En una suite paralela, el aislamiento es especialmente importante. Es preferible reutilizar el estado de autenticación y crear contextos independientes por test.
16. ¿Cómo probarías permisos sin repetir el login?\
Crearía estados de autenticación separados para cada rol, por ejemplo, admin, user y readonly. Después crearía un `BrowserContext` independiente utilizando el estado correspondiente a cada usuario. Así podría probar los permisos de cada perfil sin repetir el flujo de login. Mantendría también tests específicos que verificasen el proceso de autenticación y la correcta asignación de roles.
17. Diferencia entre autenticación y autorización\
La autenticación verifica quién es el usuario, normalmente mediante credenciales, certificados, tokens o mecanismos equivalentes. La autorización determina qué acciones puede realizar ese usuario una vez identificado. Por ejemplo, un usuario puede autenticarse correctamente y acceder a la aplicación, pero no tener permisos para eliminar clientes. La autenticación responde a «¿quién eres?» y la autorización a «¿qué puedes hacer?».
#### Ejercicios de debug
##### Ejercicio 1
```python
@pytest.fixture(scope="session")
def authenticated_context(browser):
    context = browser.new_context()

    page = context.new_page()
    page.goto("https://example.com/login")

    # Login...

    yield context

    context.close()
```
Estos son los principales riesgos:
1. Sesión compartida: todos los tests que utilicen la fixture reciben el mismo contexto y comparten cookies y almacenamiento.
2. Contaminación entre tests: un test puede cerrar sesión y afectar a los siguientes.
3. Cambios de usuario: no permite aislar fácilmente sesiones de distintos roles.
4. Datos de navegación compartidos: las páginas y el almacenamiento pertenecen al mismo contexto.
5. Paralelización: los workers pueden tener ciclos de vida distintos y no deben depender de una misma sesión mutable.
6. Falta de aislamiento: los tests dejan de partir de condiciones equivalentes.
7. Dependencia de la primera autenticación: si falla el login inicial, todos los tests dependientes de la fixture pueden fallar.
8. Caducidad de sesión: una sesión que expira durante la suite puede provocar fallos en cadena.
9. Estado mutable: cookies, `localStorage` y otros datos pueden cambiar durante la ejecución.
10. Configuración de permisos: un cambio de permisos puede afectar a otros tests que reutilicen el mismo contexto.
11. Falta de validación: no comprueba que el login haya tenido éxito.
12. Limpieza insuficiente ante errores: el `yield` gestiona el teardown normal, pero hay que diseñar cuidadosamente la inicialización y los fallos durante el setup.

Y una precisión importante: el parámetro `browser` sí debería tiparse como `Browser`, pero eso no es lo que provoca los problemas funcionales anteriores.

### Eventos de red
Playwright permite escuchar diferentes eventos relacionados con la actividad de red de una página.\
Los principales son:
| Evento	         | Cuándo se ejecuta|
|-----------------|------------------|
| `request`	      | Cuando se inicia una petición.|
| `response`	      | Cuando se reciben los headers de una respuesta.|
| `requestfinished`	| Cuando la petición termina correctamente.|
| `requestfailed`	| Cuando la petición falla.|

**Ejemplo**:
```python
from playwright.sync_api import Page


def test_network_events(page: Page) -> None:
    page.on(
        "request",
        lambda request: print(
            "REQUEST:", request.method, request.url
        ),
    )

    page.on(
        "response",
        lambda response: print(
            "RESPONSE:", response.status, response.url
        ),
    )

    page.on(
        "requestfailed",
        lambda request: print(
            "FAILED:", request.url, request.failure
        ),
    )

    page.goto("https://the-internet.herokuapp.com/")
```
Información contenida

| `request` | `response` |
|-----------|------------|
| `method`  | `status`   |
| `url`  | `status_text`   |
| `headers`  | `url`   |
| `post_data`  | `headers`   |
| `resource_type`  | `ok`   |
| `is_navigation_request()`  | `request`   |

Para comprobar `requests` o `responses`concretas podemos utilizar `expect_request()` y `expect_response()` y como buenas prácticas mejor utilizarlos como un contexto con `with`:
```python
with page.expect_response("**/api/users") as response_info:
    page.get_by_role("button", name="Search").click()

response = response_info.value

assert response.status == 200
```
De esta forma:
1. Playwright registra la espera de la respuesta.
2. Ejecuta la acción dentro del bloque.
3. Espera a que aparezca una respuesta que coincida con el patrón.
4. Guarda el objeto Response.
5. Podemos inspeccionarlo después del bloque.

|Necesidad|Herramienta|
|---------|-----------|
|Comprobar que se envía una petición|`expect_request()`|
|Comprobar que llega una respuesta|`expect_response()`|
|Inspeccionar todas la peticiones|Evento `request`|
|Inspeccionar todas la respuestas|Evento `response`|
|Inspeccionar respuestas con exito|Evento `requestfinished`|
|Inspeccionar fallos de red|Evento `requestfailed`|

También tenemos herramientas para sincronizar la carga de la pagina:
- `wait_for_load_state()`: espera a que el navegador alcance un estado concreto de carga del documento o de la red:
   - `"load"` (por defecto): espera a que se carguen el HTML, CSS, imágenes y recursos principales.
   - `"domcontentloaded"`: espera solo a que el HTML inicial esté listo (sin esperar imágenes ni scripts externos).
   - `"networkidle"`: espera a que no haya conexiones de red activas durante al menos 500 ms.

  En una SPA: Ten cuidado con "networkidle". Si la app hace llamadas en segundo plano (analítica, websockets, polling), puede quedarse esperando hasta dar timeout. Además, cuando cambias de vista en una SPA sin recargar la página, "load" suele completarse al instante porque el documento no ha cambiado.
- `wait_for_url()`: espera a que la URL de la página coincida con un valor exacto, un patrón (glob) o una expresión regular (re).
  En una SPA: Es muy útil para confirmar que una transición de ruta (como pasar del carrito al pago) se ha completado después de hacer clic en un botón, ya que funciona aunque no haya una recarga completa del navegador.

Resumen:
  - Usa `wait_for_url()` para confirmar cambios de ruta o redirecciones (también en SPAs).
  - Usa `wait_for_load_state()` principalmente para cargas iniciales o navegación tradicional, y prioriza esperar a elementos visibles o respuestas de API concretas (`expect_response`) antes que abusar de `"networkidle"`.
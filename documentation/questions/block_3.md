## Teoría del bloque 3
### Preguntas
1. Diferencia entre Pytest y pytest-playwright
   - Pytest es un framework de testing para Python.
   - Permite descubrir, organizar y ejecutar pruebas automatizadas.
   - Proporciona assertions, fixtures, parametrización y hooks.
   - También permite integrar plugins para ampliar sus capacidades.
   - Playwright es una herramienta de automatización de navegadores.
   - Por sí solo permite controlar páginas, navegadores y contextos.
   - pytest-playwright es un plugin que integra Playwright con Pytest.
   - Proporciona fixtures como page, context, browser y playwright.
   - También facilita la configuración de navegadores y la ejecución de tests.
   - Pytest gestiona el ciclo de ejecución de las pruebas.
   - Playwright realiza las interacciones y comprobaciones sobre el navegador.
2. ¿Qué es una fixture y qué problema resuelve?
   - Una fixture es un mecanismo de Pytest para preparar y proporcionar recursos a los tests.
   - Se define mediante el decorador @pytest.fixture.
   - Puede devolver objetos, datos o estados preparados.
   - Un test solicita una fixture declarando su nombre como argumento.
   - Pytest detecta automáticamente esa dependencia.
   - Ejecuta la fixture antes del test cuando es necesario.
   - Proporciona al test el resultado de su ejecución.
   - También puede ejecutar código de limpieza después del test.
   - Permite centralizar operaciones repetitivas.
   - Evita duplicar la preparación de recursos en múltiples tests.
   - Facilita la reutilización y el mantenimiento del framework.
   - Además, permite establecer dependencias entre recursos preparados.
3. ¿Por qué utilizar fixtures?
   - Porque ahorramos código y además el objetivo de las fixtures no es probar en sí, si no establecer unas condiciones iniciales reutilizables. También permiten controlar el ciclo de vida de los recursos y definir claramente las dependencias de cada test.
4. Diferencia entre fixture y función auxiliar
   - Una función auxiliar es una función Python convencional.
   - Se utiliza para encapsular lógica que queremos reutilizar.
   - Se ejecuta cuando la llamamos explícitamente.
   - No tiene integración especial con el ciclo de vida de Pytest.
   - Una fixture se declara utilizando @pytest.fixture.
   - Pytest la reconoce como un recurso que puede proporcionar a los tests.
   - Se solicita mediante inyección de dependencias en los argumentos.
   - Puede tener diferentes scopes de ejecución.
   - Puede depender de otras fixtures.
   - Puede gestionar la preparación y limpieza de recursos.
   - Una función auxiliar puede ser utilizada dentro de una fixture o de un test.
   - La fixture, por tanto, añade gestión de dependencias y ciclo de vida sobre la funcionalidad normal de Python.
5. Responsabilidad del test y de la fixture
   - El test debe expresar el comportamiento que queremos verificar y las assertions que determinan si se cumple. La fixture debe preparar los recursos y estados necesarios para que el test pueda concentrarse en ese comportamiento.
6. Importancia del aislamiento
   - Es importante mantener aislados los contextos para evitar falsos positivos/negativos por cruce de datos. El aislamiento no solo evita interferencias, también hace que los tests sean más independientes, repetibles y ejecutables en paralelo.
### Resumen teórico fixtures
1. Una fixture en Pytest es una función que prepara datos o recursos antes de un test y, si usa `yield`, ejecuta limpieza al terminar.
2. La inyección de dependencias funciona por nombre: Pytest resuelve parámetros de `test_*` buscando fixtures registradas, sin `import`.
3. `conftest.py` es el mecanismo de alcance local de Pytest; su visibilidad sube por el árbol de directorios, no baja a carpetas hermanas.
4. Por eso `tests/fixtures/conftest.py` no alimenta por sí solo a `tests/block_3/test.py` salvo que se registre vía `pytest_plugins` en un ancestro.
5. El scope (`function`, `module`, `session`) controla cuántas veces se instancian y destruyen las fixtures durante la sesión.
6. En Playwright, `pytest-playwright` provee `playwright`, `browser`, `context` y `page` con ciclos de vida acoplados al aislamiento del navegador.
7. Mezclar scopes incompatibles (p. ej., una fixture `session` dependiendo de `page`) rompe el aislamiento o lanza errores de alcance.
8. Para pruebas E2E rápidas y deterministas, conviene separar estado autenticado (`storage_state`) de interacciones UI por test.
9. En proyectos de aprendizaje, agrupar fixtures por dominio (`auth`, `data`, `pages`) evita `conftest.py` monolíticos difíciles de depurar.
10. Usar `pytest --fixtures tests/block_3/test.py` permite auditar qué fixtures llegan realmente al test y desde qué archivo.
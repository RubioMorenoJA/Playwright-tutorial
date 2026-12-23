## Teoría del bloque 4
### 4.1: APIRequestContext y peticiones HTTP
### Preguntas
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
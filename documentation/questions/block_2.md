## Teoría del bloque 2
### Preguntas
1. ¿Qué diferencia existe entre Locator y ElementHandle?
   - Un Locator representa una forma de localizar uno o varios elementos del DOM.
   - No es una referencia directa y permanente a un nodo concreto.
   - Playwright resuelve el locator cuando se ejecuta una operación sobre él.
   - Si el DOM cambia, puede volver a localizar el elemento actualizado.
   - Esto resulta especialmente útil en aplicaciones dinámicas.
   - Un ElementHandle, en cambio, representa una referencia a un nodo DOM concreto.
   - Si ese nodo desaparece o se sustituye, el handle puede quedar desconectado.
   - En ese caso, las operaciones sobre él pueden fallar.
   - Los locators también incorporan mecanismos de auto-waiting para las acciones compatibles.
   - Por eso, Playwright recomienda utilizar Locator para la mayoría de las interacciones de los tests.
   - ElementHandle queda reservado para situaciones específicas en las que necesitamos trabajar con una referencia concreta al nodo.
2. ¿Por qué Playwright recomienda locators basados en roles?
   - get_by_role localiza elementos utilizando su rol accesible.
   - Por ejemplo, button, textbox, link o checkbox.
   - También permite identificar el elemento mediante su nombre accesible.
   - Ese nombre puede proceder de un texto, una etiqueta o atributos ARIA.
   - Representa una forma de localizar elementos cercana a cómo los percibe un usuario de tecnologías de asistencia.
   - Reduce la dependencia de la estructura interna del DOM.
   - Evita depender de clases CSS utilizadas únicamente para aplicar estilos.
   - También hace que los tests sean más expresivos y fáciles de leer.
   - Por ejemplo, get_by_role("button", name="Guardar") describe claramente la intención.
   - Además, puede ayudar a detectar problemas de semántica y accesibilidad.
   - No siempre será el locator adecuado: dependerá de que el elemento tenga un rol y un nombre accesible apropiados.
3. ¿Qué es Strict Mode y qué problema evita?
   - StrictMode es un comportamiento que provoca un fallo si hay varios elementos que coinciden con el localizador a usar. Evita falsos positivos en los tests
4. ¿Qué diferencia existe entre un selector CSS y get_by_test_id()?
   - La robustez depende del selector concreto. Un CSS basado en un atributo estable puede ser muy robusto; un data-testid también puede dejar de funcionar si alguien lo modifica. La ventaja del data-testid es que permite establecer un identificador explícito para automatización, independiente de estilos y estructura visual.
5. ¿Cómo gestiona Playwright los elementos que aparecen dinámicamente?
   - El locator no espera simplemente a que aparezca el elemento: vuelve a resolverlo cuando ejecuta la operación. Además, las acciones aplican auto-waiting y esperan las condiciones de interacción que correspondan. \
   Hay que distinguirlo de las assertions de expect, que también reintentan durante un tiempo hasta que se cumple la condición o vence el timeout.
6. ¿Por qué un Locator puede ser más robusto que un WebElement de Selenium?
   - La diferencia esencial es:
        - En Selenium, un WebElement representa una referencia a un elemento localizado previamente.
        - En Playwright, un Locator mantiene la definición de cómo encontrar el elemento.
        - Cuando ejecutas una acción, Playwright vuelve a resolver el locator.
        - Esto reduce los problemas derivados de referencias obsoletas cuando cambia el DOM.
        - Además, integra auto-waiting en las acciones correspondientes.
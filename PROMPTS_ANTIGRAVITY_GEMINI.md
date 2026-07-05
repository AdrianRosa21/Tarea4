# Prompts para Antigravity + Google Gemini

Usá el modelo Gemini con mayor capacidad de razonamiento/código disponible en
Antigravity. Trabajá por etapas y ejecutá pruebas después de cada etapa.

## Prompt 1 — Crear el proyecto sin cambiar decisiones humanas

```text
Actúa como desarrollador Python senior y trabaja directamente en esta carpeta.
Debes construir una actividad académica con Flask llamada Transaction Lens.

IMPORTANTE: las siguientes decisiones ya fueron tomadas por el estudiante y no
debes modificarlas ni sustituirlas:
1. Esquema final: id string, amount float, currency ISO, timestamp ISO-8601 UTC,
   status SUCCESS|FAILED|PENDING y source string.
2. Fuente A: id, amount, currency, timestamp, status; amount está en unidad mayor.
3. Fuente B: transaction_id, total, currency_code, created_at, state; total está
   en centavos y debe dividirse entre 100.
4. Fuente C: ref, amount, date, result; amount contiene símbolo de moneda y puede
   usar coma o punto decimal.
5. Monedas soportadas: USD, EUR y GBP. $ se interpreta como USD.
6. Fechas sin zona se asumen UTC.
7. Inválidos se separan y conservan; no se descartan silenciosamente.
8. Duplicado = misma combinación source + id.
9. No se convierten divisas; los totales se agrupan por moneda.

Primero revisa la estructura existente y crea o completa una arquitectura
modular: normalización, validación, métricas, interfaz, configuración y pruebas.
No pongas toda la lógica en app.py. No elimines documentación ni datos de prueba.
```

## Prompt 2 — Núcleo de normalización y validación

```text
Implementa y revisa el núcleo del proyecto. Debe:
- leer una lista JSON;
- detectar la fuente por firma de campos, incluyendo registros incompletos sin
  aceptar empates ambiguos;
- convertir montos como 10050 centavos, €99,99, $1,250.50 y £1.250,50;
- normalizar alias de moneda;
- mapear estados a SUCCESS, FAILED o PENDING;
- convertir fechas a ISO-8601 UTC;
- separar inválidos con todos sus errores y el registro original;
- detectar duplicados por source + id.

Las reglas deben cargarse desde config/rules.json. Usa funciones pequeñas,
type hints, nombres descriptivos y manejo controlado de errores. Después ejecuta
pytest -q y corrige únicamente errores reales, sin cambiar las decisiones.
```

## Prompt 3 — Interfaz Flask completa

```text
Construye o mejora la interfaz Flask sin mover la lógica de negocio a las rutas.
Debe incluir:
- panel con total procesado, válidas, inválidas y porcentajes;
- conteo por estado y totales por moneda;
- carga de archivo JSON con mensajes claros;
- tabla de válidas con filtros por texto, estado, moneda, fuente, monto y fecha;
- vista de inválidas con errores, dato original e intento de normalización;
- página visible de reglas;
- exportación de válidas a CSV e inválidas a JSON;
- diseño responsive y claro, sin depender de JavaScript externo.

Prueba las rutas con el test client de Flask.
```

## Prompt 4 — Auditoría contra la rúbrica

```text
Audita todo el repositorio contra esta rúbrica:
1. funcionamiento estable y casos de error;
2. modelo normalizado sólido y consistente;
3. validación rigurosa y manejo de casos borde;
4. interfaz que permita explorar, filtrar y comprender;
5. uso de IA como apoyo con decisiones humanas explícitas;
6. código modular y documentación concisa.

No reescribas por gusto. Entrega una lista de incumplimientos concretos, corrige
los que encuentres y ejecuta:
- pytest -q
- una prueba manual con data/transactions.json
- una prueba de carga con data/transactions_valid_only.json
- una prueba de error con data/invalid_root.json

Al final indica exactamente qué comandos ejecutaste y sus resultados.
```

## Prompt 5 — Arreglo de emergencia

```text
La aplicación presenta un error. Reproduce primero el fallo, identifica la causa
raíz y aplica el cambio mínimo necesario. No cambies el esquema, las reglas del
estudiante ni la estructura modular. Ejecuta todos los tests y explica:
- causa;
- archivo y líneas modificadas;
- por qué la corrección no rompe otros requisitos.
```

## Secuencia dentro de Antigravity

1. Abrí la carpeta del proyecto.
2. Ejecutá el Prompt 1.
3. Revisá los archivos creados.
4. Ejecutá los Prompts 2 y 3.
5. En terminal: `pip install -r requirements.txt`.
6. En terminal: `pytest -q`.
7. En terminal: `python app.py`.
8. Abrí `http://127.0.0.1:5000`.
9. Probá filtros, carga, vista de errores y exportaciones.
10. Ejecutá el Prompt 4 antes de comprimir la entrega.

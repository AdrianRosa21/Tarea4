# Nota técnica — Transaction Lens

**Estudiante:** Leonel Alessandro Santamaría Aguiluz  
**Actividad:** Normalización y Exploración de Transacciones Multifuente

## Decisiones de diseño

Definí un modelo común con seis campos: `id`, `amount`, `currency`, `timestamp`,
`status` y `source`. La fuente se conserva para mantener trazabilidad. Las reglas
no están ocultas en el programa: se encuentran en `config/rules.json`, donde se
declaran firmas de fuente, mapeos de campos y estados, monedas soportadas,
símbolos, formatos de fecha y criterios de validación.

La Fuente A maneja montos en unidades mayores; la Fuente B expresa `total` en
centavos, por lo que se divide entre 100; la Fuente C utiliza montos localizados
y obtiene la moneda del símbolo. No realicé conversión entre divisas porque no se
proporcionaron tasas ni fecha de valoración. En su lugar, los totales se agrupan
por moneda. Los estados se reducen a `SUCCESS`, `FAILED` y `PENDING`. Toda fecha
se presenta en ISO-8601 UTC; una fecha sin zona se asume UTC.

Decidí no descartar silenciosamente los registros inválidos. Se separan y se
conservan con su posición, fuente detectada, errores, dato original e intento
parcial de normalización. También se detectan duplicados mediante `source + id`.
Esto permite revisar y corregir datos sin perder evidencia.

La solución está dividida en modelos, detección, parsing de montos y fechas,
normalización, validación, métricas, servicio de procesamiento e interfaz Flask.
La web permite cargar archivos, ver métricas, filtrar registros válidos,
inspeccionar errores y exportar resultados.

## Uso consciente de IA

Utilicé Gemini dentro de Antigravity como par técnico para proponer la estructura
de carpetas, revisar funciones de parsing, apoyar el HTML/CSS de Flask y generar
casos de prueba. Las decisiones del esquema, monedas, estados, fecha, criterio de
duplicado y tratamiento de inválidos fueron fijadas antes de solicitar código.

No acepté automáticamente todas las sugerencias. Se evitó mezclar monedas en un
total global, se cambió el descarte de inválidos por separación auditable, se
limitó la detección parcial de fuente para impedir clasificaciones ambiguas y se
añadieron pruebas para montos localizados, zonas horarias, duplicados, JSON con
raíz incorrecta, filtros, exportación y carga de archivos.

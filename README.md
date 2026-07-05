# Transaction Lens
## Normalización y Exploración de Transacciones Multifuente

**Autor:** Leonel Alessandro Santamaría Aguiluz  
**Tecnología:** Python + Flask  
**Interfaz:** Web interactiva

Transaction Lens lee una lista JSON con transacciones heterogéneas, detecta su
fuente, normaliza los registros a un modelo común, separa los inválidos y permite
explorar métricas, filtros y errores desde una interfaz web.

## Modelo normalizado

```json
{
  "id": "string",
  "amount": 99.99,
  "currency": "USD",
  "timestamp": "2025-03-10T14:22:00Z",
  "status": "SUCCESS | FAILED | PENDING",
  "source": "source_a | source_b | source_c"
}
```

Las decisiones completas están en `config/rules.json` y explicadas en
`DECISIONES_DEL_ESTUDIANTE.md`.

## Funciones cumplidas

- Lectura de archivos JSON.
- Detección automática de tres fuentes por firmas de campos.
- Conversión de centavos a unidades mayores.
- Parsing de montos internacionales: `99,99`, `1,250.50`, `1.250,50`.
- Normalización de monedas y estados.
- Fechas heterogéneas convertidas a ISO-8601 UTC.
- Separación auditable de registros inválidos, sin perder el dato original.
- Detección de duplicados por `source + id`.
- Métricas: total, válidas, inválidas, estados y totales por moneda.
- Interfaz Flask con panel, filtros, carga de archivos y exportación.
- Pruebas automatizadas.

## Ejecución en Windows

Abrí una terminal dentro de esta carpeta:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Abrí en el navegador:

```text
http://127.0.0.1:5000
```

También podés ejecutar `run.bat` después de instalar las dependencias.

## Pruebas

```bash
pytest -q
```

El resultado esperado es que todas las pruebas terminen en `passed`.

## Archivos de prueba

- `data/transactions.json`: combina datos válidos e inconsistencias.
- `data/transactions_valid_only.json`: tres fuentes completamente válidas.
- `data/invalid_root.json`: demuestra el control de una raíz JSON incorrecta.

Desde la interfaz se puede cargar cualquiera de los archivos `.json`.

## Estructura

```text
app.py                     Interfaz y rutas Flask
config/rules.json          Reglas, fuentes, monedas, estados y fechas
src/                       Normalización, validación, métricas y modelos
templates/                 Vistas HTML
static/styles.css          Presentación visual
data/                      Datos de prueba
tests/                     Pruebas automatizadas
NOTA_TECNICA.md            Nota breve de entrega
DECISIONES_DEL_ESTUDIANTE.md Decisiones humanas del modelo
PROMPTS_ANTIGRAVITY_GEMINI.md Evidencia del uso guiado de IA
```

## Observación sobre monedas

El sistema **no convierte entre USD, EUR y GBP**, porque no se definieron tasas
de cambio ni una fecha de valoración. Los montos se normalizan en estructura y
unidad, y los totales se presentan por moneda para no producir resultados
financieramente engañosos.

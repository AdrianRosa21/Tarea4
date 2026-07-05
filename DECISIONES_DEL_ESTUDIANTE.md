# Decisiones del estudiante

Estas decisiones deben poder explicarse durante la revisión. La IA se utilizó
para implementar y verificar, no para sustituir el criterio del modelo.

## 1. Esquema final

Cada transacción válida conserva seis campos: `id`, `amount`, `currency`,
`timestamp`, `status` y `source`. El campo `source` permite rastrear el origen y
evita perder contexto durante la normalización.

## 2. Detección de fuente

Se utilizan firmas de nombres de campos. Una coincidencia completa tiene
prioridad. Para datos incompletos se acepta la fuente con mayor coincidencia si
hay al menos dos campos y no existe empate. Un empate o una coincidencia débil se
marca como fuente desconocida.

## 3. Montos

- Fuente A: el monto ya está expresado en unidad mayor.
- Fuente B: `total` está expresado en centavos y se divide entre 100.
- Fuente C: el monto puede usar separadores locales y símbolo monetario.
- Solo son válidos montos finitos mayores o iguales a 0.01.
- No se convierten monedas usando tasas de cambio.

## 4. Monedas

Se soportan USD, EUR y GBP. Se aceptan alias definidos en el archivo de reglas.
En la fuente C la moneda se obtiene del símbolo. El símbolo `$` se interpreta
explícitamente como USD para esta actividad. Una moneda ausente, ambigua o no
soportada invalida el registro.

## 5. Estados

Los estados heterogéneos se reducen a `SUCCESS`, `FAILED` o `PENDING`. Un estado
no incluido en el mapeo se considera inválido, en vez de adivinar su significado.

## 6. Fechas

Se aceptan ISO-8601 y formatos adicionales declarados. Las fechas con zona se
convierten a UTC. Las fechas sin zona se interpretan como UTC por decisión del
proyecto, y el resultado termina en `Z`.

## 7. Inválidos y duplicados

Los registros inválidos no se eliminan: se separan con sus errores, dato original
e intento parcial de normalización. Un duplicado se define como la repetición de
la combinación `source + id`; el primero se conserva y los siguientes se marcan
como inválidos.

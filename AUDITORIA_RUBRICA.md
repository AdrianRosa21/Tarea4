# Auditoría de cumplimiento

## 1. Funcionamiento general — objetivo 2.5/2.5
- `app.py` crea una aplicación ejecutable.
- El servicio controla JSON malformado, codificación, raíz incorrecta y tipos
  inesperados.
- `tests/` verifica normalización, validación, rutas, carga y exportaciones.

## 2. Normalización y modelo — objetivo 2.5/2.5
- Modelo uniforme en `src/models.py`.
- Reglas declarativas en `config/rules.json`.
- Tres fuentes, centavos, separadores locales, monedas, estados y fechas UTC.

## 3. Validación y casos borde — objetivo 1.5/1.5
- Registros no objeto, fuente ambigua, IDs vacíos, montos inválidos, monedas no
  soportadas, fechas inválidas, estados desconocidos y duplicados.
- Los errores se acumulan y el registro original se conserva.

## 4. Interfaz — objetivo 1.5/1.5
- Dashboard, carga, métricas, filtros, vistas separadas, reglas y exportaciones.
- Interfaz responsive con navegación y mensajes de error.

## 5. Uso de IA — objetivo 1/1
- `PROMPTS_ANTIGRAVITY_GEMINI.md` muestra uso estratégico por etapas.
- `DECISIONES_DEL_ESTUDIANTE.md` delimita las decisiones humanas.
- `NOTA_TECNICA.md` explica ajustes realizados a sugerencias de IA.

## 6. Documentación y claridad — objetivo 1/1
- Responsabilidades separadas.
- Type hints, docstrings y nombres descriptivos.
- README con instalación, ejecución, pruebas y estructura.

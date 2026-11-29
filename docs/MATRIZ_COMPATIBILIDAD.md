# Matriz de compatibilidad

| Componente | Soportado | Recomendado | Criterio |
|---|---:|---:|---|
| Windows | 10/11 64 bits | 11 | Laptop personal con permisos de instalación |
| Python | 3.10 a 3.13 | 3.12 | El código se valida con sintaxis 3.10; `pip` resuelve ruedas compatibles |
| PowerShell | 5.1 o 7 | 7 | Los lanzadores `.cmd` funcionan con Windows PowerShell |
| Tesseract | 5.x | 5.x + `spa` | Obligatorio para los PDF escaneados |
| RAM | 8 GB o más | 16 GB | 8 GB en modo secuencial; más para modelos opcionales |
| Ollama | Opcional | No requerido | Solo sesiones de LLM; no interviene en el flujo B |
| GPU | Opcional | No requerida | OCR base y reglas funcionan en CPU |

## Política de dependencias

`pyproject.toml` utiliza rangos compatibles con límite de versión mayor. Esto evita depender de las versiones exactas y futuras de la VM del profesor, pero protege de cambios incompatibles. La versión exacta resuelta en cada laptop se registra con `pip freeze` después de una instalación exitosa.

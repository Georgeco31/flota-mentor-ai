# Matriz de aceptación — 17 de diciembre de 2026

La evidencia técnica se registra por ejecución. No se asigna una calificación ni se acredita el video que grabará el estudiante. Las preguntas sobre Chevrolet, Hino y JAC se ejecutaron como una consulta combinada, no como tres ejecuciones independientes.

| N.º | Criterio | Estado y evidencia |
|---|---|---|
| 1 | `create_agent` real | Verificado en código y trazas reales de producción. |
| 2 | Prompt y herramientas | `backend/app/prompt.py`, `agent.py`; tool calls reales en checkpoints. |
| 3 | Ingesta documental | 13 documentos originales, 15 fragmentos; `library-index.json`. |
| 4 | Vectores persistentes | pgvector real, 768 dimensiones por vector; mismo registro. |
| 5 | Recuperación | Siete preguntas, 7/7 documentos esperados en primera posición; `rag-evaluation.json`. |
| 6 | Citas | Tres IDs de la respuesta combinada coinciden con pasajes reales; revisión del contenido de los tres apartados. Muestra limitada. |
| 7 | Chevrolet | Consulta combinada real: NPR/NQR/FTR y límites comerciales; `acceptance-extension.json`. |
| 8 | Hino | Misma ejecución: DUTRO CITY y límites de mantenimiento. |
| 9 | Tercera marca | Misma ejecución: JAC K7 HFC 4260 manual, 550 HP y WEICHAI WP13.550A0. |
| 10 | Pieza sin respaldo | Se negó a inventar filtro exacto sin año, VIN ni motor. |
| 11 | Pronóstico real | Open-Meteo, fechas y unidades; `checkpoint-after-restart.json`. |
| 12 | Tool calling | RAG y meteorología en checkpoints reales; calculadora en traza real local. |
| 13 | Registro y login | Dos signup y dos login HTTP 200. Confirmación administrativa individual; no acredita entrega de email. |
| 14 | Dos usuarios | Seis controles reales de aislamiento; `production-isolation.json`. |
| 15 | Checkpoints | AsyncPostgresSaver en esquema privado; historial recuperado por API autenticada. |
| 16 | Reinicio | Hashes idénticos de ambos historiales tras redesplegar Render; `checkpoint-before-restart.json` y `checkpoint-after-restart.json`. |
| 17 | Gemini en nube | Respuestas RAG y meteorología en la API publicada. |
| 18 | Frontend público | Login, chat y fuentes en https://flota-mentor-ai.vercel.app. |
| 19 | Variables privadas | Auditoría heurística de árbol, índice e historial antes de push. No es una garantía absoluta de ausencia de vulnerabilidades. |
| 20 | Escritorio y móvil | Capturas auténticas en ambas vistas. |

Se verificó además continuación sobre un hilo meteorológico con dos mensajes previos: pasó a cuatro y conservó los anteriores. El primer selector tomó un hilo vacío; ese resultado se conserva como no válido, sin atribuirlo a una falla de persistencia. La cuenta docente agotó su presupuesto antes de repetir ese caso; no se reinició el contador ni se agregaron cuentas para eludirlo.

Seis controles adicionales aprobaron bloqueo de hilo ocupado, ausencia de consumo en ese rechazo, longitud máxima, CORS, token inválido y solicitud anónima. No constituyen un ensayo de carga. Veinte pruebas locales aprobaron; incluyen la conservación del índice ante una respuesta de embeddings incompleta.

La latencia observada fue 10,322 s para la consulta combinada y 9,216 s al primer token. SQL y red de las siete búsquedas: 105,03–211,71 ms. La sonda health tardó 0,392 s; esa sonda inicial no confirmó arranque en frío. Render documenta suspensión tras 15 minutos sin tráfico y reactivación aproximada de un minuto. Una prueba posterior dejó pasar 930,003 s sin tráfico propio y obtuvo HTTP 200 en 42,599 s. Los logs confirman apagado y nuevo proceso durante la ventana; después se recuperaron cuatro mensajes con la respuesta intacta y sin llamar al modelo. Véanse cold-start.json y cold-start-logs.json. Es una observación única, sin control sobre tráfico de terceros.

Se mantiene 900/150: produce 15 fragmentos, frente a 27 con 600/100 y 14 con 1200/200. Solo 900/150 se evaluó por recuperación real. Siete preguntas con vocabulario cercano al corpus no calibran el umbral 0,45 ni estiman la tasa general de alucinación.

Las dos cuentas alcanzaron su límite interno diario de cinco llamadas LLM durante las pruebas. Se renueva por fecha UTC (19:00 de Ecuador continental). Los historiales siguen disponibles. No se aumentaron límites ni se habilitó facturación.

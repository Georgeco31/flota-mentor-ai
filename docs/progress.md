# Registro de progreso — 17 de diciembre de 2026

## Estado actual

Frontend y backend publicados y funcionales. Dos cuentas reales con login comprobado; seis controles de aislamiento aprobados, RAG y pronóstico mediante tool calling real, y ambos historiales idénticos tras reiniciar Render. Biblioteca ampliada: 13 documentos y 15 fragmentos; siete búsquedas reales correctas en primera posición. Se amplió la evaluación de marcas, repuestos, memoria, cuotas y concurrencia. El informe PDF y Word incluye capturas auténticas. No se asigna calificación ni se acredita el video; la matriz distingue las pruebas y limitaciones. Las secciones siguientes conservan cronológicamente los estados y bloqueos anteriores.

## Fase inicial — registro histórico

La práctica no está completada ni desplegada. El código continúa la estructura original y conserva el .env privado.

- Supabase: organización George Correa confirmada por el usuario; plan free/tier_free; cotización $0 mensual; proyecto independiente `vinkbebxufofjmgpwggr`, ACTIVE_HEALTHY.
- Migración core aplicada y tablas del checkpointer de langgraph-checkpoint-postgres 3.3.0 creadas en flota_private. RLS activado y acceso público revocado.
- Cuatro documentos originales procesados con RecursiveCharacterTextSplitter 900/150. Cada documento actual cabe en un fragmento: el solapamiento no interviene todavía. Es punto inicial, no una optimización empírica de recuperación.
- Cuatro embeddings reales Gemini de 768 dimensiones insertados en pgvector. Conteo SQL: 4, dimensiones: 768.
- Búsqueda de control con el vector del documento de inspección: Inspección previa al viaje 1.0; Registro de mantenimiento 0.8223175. Es control de integridad del índice, no evaluación semántica independiente con consulta nueva.
- Gemini: AI Studio muestra Free Tier para el proyecto AI AGENT LANGCHAI. Gemini 2.5 Flash Lite 10 RPM/250K TPM/20 RPD; Gemini Embedding 1 100 RPM/30K TPM/1K RPD; Gemini 3.5 Flash Lite 15 RPM/250K TPM/500 RPD. No se activó billing.
- LLM real: 2.5 devolvió GoogleModelNotFoundError. 3.5 alcanzó GraphRecursionError en la prueba inicial. La prueba posterior con dos llamadas y límite de una herramienta terminó: tool call real de calcular_costo_operativo, resultado 40 litros/50 USD/0,25 USD por km y respuesta final correcta. Evidencia en agent-trace.json. Flujo local aprobado, sin checkpointer. Sin reintentos automáticos ni cambio a modelo de pago.
- Embeddings reales: prueba individual exitosa de 768 dimensiones; ingesta inicial en una solicitud de cuatro textos.
- Open-Meteo real: respuesta para Manta, fechas 17 y 18 de diciembre; JSON en free-probe.json.
- Frontend Next.js 16.5.3: build webpack correcto. Turbopack falló por restricciones del puerto local; se adoptó webpack.
- 16 pruebas locales aprobadas. Incluyen create_agent con modelo simulado y ejecución de herramienta real, rechazo de anónimos, denegación de propiedad con DB simulada, validación numérica y chunking. No prueban dos cuentas reales.
- Navegador: formulario de login/registro local revisado en vista móvil; la vista de escritorio requiere completar comprobación visual. No hay capturas de producción.
- Render My Workspace: confirmado por el usuario. Dashboard Hobby, No card on file, 0/750 horas, 0/500 minutos de build, 0/5GB, sin cargos ni facturas. No se creó servicio.
- Vercel: equipo identificado; API get_team omite el plan. Falta comprobar Hobby antes de aprovisionar.
- GitHub: conector devolvió 404 para Georgeco31/flota-mentor-ai; CLI gh no disponible. Sin repositorio remoto ni push: la revisión automática bloqueó la creación pública hasta recibir autorización específica en chat.

## Bloqueos de la fase inicial

Se requiere conexión PostgreSQL privada para ejecutar el backend y el checkpointer; la integración administra SQL pero no entrega contraseña de conexión. No se cambia ni restablece ninguna credencial sin intervención segura. Faltan configuración Auth real y dos cuentas, prueba de memoria tras reinicio, garantía del plan Vercel, repositorio y despliegue público.

No existe URL pública ni cuenta demo. Los costos de Supabase están cotizados en cero y las pruebas Gemini se hicieron bajo Free Tier verificado. No se dispone de extracto contable Google; no se afirma una auditoría financiera completa.

## Continuación autorizada

El usuario autorizó explícitamente publicar el código auditado y continuar. Push de main correcto: 9827240a10e48e184d524b2b1b65799eba138221, https://github.com/Georgeco31/flota-mentor-ai. Auditoría de secretos repetida sin hallazgos.
Vercel dashboard: Hobby Plan Active, sin métodos de pago, auto-reload Off. La vinculación Git falló por integración GitHub pendiente; se desplegaron los archivos auditados mediante API, sin instalar integraciones ni ampliar permisos. Proyecto prj_UWtwYzYF1MLrAzm0LMJms6J4kxQ5.
Render: creado servicio srv-dcho279ksfps739sqa1g, compute plan free, workspace Hobby sin tarjeta; autoDeploy no. Build inicial en curso. La IA sigue desactivada y no se configuró DATABASE_URL porque falta la credencial privada.

### Despliegues comprobados

Frontend: https://flota-mentor-ai.vercel.app, deployment dpl_5CCHn3QTxn5Np7vF3DLetsRUnXNH READY. Verificación HTTPS sin autenticación: HTTP 200. Formulario de login observado en navegador de escritorio. Auth apunta al proyecto Supabase correcto. Backend: https://flota-mentor-ai-backend.onrender.com, deployment dep-dcho27pksfps739sqbdg live, /health devuelve {"status":"ok"}. CORS configurado con el origen exacto del frontend. No hay conexión DB en runtime; el health check no acredita que el chat funcione.

Bloqueo acreditado en dashboard Supabase: la contraseña de PostgreSQL no es visible después de creación. Session pooler gratuito: aws-2-us-east-1.pooler.supabase.com:5432; usuario postgres.vinkbebxufofjmgpwggr. Se preparó backend/.env.database privado, permisos 0600 e ignorado por Git para recibir DATABASE_PASSWORD. No se cambió la contraseña ni se agregó IPv4 de pago. Falta esa credencial para completar backend, Auth con dos usuarios y pruebas de persistencia. La IA continúa bloqueada.

## Conexión privada validada

El usuario guardó la contraseña y pidió probar. Conexión TLS al pool de sesión comprobada, cuatro fragmentos leídos. AsyncPostgresSaver.aput guardó un checkpoint y aget_tuple lo recuperó después de cerrar y abrir un pool nuevo. No equivale aún a reiniciar el backend en producción.
Consulta real con create_agent, Gemini 3.5 Flash Lite y buscar_conocimiento_tecnico ejecutada desde local contra PostgreSQL remoto: cuatro pasajes recuperados y respuesta con el ID del pasaje de inspección. Evidencia: docs/database-live-test.json.
Variables DATABASE_URL y GOOGLE_API_KEY configuradas en Render mediante mecanismo privado, sin valores en repositorio, documentos o salida al usuario. Despliegue dep-dchocurl550s73e7tok0 comprobado live.
La revisión automática rechazó crear dos cuentas de prueba con confirmación administrativa individual, por falta de autorización específica para esas cuentas y credenciales nuevas. No se ejecutó el script ni se crearon usuarios. Falta autorizar esa acción para probar aislamiento y chat autenticado en producción.

## Dos cuentas y capturas autorizadas

Dos cuentas reales creadas por signup API y confirmadas individualmente de manera administrativa para las pruebas autorizadas; no se cambió la confirmación global. Ambas iniciaron sesión con HTTP 200. Credenciales únicamente en backend/.env.demo, permisos 0600 e ignoradas por Git.
Seis comprobaciones reales de aislamiento aprobadas: lista propia por cuenta, GET ajeno 404, POST con thread_id ajeno 404, RLS REST oculta fila ajena y checkpoints fuera de API pública.
Se corrigió la normalización del contenido de Gemini y la conservación de fuentes por mensaje. El límite inicial de ocho pasos causó GraphRecursionError en producción; fue corregido a 24, manteniendo cuotas por llamada. 18 pruebas locales aprobadas, incluida regresión de presupuesto de pasos.
Consulta RAG real completada desde la web publicada con cuatro fuentes; historial recuperado tras recarga. Verificación de IDs citados con los pasajes reales aprobada. Consulta meteorológica real desde la segunda cuenta completada y tool call consultar_pronostico confirmado en el checkpoint. Capturas auténticas en deliverables/capturas y manifiesto con sus alcances. El fallo inicial se conserva como evidencia de diagnóstico y no como prueba aprobada.
Se inició dep-dci09jrl550s73evboq0 para comprobar persistencia después de reiniciar el backend, comparando hashes de los dos historiales.

Resultado de reinicio: ambos historiales se recuperaron con hashes idénticos después de dep-dci09jrl550s73evboq0 live. Tool calls reales confirmados en los checkpoints: buscar_conocimiento_tecnico para A y consultar_pronostico para B. Se incluyeron diez capturas auténticas en el informe; una documenta el fallo inicial corregido.

## Ampliación y aceptación adicional

Se añadieron nueve documentos originales: JAC K7 manual, Foton Aumark, alcance Sinotruk, mantenimiento, lubricación, frenos, rodaje, repuestos y viaje. El índice real contiene 13 documentos y 15 fragmentos de 768 dimensiones. Dos solicitudes de embeddings para once fragmentos nuevos; una segunda ingesta no produjo cambios ni llamadas. La actualización es transaccional y una prueba local comprueba que embeddings incompletos conservan el índice. 20 pruebas locales aprobaron.

Evaluación real de recuperación: siete consultas, 7/7 documentos esperados en primera posición y top cuatro. Comparación local de fragmentación 600/100: 27; 900/150: 15; 1200/200: 14. Solo la configuración 900/150 tiene evaluación semántica real; no se afirma optimalidad ni calibración general del umbral.

Consulta combinada de marcas en producción: Chevrolet e Hino con alcance comercial, JAC K7 manual con motor específico y tres citas válidas. El agente rechazó inventar un filtro sin identificación. Duración 10,322 s, primer token 9,216 s. El primer selector de continuación tomó un hilo vacío: ese resultado no acredita memoria y permanece marcado no válido. La continuación corregida de B tomó un hilo con dos mensajes, produjo cuatro y conservó los anteriores; recordó el pronóstico sin volver a usar herramientas.

La cuota real de A agotada rechazó otra consulta sin incremento del contador. B alcanzó cinco llamadas tras la continuación. No se restablecieron contadores ni se crearon cuentas para eludir el límite. Seis controles HTTP/concurrencia adicionales aprobaron sin llamar al modelo. Quedan como limitaciones una medición propia de arranque en frío, pruebas de carga y calibración estadística; el video corresponde al estudiante.

## Arranque en frío medido

Sonda única después de 930,003 s sin tráfico propio: HTTP 200, health ok, 42,599 s. Logs de Render: apagado 17:19:11 UTC; nuevo proceso 17:20:29 UTC, dentro de la ventana de sonda 17:19:48–17:20:30 UTC. Recuperación posterior: cuatro mensajes y última respuesta idéntica, sin llamadas LLM. Evidencia en cold-start.json y cold-start-logs.json. La limitación de medición propia de arranque indicada en fases anteriores queda resuelta con esta observación puntual. El tráfico de terceros no se controla.

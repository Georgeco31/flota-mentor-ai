# Flota Mentor AI

Asistente educativo en español para consultas sobre transporte de carga en Ecuador. Práctica N.º 3, Ingeniería de Software, Universidad Laica Eloy Alfaro de Manabí. Autor: George Albert Correa Quiroz.

**Publicado y probado con RAG, pronóstico, dos usuarios aislados y memoria PostgreSQL.** La biblioteca ampliada contiene 13 documentos y 15 fragmentos; siete búsquedas reales recuperaron el documento esperado en primera posición. Una consulta combinada verificó Chevrolet, Hino y JAC, con citas y negativa a inventar un filtro sin identificar el vehículo. La [matriz de aceptación](docs/acceptance-matrix.md) distingue lo ejecutado y sus límites. El video lo grabará el estudiante; no se asigna una calificación. Consulte [el registro de evidencias y bloqueos](docs/progress.md).

## Objetivo y alcance

Reunir información documental trazable, pronósticos y estimaciones operativas en conversaciones privadas. Las fichas comerciales no se presentan como manuales de reparación. El contenido no certifica que un vehículo sea seguro para circular.

## Arquitectura implementada en código

```mermaid
flowchart LR
 U[Next.js / React / TypeScript / Tailwind] -->|JWT y SSE| B[FastAPI]
 U --> A[Supabase Auth]
 B -->|Verificar identidad| A
 B --> L[LangChain create_agent]
 L --> G[Gemini Free Tier]
 L --> T[Herramientas]
 T --> W[Open-Meteo]
 T --> V[Supabase PostgreSQL pgvector]
 L --> C[AsyncPostgresSaver]
 C --> V
```

Despliegue activo: Vercel Hobby para frontend y Render Free para backend. Frontend público: https://flota-mentor-ai.vercel.app. Backend: https://flota-mentor-ai-backend.onrender.com/health. Ambos responden, la conexión PostgreSQL está configurada; el health check no valida RAG ni memoria. Supabase contiene el índice inicial.

## Estructura

- `backend/app`: API, agente, herramientas, ingesta, migración y configuración.
- `backend/migrations`: tablas, RLS y pgvector.
- `backend/tests`: pruebas locales.
- `frontend/app`: interfaz, autenticación, streaming SSE y navegación.
- `data/library`: textos originales y metadatos JSON.
- `scripts`: auditoría y pruebas limitadas de servicios gratuitos.
- `docs`: evidencias, política económica y guion del video.

## Instalación local

Python 3.14 fue usado en la prueba. Node y npm deben estar instalados. Desde la raíz:

```sh
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
npm ci --prefix frontend
```

Las dependencias Python están fijadas en requirements.txt y las de frontend en package-lock.json. Los archivos `.env.example` enumeran las variables. Mantener `backend/.env` y `frontend/.env.local` privados.

Backend: `GOOGLE_API_KEY`, `GEMINI_LLM_MODEL=gemini-3.5-flash-lite`, `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `FRONTEND_URL`, `APP_ENV` y `GOOGLE_FREE_TIER_VERIFIED`. El último permanece false hasta validar la cuenta y completar los controles de despliegue. La clave de Google nunca se envía al navegador.

Frontend: `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`. Solo admite clave publicable, nunca service_role.

## Supabase, memoria y seguridad

Crear un proyecto independiente Free. Usar conexión directa o pool en modo sesión para advisory locks y AsyncPostgresSaver; el modo transacción no conserva el estado de sesión y no es apropiado para los locks de este backend. Psycopg desactiva prepared statements con prepare_threshold=None. DATABASE_URL exige sslmode=require. El pool local limita a cuatro conexiones.

```sh
cd backend
.venv/bin/python -m app.migrate
.venv/bin/python -m app.ingest --dry-run
.venv/bin/python -m app.ingest
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

La migración crea tablas LangGraph mediante setup(). Los checkpoints viven en flota_private, sin permisos del navegador. Las conversaciones tienen RLS por auth.uid(). El backend valida tokens consultando Supabase Auth y verifica user_id e id antes de acceder a cualquier checkpoint. No acepta un thread_id sin propiedad comprobada. Hay registro/login/logout en interfaz, validado con dos cuentas reales de prueba, confirmadas individualmente por administración.

## Documentación y RAG

Textos Markdown o PDF locales con archivo JSON de igual nombre. Se normalizan saltos de línea y espacios finales; RecursiveCharacterTextSplitter usa 900 caracteres y 150 de solapamiento con prioridad para secciones y párrafos. Se conserva título, URL, marca, modelo, año, motor, sistema, sección, fecha y hash; desconocidos permanecen null. Identificador SHA-256 estable por documento, versión y posición. La ingesta sustituye atómicamente la versión anterior y omite documentos sin cambios.

Gemini Embedding 1 genera 768 dimensiones. Documentos usan aembed_documents y consultas aembed_query. Se busca por distancia coseno en pgvector, hasta cuatro pasajes con similitud mínima 0,45, umbral inicial pendiente de calibración. La UI muestra pasajes recuperados por el servidor, no una lista de enlaces inventada por el LLM. La prueba real verifica que los IDs citados pertenecen a los pasajes recuperados; la evaluación semántica amplia y la calibración del umbral siguen pendientes.

Fuentes consultadas el 17 de diciembre de 2026:

- [Chevrolet Ecuador](https://www.chevrolet.com.ec/camiones-y-buses): denominaciones NPR 815 EIII, NQR 915 EIII, FTR 1624 EIII. El índice solo recoge alcance comercial e identificación.
- [Hino Mavesa](https://hinomavesa.com.ec/): denominaciones DUTRO CITY 514, 616, 716 C y 816 C. Sin intervalos ni números de pieza.
- [FMCSA Safety Planner 6.3.4](https://csa.fmcsa.dot.gov/SafetyPlanner/MyFiles/SubSections.aspx?ch=23&sec=68&sub=166): inspección general, como referencia educativa estadounidense, sin atribuirle vigencia legal en Ecuador.

La ampliación incorpora mantenimiento preventivo, motor/lubricación, frenos, neumáticos/dirección/suspensión, repuestos y preparación de viaje, junto con registros y relevos. JAC K7 HFC 4260 manual 550 HP cuenta con síntesis de ficha técnica; Foton Aumark S 8.0 Ton conserva alcance comercial. Sinotruk dispone de una nota de series ofertadas y exclusión de datos mecánicos insuficientes. No se redistribuyen manuales protegidos ni se atribuyen catálogos de piezas inexistentes. Véase [investigación y fuentes](docs/research/sources-2026-12-17.md).

## Herramientas y ejecución

`create_agent` usa un system prompt español propio, herramientas con @tool y AsyncPostgresSaver. `buscar_conocimiento_tecnico` recupera datos de pgvector; `consultar_pronostico` consulta hoy y mañana en seis ciudades ecuatorianas; `calcular_costo_operativo` estima litros, USD y costo por km con valores explícitos.

Cada llamada LLM y embedding reserva contador persistente atómicamente: 20 al día globales, 2 por minuto y 5 por usuario/día, separados por tipo. Intentos fallidos cuentan. Sin reintentos automáticos. Recursión máxima 24, ejecución máxima 90 segundos, salida 512 tokens. Una prueba real de lock desde una segunda conexión comprobó rechazo del hilo ocupado sin invocar al proveedor; no es una prueba de carga. La cuota real agotada produjo error controlado sin aumentar el contador.

## Frontend

```sh
npm run dev --prefix frontend
npm run build --prefix frontend
npm run typecheck --prefix frontend
```

Tema Monochrome Dark, navegación adaptable, formularios con labels, estados de error, SSE e indicadores de herramientas. Webpack evita el fallo de Turbopack observado en este entorno.

## Pruebas y despliegue

```sh
cd backend
.venv/bin/python -m pytest -q
```

20 pruebas locales aprobadas, incluida conservación del índice ante embeddings incompletos. `docs/free-probe.json` acredita embeddings y meteorología reales; `docs/llm-probe.json` registra el fallo inicial de recursión y `docs/agent-trace.json` la prueba posterior exitosa con tool calling real. Las pruebas reales adicionales acreditan RAG y pronóstico en producción, seis controles de aislamiento y recuperación idéntica de ambos historiales tras reiniciar Render; véanse `docs/production-chat-tests.json`, `docs/production-isolation.json` y `docs/checkpoint-after-restart.json`. Las pruebas simuladas se mantienen diferenciadas.

Antes del push: `backend/.venv/bin/python scripts/audit_secrets.py`. El detector revisa árbol, índice e historial y bloquea binarios sin revisión. No publicar .env ni datos de usuarios.

Render está desplegado con conexión PostgreSQL privada, claves, origen CORS exacto y modelo comprobado. `render.yaml` documenta el servicio; autoDeploy permanece desactivado. Debe mantenerse plan free sin tarjeta. La instancia se duerme tras inactividad; no hay disponibilidad continua garantizada. Configurar Supabase Auth con la URL definitiva y confirmar correos sin desactivar seguridad global. No usar disco local para sesiones.

## Limitaciones y entrega académica

La biblioteca inicial ampliada cubre los temas educativos previstos con límites por fuente. La calibración estadística del umbral, las pruebas de carga y la evaluación estadística de alucinaciones no están acreditadas; no se inventan resultados para cerrar la rúbrica. Las dos cuentas de prueba existen; sus credenciales se entregan exclusivamente en el archivo local privado `backend/.env.demo`. El informe PDF y el Word editable están en `deliverables/Informe-Flota-Mentor-AI.pdf` y `deliverables/Informe-Flota-Mentor-AI.docx`, con capturas auténticas y evaluación ampliada. El generador reproducible es `scripts/build_evidence_report.py`; los artefactos y capturas permanecen fuera del repositorio. El informe documenta lo comprobado y las limitaciones, sin afirmar finalización integral de la rúbrica. El estudiante grabará el video conforme a docs/video-script.md; no se generó video.

## Evaluación ampliada

`docs/rag-evaluation.json` registra 7/7 documentos esperados en primera posición. La comparación de fragmentación 600/100, 900/150 y 1200/200 produjo 27, 15 y 14 fragmentos; solo 900/150 se indexó y evaluó por recuperación. El conjunto es pequeño y cercano al corpus; el umbral 0,45 sigue siendo provisional.

La consulta combinada de producción tardó 10,322 s y el primer token llegó a 9,216 s. Las consultas SQL, con red desde el equipo local, tardaron 105,03–211,71 ms. `docs/acceptance-extension.json` conserva el error de selección del primer hilo vacío y la continuación corregida de un hilo real con cuatro mensajes finales. `docs/runtime-controls.json` acredita seis controles HTTP y de concurrencia adicionales, sin llamadas LLM.

La ingesta agrupa hasta ocho fragmentos cortos por solicitud, reserva cuota antes de cada petición y actualiza en una transacción después de validar todos los vectores. La segunda ejecución real no modificó documentos ni consumió embeddings. Los cambios de metadatos sin cambios de texto se actualizan sin regenerar vectores; una prueba local comprueba este caso. No se repite la indexación si los hashes no cambiaron.

Las dos cuentas de prueba agotaron hoy su límite de cinco llamadas LLM. El contador se renueva con la fecha UTC, a las 19:00 de Ecuador continental. Se puede iniciar sesión y abrir historiales mientras las consultas nuevas permanezcan limitadas. No se incrementó el límite ni se crearon cuentas adicionales.

La sonda tras 930,003 segundos sin tráfico propio tardó 42,599 s y devolvió HTTP 200. Los logs confirman cierre de la instancia anterior y arranque de un proceso nuevo. Después se recuperaron cuatro mensajes con la respuesta anterior intacta, sin llamadas LLM. Evidencias: `docs/cold-start.json` y `docs/cold-start-logs.json`. Es una medición puntual; no una garantía de disponibilidad.

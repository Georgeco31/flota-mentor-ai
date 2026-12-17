# Guion de grabación — máximo 3 minutos

**Estado:** aplicación publicada y pruebas reales registradas. Grabar después de que se renueve la cuota de la cuenta demo (19:00 de Ecuador continental); cada consulta con herramienta suele consumir dos llamadas LLM. Iniciar el backend con antelación si Render lo suspendió por inactividad. Las credenciales están únicamente en el archivo privado backend/.env.demo.

0:00–0:20. Presentarme: «Soy George Albert Correa Quiroz, estudiante de Ingeniería de Software de la ULEAM. Flota Mentor AI ayuda a consultar información educativa para el transporte de carga en Ecuador». Abrir https://flota-mentor-ai.vercel.app/.

0:20–1:00. Iniciar sesión y preguntar «¿Qué debo revisar antes del viaje?». Mostrar la ejecución de buscar_conocimiento_tecnico y abrir los pasajes recuperados. Explicar que se usan embeddings y PostgreSQL pgvector, con límites sobre la documentación disponible.

1:00–1:35. Preguntar «Pronóstico para mañana en Manta». Mostrar consultar_pronostico, fecha, unidades y Open-Meteo. Aclarar que se trata de un pronóstico.

1:35–2:05. Crear otra conversación, volver a la primera y mostrar su recuperación. Recargar la página. La persistencia tras reiniciar Render ya se comprobó con hashes idénticos; no es necesario reiniciar durante la grabación.

2:05–2:40. Cerrar sesión y entrar con la segunda cuenta. Mostrar que la lista cambia y mencionar las pruebas HTTP 404 del informe para solicitudes a conversaciones ajenas. No mostrar contraseñas ni tokens.

2:40–2:55. Explicar: «No sustituye una revisión profesional, no inventa repuestos y opera con cuotas gratuitas. El video muestra únicamente resultados comprobados».

Si la cuota del día no alcanza para repetir consultas, mostrar las respuestas e historiales reales ya guardados y explicarlo; no presentarlos como una ejecución nueva. El guion no requiere mostrar contraseñas, tokens ni el panel privado de base de datos.

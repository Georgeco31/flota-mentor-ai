# Validacion de la base local

17 de diciembre de 2026:

- Entorno virtual Python creado; dependencias instaladas, versiones fijadas en requirements.txt y pip check correcto.
- Seis pruebas de seguridad correctas: secreto excluido de repr, modelos no aprobados rechazados,
  limites superiores rechazados, carga local por ruta absoluta sin sobrescribir variables,
  ausencia de lectura .env en Render y bloqueo incondicional de la ruta IA.
- Archivo backend/.env con permisos 0600, ignorado por Git y no rastreado.
- Comprobacion de presencia: clave presente en el archivo privado; valor nunca mostrado.
- Auditoria sin hallazgos y hook pre-push ejecutado correctamente.
- Auditor probado en repositorio temporal: permite archivos limpios y bloquea tanto una clave sintetica
  como un archivo .env agregado a Git. Ninguna clave real se usa como fixture.
- Sin llamadas a Gemini, sin creacion de recursos, sin commits, sin remoto ni push.

No valida autenticidad de la clave, facturacion, cuota de las cuentas ni funcionamiento remoto.
Limites operativos por usuario y globales, autenticacion y cliente Gemini pendientes del desarrollo funcional.

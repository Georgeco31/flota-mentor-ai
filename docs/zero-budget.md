# Politica de presupuesto cero

Fecha de consulta documental: 17 de diciembre de 2026. Son condiciones publicadas,
no una verificacion de la cuota ni facturacion de las cuentas del usuario.

| Componente | Disponibilidad publicada | Condicion para continuar |
| --- | --- | --- |
| LLM: gemini-2.5-flash-lite | Entrada y salida estandar gratis en Free Tier | Comprobar proyecto Free Tier, sin facturacion, y RPM/TPM/RPD disponibles |
| Embeddings: gemini-embedding-001 | Entrada de texto estandar gratis en Free Tier | Verificar su cuota propia, separada del LLM |
| Supabase Free | $0/mes; hasta 2 proyectos activos; 500 MB de base de datos | Comprobar organizacion Free y espacio disponible sin modificar proyectos existentes |
| Render web Free | Instancia gratuita; 750 horas/mes compartidas en workspace | Verificar ausencia de metodo de pago, cuotas y extras antes de creacion |
| Vercel Hobby | Plan gratuito con limites incluidos y pausas al excederlos | Confirmar Hobby y elegibilidad de uso antes de crear frontend |

Fuentes oficiales consultadas:

- [Precio LLM](https://ai.google.dev/gemini-api/docs/pricing#gemini-2.5-flash-lite).
- [Precio embeddings](https://ai.google.dev/gemini-api/docs/pricing#gemini-embedding).
- [Facturacion Gemini](https://ai.google.dev/gemini-api/docs/billing).
- [Cuotas Gemini](https://ai.google.dev/gemini-api/docs/rate-limits): limites por proyecto, no por clave; consultar la cuota real en AI Studio.
- [Supabase Free](https://supabase.com/pricing): proyectos pausados tras una semana de inactividad.
- [Render Free](https://render.com/docs/free): suspension tras agotar horas; reposo tras 15 minutos; disco efimero.
- [Vercel Hobby](https://vercel.com/docs/plans/hobby).
- [Secretos Render](https://render.com/docs/configure-environment-variables).
- [Blueprint y sync:false](https://render.com/docs/blueprint-spec#prompting-for-secret-values).

Render documenta cargos adicionales por excesos de transferencia si existe un metodo de pago,
y por minutos de build salvo limite de gasto aplicable. Con ausencia de metodo de pago documenta suspension
por exceso de transferencia. No basta con seleccionar `plan: free` para certificar cero gasto en una cuenta existente.
No crear recursos hasta comprobar estas condiciones. Render advierte que sus instancias Free no se recomiendan
para aplicaciones de produccion. Para la practica puede servir una demostracion con suspensiones y arranque en frio;
una disponibilidad continua garantizada no esta cubierta gratuitamente por este plan.

No habilitar facturacion, tarjetas, pruebas de pago, creditos, upgrades, autoscaling ni servicios adicionales.
No usar proxies de pago, AI Gateway, grounding, caching facturable o cambios automaticos de modelo/proveedor.
Ante falta de cuota, devolver 429/503 controlado sin exponer respuestas crudas del proveedor y sin reintentos automaticos.
Fallar de forma cerrada si la verificacion de cuotas o el almacen compartido de limites no estan disponibles.
Cada llamada de embeddings y cada generacion deben reservar cuota atomicamente antes de llamar al proveedor;
incluir ingestion de documentos y llamadas fallidas en el presupuesto, y limitar concurrencia, tokens y tamano de carga.
Usar usuario autenticado validado en backend; un identificador enviado por el navegador no acredita identidad.
No registrar cuerpos de consultas, respuestas, cabeceras de autenticacion, configuraciones ni excepciones crudas del SDK.
En Free Tier Google indica uso de contenido para mejorar productos: no enviar secretos ni datos sensibles.

Verificaciones pendientes: cuenta Google y cuota de ambos modelos, planes y capacidad de Supabase/Vercel,
metodo de pago y cuotas de Render, introduccion privada de la clave y rubrica.
No se han realizado llamadas Gemini ni creado recursos remotos.
Alternativa inmediata gratuita: desarrollo local con IA desactivada y pruebas simuladas.
Si no hay cuota de embeddings, evaluar embeddings locales de codigo abierto antes de integrarlos,
segun la rubrica y capacidad del equipo; no cambiar a un servicio de pago.

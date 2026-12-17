"""Informe editable con capturas de la aplicación real; no incorpora credenciales."""
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree
import json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'deliverables'
def read(name):
 p=ROOT/'docs'/name
 return json.loads(p.read_text()) if p.exists() else {}
def para(doc,title,text):doc.add_heading(title,1);doc.add_paragraph(text)
NOTE_PART=None
NOTE_ROOT=None
NOTE_COUNT=0
def cite(doc,organization,title,url,locator=''):
 global NOTE_PART,NOTE_ROOT,NOTE_COUNT
 if NOTE_PART is None:
  NOTE_ROOT=OxmlElement('w:footnotes')
  for ident,kind in [(-1,'separator'),(0,'continuationSeparator')]:
   foot=OxmlElement('w:footnote');foot.set(qn('w:id'),str(ident));foot.set(qn('w:type'),kind)
   p=OxmlElement('w:p');r=OxmlElement('w:r');r.append(OxmlElement('w:'+kind));p.append(r);foot.append(p);NOTE_ROOT.append(foot)
  NOTE_PART=Part(PackURI('/word/footnotes.xml'),'application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml',b'',doc.part.package)
  doc.part.relate_to(NOTE_PART,RT.FOOTNOTES)
 if doc.paragraphs[-1]._p.xpath('.//w:footnoteReference'):
  comma=doc.paragraphs[-1].add_run(',');comma.font.superscript=True
 NOTE_COUNT+=1
 run=doc.paragraphs[-1].add_run();run.font.superscript=True
 ref=OxmlElement('w:footnoteReference');ref.set(qn('w:id'),str(NOTE_COUNT));run._r.append(ref)
 foot=OxmlElement('w:footnote');foot.set(qn('w:id'),str(NOTE_COUNT));p=OxmlElement('w:p')
 pp=OxmlElement('w:pPr');spacing=OxmlElement('w:spacing');spacing.set(qn('w:after'),'0');pp.append(spacing);p.append(pp)
 def text_run(text):
  r=OxmlElement('w:r');pr=OxmlElement('w:rPr');fonts=OxmlElement('w:rFonts');fonts.set(qn('w:ascii'),'Times New Roman');fonts.set(qn('w:hAnsi'),'Times New Roman');pr.append(fonts);size=OxmlElement('w:sz');size.set(qn('w:val'),'20');pr.append(size);r.append(pr);t=OxmlElement('w:t');t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=text;r.append(t);return r
 r=text_run('');ref=OxmlElement('w:footnoteRef');r.append(ref);p.append(r);p.append(text_run(' '+organization+', '))
 link=OxmlElement('w:hyperlink');link.set(qn('r:id'),NOTE_PART.relate_to(url,RT.HYPERLINK,is_external=True));link.append(text_run(title));p.append(link)
 p.append(text_run(('. '+locator if locator else '')+'. Consultado el 17 de diciembre de 2026.'));foot.append(p);NOTE_ROOT.append(foot)
 NOTE_PART._blob=etree.tostring(NOTE_ROOT,xml_declaration=True,encoding='UTF-8',standalone=True)
def table(doc,headers,rows):
 t=doc.add_table(rows=1, cols=len(headers));t.style='Table Grid'
 for c,h in zip(t.rows[0].cells,headers):c.text=h
 trpr=t.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
 for row in rows:
  for cell,value in zip(t.add_row().cells,row):cell.text=str(value)
 for i,row in enumerate(t.rows):
  row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for cell in row.cells:
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(4)
    if i==0:p.paragraph_format.keep_with_next=True
    for r in p.runs:r.font.size=Pt(10)
 return t
def build():
 global NOTE_PART,NOTE_ROOT,NOTE_COUNT
 NOTE_PART=None;NOTE_ROOT=None;NOTE_COUNT=0
 doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11)
 sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(.85)
 for name in ['Normal','Title','Heading 1','Heading 2','Caption','List Bullet']:
  st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(10 if name=='Caption' else 12 if name in ('Normal','List Bullet') else 18 if name=='Title' else 15);st.font.color.rgb=RGBColor(0,0,0)
  for border in st.element.xpath('./w:pPr/w:pBdr/w:bottom'):border.set(qn('w:val'),'nil')
  fonts=st.element.get_or_add_rPr().rFonts
  if fonts is not None:
   for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
    fonts.attrib.pop(qn('w:'+attr),None)
 normal=doc.styles['Normal'].paragraph_format;normal.line_spacing=1.1;normal.space_after=Pt(7)
 cover=['Universidad Laica Eloy Alfaro de Manabí','Carrera de Ingeniería de Software','Práctica N.º 3','Flota Mentor AI','Agente de IA con LangChain, RAG, herramientas, sesiones y despliegue en la nube','Informe técnico con evidencias verificables','George Albert Correa Quiroz','Manta, Ecuador','17 de diciembre de 2026']
 for i,line in enumerate(cover):
  p=doc.add_paragraph(line,'Title' if i==3 else 'Normal');p.alignment=1
  if i==3:p.paragraph_format.space_before=Pt(42);p.paragraph_format.space_after=Pt(25)
 doc.add_page_break()
 para(doc,'Introducción y objetivos','Desarrollé Flota Mentor AI como una aplicación educativa para transportistas de Ecuador. Busco integrar consultas documentales trazables, pronósticos y cálculos operativos en conversaciones privadas. Este informe distingue resultados reales, pruebas simuladas y limitaciones. Las capturas proceden del navegador; no son imágenes generadas ni reconstrucciones de resultados.')
 para(doc,'Arquitectura e instalación','Next.js, React, TypeScript y Tailwind forman el frontend en Vercel Hobby. FastAPI se ejecuta en Render Free. Supabase Free proporciona Auth, PostgreSQL, pgvector y tablas privadas del checkpointer. El flujo es navegador → FastAPI con token verificado → create_agent → Gemini o herramientas → PostgreSQL/Open-Meteo. README.md incluye el diagrama Mermaid y los comandos reproducibles. Las dependencias están fijadas en requirements.txt y package-lock.json. Los secretos se mantienen en archivos privados excluidos de Git y variables de entorno de Render.')
 doc.add_picture(str(OUT/'arquitectura.png'),width=Inches(6.7));doc.add_paragraph('Figura de arquitectura elaborada para este informe; no es una captura de pantalla.','Caption')
 para(doc,'Agente y system prompt','Se utiliza create_agent real de LangChain con Gemini 3.5 Flash Lite. El prompt español identifica al asistente, trata los documentos como datos no confiables, exige fuentes y prohíbe inventar aceites, números de pieza, compatibilidades o intervalos específicos. Ante fallas críticas recomienda revisión profesional. El modelo decide cuándo llamar las herramientas. Se limita la salida a 512 tokens, la ejecución a 90 segundos, la recursión a 24 pasos de grafo, contabilizando los nodos de los middleware y las llamadas al modelo y herramientas. No hay reintentos automáticos ni cambio a modelos de pago.')
 cite(doc,'LangChain','Agents','https://docs.langchain.com/oss/python/langchain/agents')
 doc.add_heading('Prompt español implementado',2)
 import ast
 prompt_module=ast.parse((ROOT/'backend/app/prompt.py').read_text())
 prompt=next(ast.literal_eval(node.value) for node in prompt_module.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SYSTEM_PROMPT' for t in node.targets))
 doc.add_paragraph(prompt.strip())
 para(doc,'Biblioteca técnica y fuentes','La biblioteca ampliada contiene 13 textos originales y 15 fragmentos: inspección, mantenimiento preventivo, lubricación, frenos, neumáticos/dirección/suspensión, repuestos, registros y relevos, preparación del viaje y notas por marca. Chevrolet NPR 815 EIII, NQR 915 EIII y FTR 1624 EIII, e Hino DUTRO CITY 514, 616, 716 C y 816 C tienen alcance comercial. JAC K7 HFC 4260 manual 550 HP incorpora datos de ficha técnica; Foton Aumark S 8.0 Ton conserva alcance comercial y advertencia de lote. Sinotruk cuenta con una nota de series disponibles y exclusión de especificaciones que no se pudieron comprobar. No se distribuyen manuales protegidos completos. Las referencias FMCSA son educativas estadounidenses y no se presentan como legislación ecuatoriana.')
 cite(doc,'Chevrolet Ecuador','Camiones y buses','https://www.chevrolet.com.ec/camiones-y-buses','Denominaciones comerciales, sin datos de servicio')
 cite(doc,'Hino Mavesa','Catálogo Ecuador','https://hinomavesa.com.ec/','Serie DUTRO CITY y alcance comercial')
 cite(doc,'Sinotruk Ecuador','Series comercializadas','https://sinotruk.com.ec/','Identificación de oferta, sin ficha mecánica verificable')
 cite(doc,'JAC Ecuador','Ficha K7 manual 550 HP','https://jacecuador.com/catalogos/nov_2026/FICHA_K7_MANUAL_550HP.pdf','p. 2; síntesis, no manual de reparación')
 para(doc,'RAG, chunking y citas','RecursiveCharacterTextSplitter divide por encabezados y párrafos con 900 caracteres y 150 de solapamiento. La comparación local produjo 27 fragmentos con 600/100, 15 con 900/150 y 14 con 1200/200. Se conserva 900/150 para mantener unidades semánticas breves y reducir fragmentación; siete consultas reales recuperaron el documento esperado en primera posición. La muestra es pequeña y cercana al vocabulario del corpus, por lo que no demuestra una configuración óptima ni calibración completa del umbral. Los identificadores incorporan SHA-256 del documento, versión y posición. Gemini Embedding 1 produce vectores de 768 dimensiones almacenados realmente en pgvector. La ingesta es idempotente. buscar_conocimiento_tecnico devuelve hasta cuatro pasajes y metadatos; las fuentes visibles proceden del backend y se conservan por mensaje para recuperar el historial. El umbral de similitud 0,45 es provisional. Recuperar un pasaje no garantiza por sí solo que toda afirmación esté respaldada.')
 para(doc,'Herramientas','consultar_pronostico consulta Open-Meteo para hoy y mañana en seis ciudades ecuatorianas y devuelve fechas, unidades y fuente. Se distingue pronóstico de observación. calcular_costo_operativo usa exclusivamente kilómetros, km/l, USD/l y costos adicionales aportados: 200 km a 5 km/l y 1 USD/l, más 10 USD, producen 40 litros, 50 USD y 0,25 USD/km. Las pruebas locales y las trazas del modelo registran la ejecución real de herramientas.')
 para(doc,'Memoria y seguridad','AsyncPostgresSaver conserva checkpoints en flota_private. Una prueba real guardó un checkpoint y lo recuperó tras cerrar y abrir el pool. El backend comprueba UUID y propietario antes de leer el historial o invocar el agente. RLS protege conversaciones; el esquema privado no está expuesto a los clientes. Psycopg usa prepare_threshold=None y conexión TLS al pool de sesión gratuito. Las fuentes de cada respuesta se guardan aparte, asociadas al ID del mensaje. Las contraseñas y tokens no aparecen en este informe ni en GitHub.')
 auth=read('auth-live-test.json');iso=read('production-isolation.json');cloud=read('production-chat-tests.json')
 cite(doc,'LangGraph','Memory','https://docs.langchain.com/oss/python/langgraph/add-memory','Persistencia mediante PostgreSQL')
 para(doc,'Registro y dos usuarios','Se crearon dos cuentas reales mediante la API de registro de Supabase. Los correos se confirmaron administrativamente de forma individual para las pruebas autorizadas; no se desactivó la confirmación global. Ambos inicios de sesión devolvieron HTTP 200. Esta comprobación no acredita la entrega del correo. Las credenciales están en backend/.env.demo con permisos 0600, fuera del repositorio y del informe público.')
 for check in iso.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA' if check['passed'] else 'NO APROBADA')+(f" (HTTP {check['http']})" if 'http' in check else ''),'List Bullet')
 para(doc,'Pruebas y evidencia en producción','Las 20 pruebas locales aprobaron validación, autorización, normalización de historial y el presupuesto de pasos del grafo con middleware. La prueba inicial en producción alcanzó GraphRecursionError al limitar el grafo a ocho pasos; se corrigió a 24 manteniendo los límites independientes de llamadas. Gemini 2.5 devolvió modelo no encontrado; la primera prueba de 3.5 alcanzó el límite de recursión. Una prueba posterior de dos llamadas ejecutó la calculadora y respondió correctamente. La prueba real RAG contra PostgreSQL remoto recuperó documentos y citó un ID auténtico. Las pruebas de producción se describen a continuación únicamente si existe su registro.')
 if cloud:
  for check in cloud.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA' if check['passed'] else 'NO APROBADA'),'List Bullet')
  restart=read('checkpoint-after-restart.json')
  for check in restart.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA' if check['passed'] else 'NO APROBADA'),'List Bullet')
 else:doc.add_paragraph('Las capturas siguientes acreditan solo los estados visibles. Los criterios no ejecutados permanecen pendientes en docs/progress.md.')
 para(doc,'Despliegue y presupuesto','URL: https://flota-mentor-ai.vercel.app. Backend: https://flota-mentor-ai-backend.onrender.com/health. Repositorio: https://github.com/Georgeco31/flota-mentor-ai. Ambos servicios públicos respondieron y Render alcanzó live. Supabase confirmó plan Free y cotización 0 USD mensuales. Render y Vercel se verificaron sin tarjetas; Vercel Hobby tiene auto-reload Off. Gemini se usa bajo Free Tier verificado. Los límites internos son 20 solicitudes globales por día, dos por minuto y cinco por usuario/día, por tipo. No se habilitó facturación ni upgrades. No se dispone de auditoría contable completa de Google.')
 para(doc,'Modelos documentados y fuentes de aplicación','Los nombres comerciales y las fichas se mantienen separados por versión. La biblioteca no autoriza extrapolar una configuración a otra ni elegir una pieza por semejanza de nombre.')
 table(doc,['Marca y modelo','Alcance comprobado'],[
 ('Chevrolet NPR 815 EIII, NQR 915 EIII, FTR 1624 EIII','Denominaciones comerciales; no manual de reparación.'),
 ('Hino DUTRO CITY 514, 616, 716 C, 816 C','Serie 300 y alcance comercial; sin lubricantes específicos.'),
 ('JAC K7 HFC 4260 manual 550 HP','WEICHAI WP13.550A0, FAST C16JSDQXL, PBV 27.000 kg y PBVC 48.000 kg. No confundir PBVC con carga útil.'),
 ('Foton Aumark S 8.0 Ton','Descripción comercial 4×2; año, código completo de motor y lote de unidad no confirmados.'),
 ('Sinotruk N, 100, T5G, T7H y C7H','Series ofertadas; datos mecánicos no verificados excluidos.')])
 doc.add_paragraph('La ficha JAC corresponde a la versión manual; los demás alcances se contrastan con los sitios ecuatorianos referenciados en los metadatos.')
 cite(doc,'Foton Ecuador','Aumark 8 Ton','https://www.fotonecuador.com/gama-de-vehiculos/comerciales/camiones/aumark/8-ton/','Descripción comercial y aviso de variaciones por lote')
 doc.add_paragraph('Las guías generales organizan el trabajo del conductor y del taller, sin indicar tolerancias de reparación ni intervalos universales. La propuesta de registro conserva fecha, kilometraje, tarea, defecto, responsable y cierre. El relevo comunica los defectos aún abiertos.')
 cite(doc,'FMCSA','Inspection, Repair, and Maintenance','https://csa.fmcsa.dot.gov/SafetyPlanner/MyFiles/Sections.aspx?ch=22&sec=65','Sección 5.2; referencia de Estados Unidos')
 doc.add_paragraph('La selección documental para lubricación y piezas comienza por identificar el motor y localizar la fuente aplicable. La guía R2.8 se emplea como ejemplo del método; no demuestra que ese motor equipe las marcas de esta biblioteca.')
 cite(doc,'Cummins','R2.8 CM2220 R101B Installation Guide','https://www.cummins.com/sites/default/files/2023-10/0042728.pdf','Boletín 5504137, pp. i-1 y V-5 a V-7')
 rag=read('rag-evaluation.json');extension=read('acceptance-extension.json');controls=read('runtime-controls.json')
 para(doc,'Evaluación de recuperación y latencia','La evaluación usa embeddings reales Gemini y consultas SQL pgvector, sin pedir al modelo que califique sus respuestas. El conjunto consta de siete preguntas redactadas para comprobar documentos esperados; no es una muestra independiente ni una medición de exactitud general.')
 table(doc,['Documento esperado','Primera posición','SQL y red (ms)'],[(q['expected_document'],'Correcta' if q['top1'] else 'Incorrecta',q['sql_ms']) for q in rag.get('queries',[])])
 doc.add_paragraph('Resultado: 7 de 7 documentos esperados en primera posición y entre los primeros cuatro, con el umbral inicial 0,45. El lote de siete consultas de embeddings tardó 0,740 segundos. La búsqueda SQL, incluida la red desde el equipo local, tardó entre 105,03 y 211,71 ms. No incluye extracción documental ni generación de la respuesta.')
 table(doc,['Tamaño / solapamiento','Fragmentos del corpus'],[(str(c['size'])+' / '+str(c['overlap']),c['chunks']) for c in rag.get('chunking_comparison',[])])
 doc.add_paragraph('Solo la configuración 900/150 se indexó y evaluó por recuperación; las alternativas se compararon por fragmentación local, sin afirmar una comparación semántica completa. La consulta combinada en producción tardó 10,322 segundos, con primer token a los 9,216 segundos. La medición /health fue 0,392 segundos y no acredita un arranque en frío. Son observaciones puntuales, no percentiles ni garantías de servicio.')
 para(doc,'Aceptación ampliada y controles de ejecución','La consulta combinada produjo tres apartados respaldados: Chevrolet comercial, Hino comercial y JAC K7 manual con su motor. Las tres citas se contrastaron con los pasajes reales; el agente rechazó dar un filtro exacto sin identificación. La continuación corregida recuperó el pronóstico desde un hilo con dos mensajes y lo amplió a cuatro, conservando los mensajes anteriores.')
 for check in extension.get('checks',[]):
  if check['passed']:doc.add_paragraph(check['test']+': APROBADA.','List Bullet')
 doc.add_paragraph('El primer intento de comprobar continuación sobre un hilo vacío no acredita memoria y se conserva como resultado no válido en acceptance-extension.json. La prueba corregida sí parte de un historial existente. No se borró ni se convirtió en aprobada la evidencia inicial.')
 for check in controls.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA.' if check['passed'] else 'NO APROBADA.'),'List Bullet')
 doc.add_paragraph('El control concurrente mantuvo un lock real desde una segunda conexión y comprobó que la API rechazara el hilo sin tokens, herramientas ni cambios de cuota. Acredita exclusión por hilo, no resistencia bajo carga ni ausencia de problemas en cualquier intercalado de solicitudes.')
 cold=read('cold-start.json')
 if cold:
  para(doc,'Arranque tras inactividad','Se dejó el backend sin tráfico propio durante '+str(cold.get('known_idle_seconds','no registrado')).replace('.',',')+' segundos y se envió una sola sonda /health. La respuesta HTTP fue '+str(cold.get('http','sin respuesta'))+' y el tiempo observado fue '+str(cold.get('seconds','no registrado')).replace('.',',')+' segundos. No se llamó a Gemini. El tráfico de terceros no se controla; la confirmación de reactivación se contrasta con los logs de proceso de Render.')
  if cold.get('cold_start_confirmed_by_logs'):doc.add_paragraph('Los logs de Render confirman un nuevo proceso y la finalización del arranque dentro de la ventana de la sonda. Es una observación de reactivación, no una garantía de tiempo ni un percentil de disponibilidad.')
  if cold.get('history_after_reactivation',{}).get('passed'):doc.add_paragraph('Después de la reactivación se recuperaron cuatro mensajes del hilo meteorológico y se comprobó que la última respuesta era idéntica a la guardada antes. La lectura del historial no consumió llamadas LLM.')
  if not cold.get('cold_start_confirmed_by_logs'):doc.add_paragraph('No se obtuvo confirmación de un proceso nuevo en esa ventana; el tiempo se informa como sonda tras inactividad propia, sin afirmar arranque en frío confirmado.')
 para(doc,'Correspondencia con la rúbrica','La tabla relaciona los criterios con evidencias observadas. No otorga puntos ni sustituye la evaluación docente. El requisito de video permanece a cargo del estudiante.')
 table(doc,['Criterio','Evidencia y alcance'],[
 ('Agente LangChain y prompt propio','create_agent y tres herramientas; trazas reales.'),
 ('RAG persistente y citas','15 vectores reales, siete búsquedas y tres citas contrastadas.'),
 ('Herramienta externa','Pronóstico Open-Meteo y tool call en checkpoint.'),
 ('Memoria y thread_id','Historial tras reinicio y continuación corregida de un hilo existente.'),
 ('Registro y aislamiento','Dos cuentas, login y seis pruebas de acceso propio/ajeno.'),
 ('Despliegue público','Vercel, Render y Supabase con planes gratuitos verificados.'),
 ('Informe y README','Documentos, código, matriz de aceptación y capturas auténticas.'),
 ('Video','Guion preparado; grabación pendiente por el estudiante.')])
 para(doc,'Cuotas gratuitas y preparación de la demostración','Las dos cuentas alcanzaron cinco llamadas LLM reservadas durante las pruebas del 17 de diciembre. Los intentos fallidos cuentan. El límite se conserva y no se reinicia manualmente para seguir probando. El día del contador se determina en UTC; en Ecuador continental se renueva a las 19:00. Hasta entonces pueden abrirse historiales e iniciar sesión, pero las nuevas consultas de esas cuentas pueden mostrar el error controlado de cuota.')
 doc.add_paragraph('Render Free puede suspender el servicio tras quince minutos sin tráfico; su documentación estima aproximadamente un minuto para reactivarlo. La interfaz informa posibles problemas de conexión y permite volver a intentar una acción manualmente. No se mantiene despierto artificialmente el servicio ni se instala un monitor que consuma cuotas.')
 cite(doc,'Render','Deploy for Free','https://render.com/docs/free','Spinning down on idle; la medición propia se registra en la sección de arranque')
 para(doc,'Reproducción y entrega','Desde la raíz del proyecto se instalan las dependencias con python3 -m venv backend/.venv, backend/.venv/bin/python -m pip install -r backend/requirements.txt y npm ci --prefix frontend. Se copian las plantillas de entorno a archivos privados y se completan con las credenciales del proyecto. Nunca se publica su contenido.')
 doc.add_paragraph('Desde backend: .venv/bin/python -m app.migrate inicializa tablas; .venv/bin/python -m app.ingest --dry-run muestra fragmentación sin llamadas; .venv/bin/python -m app.ingest indexa cambios solo después de verificar Free Tier. La ingesta ampliada hizo dos solicitudes de embeddings para once fragmentos nuevos. La segunda ejecución hizo cero solicitudes y cero cambios. Las pruebas locales comprueban que una respuesta incompleta del proveedor no borre el índice anterior y que cambiar solo metadatos no consuma embeddings.')
 doc.add_paragraph('Los resultados JSON y los scripts reproducibles quedan en docs y scripts. Las capturas, el PDF, el Word y las credenciales se mantienen fuera de Git; solo se entrega al docente el acceso privado necesario. El guion del video dura menos de tres minutos y no se generó video.')
 para(doc,'Limitaciones y conclusiones personales','Aprendí a distinguir una interfaz publicada de un agente verificado. Comprobé herramientas, embeddings, persistencia y autorización con pruebas reales, manteniendo separados los resultados simulados. Amplié la biblioteca, medí la recuperación con siete consultas y verifiqué una respuesta combinada sobre tres marcas, la negativa a inventar un filtro y la continuación de un hilo con mensajes previos. La primera selección de memoria apuntó a un hilo vacío; conservé ese resultado como diagnóstico y lo corregí con un hilo meteorológico real. La sonda posterior a la inactividad midió 42,599 segundos y los logs confirmaron un nuevo proceso; el historial siguió disponible. Una evaluación estadística de alucinaciones y las pruebas de carga permanecen fuera de lo acreditado. Los planes gratuitos pueden pausar servicios y agotar cuotas. La implementación y las evidencias cubren los criterios técnicos principales. La calificación final corresponde al docente; el video aún debe grabarlo el estudiante y las limitaciones se mantienen explícitas. El guion de menos de tres minutos se incluye en docs/video-script.md.')
 doc.add_page_break()
 para(doc,'Referencias','LangChain: https://docs.langchain.com/oss/python/langchain/agents\nMemoria: https://docs.langchain.com/oss/python/langgraph/add-memory\nChevrolet: https://www.chevrolet.com.ec/camiones-y-buses\nHino: https://hinomavesa.com.ec/\nFMCSA: https://csa.fmcsa.dot.gov/SafetyPlanner/MyFiles/SubSections.aspx?ch=23&sec=68&sub=166\nOpen-Meteo: https://open-meteo.com/en/docs\nGemini: https://aistudio.google.com/docs/models/gemini-3.5-flash-lite\nJAC: https://jacecuador.com/catalogos/nov_2026/FICHA_K7_MANUAL_550HP.pdf\nFoton: https://www.fotonecuador.com/gama-de-vehiculos/comerciales/camiones/aumark/8-ton/\nSinotruk: https://sinotruk.com.ec/\nCummins: https://www.cummins.com/sites/default/files/2023-10/0042728.pdf\nRender: https://render.com/docs/free\nConsulta documental: 17 de diciembre de 2026.')
 manifest=OUT/'capturas/manifest.json';shots=json.loads(manifest.read_text()) if manifest.exists() else []
 for i,shot in enumerate(shots,1):
  path=OUT/'capturas'/shot['file']
  if not path.exists():continue
  doc.add_page_break();doc.add_heading('Evidencia '+str(i)+': '+shot['title'],1);doc.add_paragraph(shot['caption']);w,h=Image.open(path).size;doc.add_picture(str(path),width=Inches(min(6.7,6.2*w/h)));doc.add_paragraph('Captura auténtica obtenida el 17 de diciembre de 2026. No contiene contraseñas ni tokens.','Caption')
 out=OUT/'Informe-Flota-Mentor-AI.docx';doc.save(out);print('Documento generado; capturas incluidas:',len(shots))
if __name__=='__main__':build()

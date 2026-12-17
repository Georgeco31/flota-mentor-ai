"""Informe editable con capturas de la aplicación real; no incorpora credenciales."""
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml.ns import qn
import json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'deliverables'
def read(name):
 p=ROOT/'docs'/name
 return json.loads(p.read_text()) if p.exists() else {}
def para(doc,title,text):doc.add_heading(title,1);doc.add_paragraph(text)
def build():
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
 para(doc,'Biblioteca técnica y fuentes','La biblioteca inicial contiene cuatro textos originales: identificación Chevrolet, alcance documental Hino, inspección previa al viaje y registro de mantenimiento. Las denominaciones verificadas incluyen Chevrolet NPR 815 EIII, NQR 915 EIII y FTR 1624 EIII; Hino DUTRO CITY 514, 616, 716 C y 816 C. Son referencias comerciales, no manuales de taller. La inspección usa FMCSA Safety Planner 6.3.4 como referencia educativa estadounidense, sin presentarla como ley ecuatoriana. Sinotruk se investigó a nivel comercial; JAC y Foton no cuentan todavía con documentación técnica suficiente en el índice. La cobertura temática completa solicitada continúa pendiente.')
 para(doc,'RAG, chunking y citas','RecursiveCharacterTextSplitter divide por encabezados y párrafos con 900 caracteres y 150 de solapamiento. Los cuatro documentos actuales caben en un fragmento cada uno; aún no se calibró empíricamente el solapamiento. Los identificadores incorporan SHA-256 del documento, versión y posición. Gemini Embedding 1 produce vectores de 768 dimensiones almacenados realmente en pgvector. La ingesta es idempotente. buscar_conocimiento_tecnico devuelve hasta cuatro pasajes y metadatos; las fuentes visibles proceden del backend y se conservan por mensaje para recuperar el historial. El umbral de similitud 0,45 es provisional. Recuperar un pasaje no garantiza por sí solo que toda afirmación esté respaldada.')
 para(doc,'Herramientas','consultar_pronostico consulta Open-Meteo para hoy y mañana en seis ciudades ecuatorianas y devuelve fechas, unidades y fuente. Se distingue pronóstico de observación. calcular_costo_operativo usa exclusivamente kilómetros, km/l, USD/l y costos adicionales aportados: 200 km a 5 km/l y 1 USD/l, más 10 USD, producen 40 litros, 50 USD y 0,25 USD/km. Las pruebas locales y las trazas del modelo registran la ejecución real de herramientas.')
 para(doc,'Memoria y seguridad','AsyncPostgresSaver conserva checkpoints en flota_private. Una prueba real guardó un checkpoint y lo recuperó tras cerrar y abrir el pool. El backend comprueba UUID y propietario antes de leer el historial o invocar el agente. RLS protege conversaciones; el esquema privado no está expuesto a los clientes. Psycopg usa prepare_threshold=None y conexión TLS al pool de sesión gratuito. Las fuentes de cada respuesta se guardan aparte, asociadas al ID del mensaje. Las contraseñas y tokens no aparecen en este informe ni en GitHub.')
 auth=read('auth-live-test.json');iso=read('production-isolation.json');cloud=read('production-chat-tests.json')
 para(doc,'Registro y dos usuarios','Se crearon dos cuentas reales mediante la API de registro de Supabase. Los correos se confirmaron administrativamente de forma individual para las pruebas autorizadas; no se desactivó la confirmación global. Ambos inicios de sesión devolvieron HTTP 200. Esta comprobación no acredita la entrega del correo. Las credenciales están en backend/.env.demo con permisos 0600, fuera del repositorio y del informe público.')
 for check in iso.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA' if check['passed'] else 'NO APROBADA')+(f" (HTTP {check['http']})" if 'http' in check else ''),'List Bullet')
 para(doc,'Pruebas y evidencia en producción','Las 18 pruebas locales aprobaron validación, autorización, normalización de historial y el presupuesto de pasos del grafo con middleware. La prueba inicial en producción alcanzó GraphRecursionError al limitar el grafo a ocho pasos; se corrigió a 24 manteniendo los límites independientes de llamadas. Gemini 2.5 devolvió modelo no encontrado; la primera prueba de 3.5 alcanzó el límite de recursión. Una prueba posterior de dos llamadas ejecutó la calculadora y respondió correctamente. La prueba real RAG contra PostgreSQL remoto recuperó documentos y citó un ID auténtico. Las pruebas de producción se describen a continuación únicamente si existe su registro.')
 if cloud:
  for check in cloud.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA' if check['passed'] else 'NO APROBADA'),'List Bullet')
  restart=read('checkpoint-after-restart.json')
  for check in restart.get('checks',[]):doc.add_paragraph(check['test']+': '+('APROBADA' if check['passed'] else 'NO APROBADA'),'List Bullet')
 else:doc.add_paragraph('Las capturas siguientes acreditan solo los estados visibles. Los criterios no ejecutados permanecen pendientes en docs/progress.md.')
 para(doc,'Despliegue y presupuesto','URL: https://flota-mentor-ai.vercel.app. Backend: https://flota-mentor-ai-backend.onrender.com/health. Repositorio: https://github.com/Georgeco31/flota-mentor-ai. Ambos servicios públicos respondieron y Render alcanzó live. Supabase confirmó plan Free y cotización 0 USD mensuales. Render y Vercel se verificaron sin tarjetas; Vercel Hobby tiene auto-reload Off. Gemini se usa bajo Free Tier verificado. Los límites internos son 20 solicitudes globales por día, dos por minuto y cinco por usuario/día, por tipo. No se habilitó facturación ni upgrades. No se dispone de auditoría contable completa de Google.')
 para(doc,'Limitaciones y conclusiones personales','Aprendí a distinguir una interfaz publicada de un agente verificado. Comprobé herramientas, embeddings, persistencia y autorización con pruebas reales, manteniendo separados los resultados simulados. Aún debo ampliar la documentación técnica, calibrar recuperación, evaluar latencia y arranque en frío y verificar cada criterio restante de la rúbrica. Los planes gratuitos pueden pausar servicios y agotar cuotas. No afirmo haber completado los diez puntos mientras existan pruebas o requisitos pendientes. El video lo grabará el estudiante con el guion de menos de tres minutos incluido en docs/video-script.md.')
 para(doc,'Referencias','LangChain: https://docs.langchain.com/oss/python/langchain/agents\nMemoria: https://docs.langchain.com/oss/python/langgraph/add-memory\nChevrolet: https://www.chevrolet.com.ec/camiones-y-buses\nHino: https://hinomavesa.com.ec/\nFMCSA: https://csa.fmcsa.dot.gov/SafetyPlanner/MyFiles/SubSections.aspx?ch=23&sec=68&sub=166\nOpen-Meteo: https://open-meteo.com/en/docs\nGemini: https://aistudio.google.com/docs/models/gemini-3.5-flash-lite\nRender: https://render.com/docs/free\nConsulta documental: 17 de diciembre de 2026.')
 manifest=OUT/'capturas/manifest.json';shots=json.loads(manifest.read_text()) if manifest.exists() else []
 for i,shot in enumerate(shots,1):
  path=OUT/'capturas'/shot['file']
  if not path.exists():continue
  doc.add_page_break();doc.add_heading('Evidencia '+str(i)+': '+shot['title'],1);doc.add_paragraph(shot['caption']);w,h=Image.open(path).size;doc.add_picture(str(path),width=Inches(min(6.7,6.2*w/h)));doc.add_paragraph('Captura auténtica obtenida el 17 de diciembre de 2026. No contiene contraseñas ni tokens.','Caption')
 out=OUT/'Informe-Flota-Mentor-AI.docx';doc.save(out);print('Documento generado; capturas incluidas:',len(shots))
if __name__=='__main__':build()

"""Paquete académico explícito; jamás incluye archivos privados de credenciales."""
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
def main():
 out=ROOT/'deliverables';manifest=json.loads((out/'capturas/manifest.json').read_text())
 files=[(out/'Informe-Flota-Mentor-AI.pdf','Informe-Flota-Mentor-AI.pdf'),(out/'Informe-Flota-Mentor-AI.docx','Informe-Flota-Mentor-AI.docx'),(ROOT/'docs/video-script.md','Guion-video.md'),(ROOT/'docs/demo-runbook.md','Guia-demostracion.md'),(ROOT/'docs/acceptance-matrix.md','Matriz-aceptacion.md')]
 files.extend((out/'capturas'/shot['file'],'capturas/'+shot['file']) for shot in manifest)
 with ZipFile(out/'Entrega-Flota-Mentor-AI.zip','w',ZIP_DEFLATED) as archive:
  for path,name in files:
   if not path.is_file() or path.name.startswith('.env'):raise RuntimeError('Lista de entrega inválida')
   archive.write(path,name)
  archive.writestr('LEEME.txt','Flota Mentor AI — entrega académica\nAplicación: https://flota-mentor-ai.vercel.app/\nRepositorio: https://github.com/Georgeco31/flota-mentor-ai\nIncluye PDF, Word, capturas auténticas, guion y matriz de aceptación.\nNo contiene credenciales. El estudiante conserva el acceso demo en backend/.env.demo privado.\nEl video será grabado por el estudiante.\n')
 print('Paquete generado sin credenciales; archivos:',len(files)+1)
if __name__=='__main__':main()

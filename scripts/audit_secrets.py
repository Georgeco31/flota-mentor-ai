"""Auditoria local sin mostrar valores; bloquea push ante hallazgos o fallos."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if result.returncode:
        raise RuntimeError("No se pudo completar la auditoria Git.")
    return result.stdout


def private_path(name):
    path = Path(name)
    return (
        (path.name.startswith(".env") and path.name != ".env.example")
        or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".jks"}
        or any(part in {"secrets", ".credentials", ".aws"} for part in path.parts)
        or path.name.startswith(("credentials", "service-account"))
        or "service_account" in path.name
    )


def audit():
    from dotenv import dotenv_values
    private_key = dotenv_values(ROOT / "backend/.env").get("GOOGLE_API_KEY") or ""
    checks = [
        re.compile(rb"AIza[0-9A-Za-z_-]{35}"),
        re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        re.compile(rb"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
        re.compile(rb"(?i)(?:api[_-]?key|password|secret|token)\s*[=:]\s*[\"']?[A-Za-z0-9_./+\-]{24,}"),
    ]
    if private_key:
        checks.append(re.compile(re.escape(private_key.encode())))

    count = 0

    def inspect(name, data):
        nonlocal count
        if private_path(name) or any(check.search(data) for check in checks):
            count += 1
        # Archivos binarios requieren una revision especifica antes de publicarse.
        if b"\0" in data:
            count += 1

    # Archivos publicables del arbol de trabajo, incluidos los aun no agregados.
    names = git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0")
    for raw in set(names) - {b""}:
        name = raw.decode()
        path = ROOT / name
        if path.is_symlink():
            count += 1
        elif path.is_file():
            inspect(name, path.read_bytes())
    # Indice: detecta secretos preparados para commit aunque se hayan borrado localmente.
    for entry in git("ls-files", "--stage", "-z").split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            oid = metadata.split()[1].decode()
            inspect(name.decode(), git("cat-file", "blob", oid))
    # Todo historial alcanzable por ramas/tags/reflogs locales; nunca imprimir blobs.
    if git("rev-list", "--all", "--reflog").strip():
        objects = git("rev-list", "--objects", "--all", "--reflog").splitlines()
        for entry in objects:
            oid, _, name = entry.partition(b" ")
            if git("cat-file", "-t", oid.decode()).strip() == b"blob":
                inspect(name.decode(), git("cat-file", "blob", oid.decode()))
    if count:
        print("Auditoria BLOQUEADA: posibles secretos, rutas privadas o binarios pendientes de revision. Valores ocultos.")
        return 1
    print("Auditoria OK: sin hallazgos en archivos publicables, indice e historial local. Deteccion heuristica.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(audit())
    except Exception:
        print("Auditoria incompleta: push bloqueado. No se muestran detalles sensibles.")
        sys.exit(1)


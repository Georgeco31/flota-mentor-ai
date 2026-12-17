"""Comprueba presencia sin imprimir longitud, fragmentos ni valor de la clave."""
from app.config import get_settings

if __name__ == "__main__":
    print("GOOGLE_API_KEY: " + ("presente" if get_settings().key_present else "ausente"))


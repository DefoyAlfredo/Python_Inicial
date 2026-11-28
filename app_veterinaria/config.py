import sys 
from pathlib import Path

def obtener_directorio_base() -> Path:
    """Devuelve la carpeta del ejecutable si esta empaquedato, o la del script."""
    
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

BASE_DIR = obtener_directorio_base()
DB_PATH = BASE_DIR / "veterinaria.db"

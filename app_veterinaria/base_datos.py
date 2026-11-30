import sqlite3
from config import DB_PATH

def obtener_conexion() -> sqlite3.Connection:
    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    return conexion
def inicializar_db() -> None:
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(""" 
                       CREATE TABLE IF NOT EXISTS pacientes (
                           id INTEGER PRIMARY KEY AUTOINCREMENT,
                           nombre_mascota TEXT NOT NULL,
                           especie TEXT NOT NULL,
                           raza TEXT,
                           duenio TEXT,
                           telefono TEXT,
                           notas TEXT
                       )
                       """)
        conn.commit()
        

        
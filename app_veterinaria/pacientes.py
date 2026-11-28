import sqlite3 
from base_datos import obtener_conexion

def crear_paciente(
    nombre_mascota: str,
    especie: str,
    raza: str,
    duenio: str,
    telefono: str,
    notas: str,
    
) -> None:
    
    with obtener_conexion() as conn:
        conn.execute(
    """INSERT INTO pacientes (nombre_mascota, especie, raza, duenio, telefono, notas)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    (nombre_mascota, especie, raza, duenio, telefono, notas ),
    
    )
    conn.commit()

def listar_pacientes() -> list[sqlite3.Row]:
    with obtener_conexion() as conn:
        cursor = conn.execute("SELECT * FROM pacientes ORDER BY id DESC")
        return cursor.fetchall()

def eliminar_paciente(paciente_id: int) -> None:
    with obtener_conexion() as conn:
        conn.execute("DELETE FROM pacientes WHERE id = ?", (paciente_id,))
        conn.commit()
        
        
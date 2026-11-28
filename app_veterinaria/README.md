Sistema de Gestión Veterinaria
Aplicación de escritorio desarrollada en Python utilizando Tkinter y SQLite para la administración de pacientes y mascotas en una clínica veterinaria. La aplicación permite registrar, visualizar y eliminar pacientes de manera sencilla mediante una interfaz gráfica intuitiva.

Características
Registro de pacientes y mascotas.
Almacenamiento local mediante SQLite.
Visualización de pacientes en una tabla.
Eliminación de pacientes seleccionados.
Interfaz gráfica desarrollada con Tkinter.
Creación automática de la base de datos al iniciar la aplicación.
Proyecto ligero, sin dependencias externas.
Estructura del Proyecto
Python_Inicial/
│
├── main.py
├── ui.py
├── pacientes.py
├── base_datos.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
└── veterinaria.db
Tecnologías Utilizadas
Python 3
Tkinter
SQLite
Requisitos
Python 3.10 o superior
Verificar versión instalada:

python --version
Instalación
1. Clonar el repositorio
git clone https://github.com/DefoyAlfredo/Python_Inicial.git
2. Ingresar al directorio del proyecto
cd Python_Inicial
Crear y activar un entorno virtual
Windows (CMD)
Crear entorno virtual:

python -m venv .venv
Activar entorno virtual:

.venv\Scripts\activate.bat
Windows (PowerShell)
Crear entorno virtual:

python -m venv .venv
Activar entorno virtual:

.venv\Scripts\Activate.ps1
Si PowerShell bloquea la ejecución:

Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Luego volver a ejecutar:

.venv\Scripts\Activate.ps1
Windows (Git Bash)
Crear entorno virtual:

python -m venv .venv
Activar entorno virtual:

source .venv/Scripts/activate
Linux
Instalar soporte para entornos virtuales (si es necesario):

Ubuntu/Debian:

sudo apt update
sudo apt install python3-venv
Crear entorno virtual:

python3 -m venv .venv
Activar entorno virtual:

source .venv/bin/activate
Verificar que el entorno está activo
En la terminal debería aparecer algo similar a:

(.venv)
Por ejemplo:

(.venv) usuario@pc:~/Python_Inicial$
Instalar dependencias
Actualizar pip:

python -m pip install --upgrade pip
Instalar dependencias del proyecto:

pip install -r requirements.txt
Ejecutar la aplicación
Con el entorno virtual activado:

python main.py
La aplicación creará automáticamente la base de datos SQLite:

veterinaria.db
en el directorio raíz del proyecto.

Desactivar el entorno virtual
Cuando finalices el trabajo:

deactivate


Ejecución
Iniciar la aplicación:

python main.py
Al ejecutarse por primera vez se creará automáticamente el archivo:

veterinaria.db
Base de Datos
La aplicación utiliza SQLite para almacenar los datos.

Tabla principal:

CREATE TABLE pacientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_mascota TEXT NOT NULL,
    especie TEXT NOT NULL,
    raza TEXT,
    duenio TEXT,
    telefono TEXT,
    notas TEXT
);
Funcionalidades
Registrar Paciente
Permite ingresar:

Nombre de la mascota
Especie
Raza
Nombre del dueño
Teléfono
Notas u observaciones
Visualizar Pacientes
Todos los registros almacenados se muestran en una tabla dentro de la aplicación.

Eliminar Pacientes
Permite eliminar un paciente seleccionado de la tabla mediante confirmación del usuario.

Captura de Flujo
Abrir la aplicación.
Completar los datos de la mascota.
Presionar Guardar.
Visualizar el registro en la tabla.
Seleccionar un paciente para eliminarlo si es necesario.
Git
Agregar cambios:

git add .
Crear commit:

git commit -m "Descripción de cambios"
Subir cambios:

git push origin main
Actualizar repositorio local:

git pull origin main --rebase
Archivo .gitignore recomendado
# Entornos virtuales
venv/
.venv/

# Python
__pycache__/
*.pyc

# Base de datos local
veteriaria.db

# Configuración IDE
.vscoce/
.idea/

# Variables de entorno
*env

# Logs
*.log
Autor
Alfredo Defoy

GitHub: https://github.com/DefoyAlfredo

Licencia
Proyecto desarrollado con fines educativos y de aprendizaje de Python, Tkinter y SQLite.

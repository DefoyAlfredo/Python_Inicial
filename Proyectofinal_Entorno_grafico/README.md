# 📦 Sistema de Gestión de Inventario

Aplicación desarrollada en **Python** con persistencia en **SQLite** (`inventario.db`) y registro de auditoría en archivo de texto (`app.log`). El proyecto permite gestionar el ciclo completo de productos (CRUD), realizar búsquedas filtradas y emitir reportes de stock bajo, ofreciendo **tres modos de uso**: una interfaz de consola clásica y **dos entornos gráficos de escritorio** construidos con `tkinter`.

---

## ✨ Características Principales

* **Gestión completa de productos (CRUD):**
  * **Registrar:** Alta de productos con nombre, descripción, cantidad, precio y categoría.
  * **Listar / Visualizar:** Consulta ordenada de todo el inventario registrado.
  * **Buscar:** Búsqueda por **ID**, **Nombre** (coincidencia parcial) o **Categoría**.
  * **Actualizar:** Edición de cualquiera de los campos de un producto existente.
  * **Eliminar:** Borrado de registros con confirmación previa.
* **Reporte de Stock Bajo:** Filtrado rápido de productos cuya cantidad sea menor o igual a un límite definido por el usuario.
* **Base de Datos Automática:** Al iniciar, verifica y crea automáticamente la tabla `productos` en `inventario.db` si aún no existe.
* **Registro de Eventos (Logs):** Guarda un historial cronológico de operaciones y errores en `app.log`.

---

## 🖥️ Entornos Disponibles

El proyecto conserva intacta su arquitectura modular original y suma dos variantes de interfaz gráfica que comparten exactamente la misma base de datos y lógica de registro:

### 1. Entorno Gráfico Moderno Oscuro (`gui.py`)
* **Estética:** Tema oscuro de alto contraste en tonos azul marino profundo (`#12161f` / `#1b2230`) con acentos azul brillante (`#2b6cb0`).
* **Componentes personalizados:** Implementa la clase `BotonRedondeado` sobre `tk.Canvas` con esquinas suavizadas (`radio=10`), estados interactivos (*hover* y clic) y filas alternadas en la tabla (`Treeview`) para facilitar la lectura horizontal.
* **Ideal para:** Sesiones prolongadas con bajo cansancio visual y estética moderna.

### 2. Entorno Gráfico Estilo Windows (`gui2.py`)
* **Estética:** Inspirado en **Windows 11 / Fluent Dark**, utilizando grises carbón neutros (`#202020` / `#2b2b2b`), tipografía nativa `Segoe UI` y el azul clásico de Windows (`#0078d4`).
* **Componentes personalizados:** Botones con bordes suaves (`radio=6`), menú desplegable adaptado al tema oscuro y ventanas modales integradas con la apariencia nativa del sistema operativo.
* **Ideal para:** Integrarse visualmente de forma natural con el escritorio de Windows.

### 3. Interfaz de Consola Original (`main.py`)
* **Estética:** Menú interactivo en terminal con mensajes coloreados mediante `colorama` (éxito en verde, errores en rojo, información en cian).
* **Autoinstalación:** Verifica automáticamente si `colorama` está instalado antes de iniciar y lo instala en caso de faltar.

---

## 📁 Estructura del Proyecto

```text
├── main.py                        # Punto de entrada de la versión en consola
├── menu.py                        # Menú principal y navegación en terminal
├── productos.py                   # Lógica CRUD y consultas para consola
├── reportes.py                    # Generación de reporte de stock bajo en consola
├── colores.py                     # Utilidades de formato y color con colorama
├── validaciones.py                # Validación de entradas numéricas y de texto
├── base_datos.py                  # Conexión SQLite e inicialización de tablas
├── config.py                      # Rutas base del proyecto (DB_PATH y LOG_PATH)
├── registro_log.py                # Escritura de eventos y errores en app.log
├── gui.py                         # Interfaz gráfica de escritorio (Tema Oscuro Moderno)
├── gui2.py                        # Interfaz gráfica de escritorio (Tema Oscuro Estilo Windows)
├── requeriments.txt               # Dependencias del proyecto
├── instruccion_para_pruebas.txt   # Guía rápida de entorno virtual
└── README.md                      # Documentación del proyecto
```

---

## 🚀 Instalación y Ejecución

### 1. Crear y activar un entorno virtual

En **Windows** (PowerShell o CMD):
```bash
python -m venv .venv
.venv\Scripts\activate
```

En **Linux / macOS**:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependencias
```bash
pip install -r requeriments.txt
```
*(Nota: `tkinter` y `sqlite3` forman parte de la biblioteca estándar de Python. En algunas distribuciones de Linux puede requerirse instalar el paquete `python3-tk` desde el gestor del sistema).*

### 3. Ejecutar la aplicación

Elegí el entorno que prefieras ejecutar:

* **Entorno gráfico oscuro moderno:**
  ```bash
  python gui.py
  ```
* **Entorno gráfico estilo Windows:**
  ```bash
  python gui2.py
  ```
* **Versión de consola:**
  ```bash
  python main.py
  ```

---

## 📦 Empaquetado a Ejecutable (`.exe` en Windows)

Para distribuir cualquiera de los dos entornos gráficos como un archivo ejecutable independiente en Windows sin abrir consola de fondo:

1. **Instalar PyInstaller** dentro del entorno virtual activado:
   ```bash
   pip install pyinstaller
   ```

2. **Generar el ejecutable** según el entorno gráfico elegido:
   * Para compilar **`gui.py`**:
     ```bash
     pyinstaller --noconsole --onefile --name "InventarioApp" gui.py
     ```
   * Para compilar **`gui2.py`** (estilo Windows):
     ```bash
     pyinstaller --noconsole --onefile --name "InventarioWindows" gui2.py
     ```

3. El archivo `.exe` resultante se generará dentro de la carpeta **`dist/`**.
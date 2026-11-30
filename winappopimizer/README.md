# WinOptimizer & Diagnostico 

Herramienta portable de mantenimiento, optimización, auditoría de privacidad y gestión de software para **Windows 10 y Windows 11**, desarrollada íntegramente en Python con interfaz gráfica moderna en modo oscuro.

---

## Características Principales

* **Limpieza del Sistema (`core/cleaner.py`)**
  * Cierre seguro de navegadores activos (`chrome.exe`, `msedge.exe`, `iexplore.exe`) antes de liberar recursos.
  * Eliminación de archivos temporales en `%TEMP%`, `C:\Windows\Temp` y `Prefetch`, reportando el espacio liberado en MB.
  * Limpieza de caché de iconos de notificación del sistema (`TrayNotify`) con reinicio automático de `explorer.exe`.

* **Escáner y Limpieza de Registro (`core/registry_scanner.py`)**
  * Análisis selectivo sobre `HKEY_CURRENT_USER` y `HKEY_LOCAL_MACHINE` (con modo estándar y *Deep Scan*).
  * Detección de referencias rotas o archivos faltantes en rutas de instalación y `App Paths`.
  * Barra de progreso con porcentaje en tiempo real, vista de rutas completas y botón de copiado rápido al portapapeles.

* **Auditoría de Privacidad y Telemetría (`core/privacy_auditor.py`)**
  * Inspección no intrusiva del estado real de controles de privacidad y telemetría (nivel de diagnóstico, ID de publicidad, historial de actividad, ubicación, experiencias personalizadas y servicio `DiagTrack`).
  * Remediación interactiva con confirmación del usuario y verificación automática tras aplicar los cambios.
  * Control directo de visualización de contenido al arrastrar ventanas (`DragFullWindows`).

* **Desinstalador de Software (`core/uninstaller.py`)**
  * Listado unificado de aplicaciones instaladas desde registros de 32 y 64 bits con buscador instantáneo.
  * Ejecución de desinstaladores nativos y MSI en segundo plano sin bloquear la interfaz.
  * Limpieza opcional o independiente de claves residuales en el Registro de Windows.

* **Diagnóstico OS y Auditoría de Cambios**
  * Resumen rápido de hardware, usuario, dominio, arquitectura y compilación de Windows.
  * Registro detallado de todas las entradas modificadas o eliminadas en el Registro con exportación a archivos `.log` / `.txt`.

---

## Estructura del Proyecto

```text
winappopimizer/
├── core/
│   ├── cleaner.py             # Limpieza de temporales, procesos y TrayNotify
│   ├── privacy_auditor.py     # Auditoría y remediación de privacidad/telemetría
│   ├── registry_scanner.py    # Escaneo de rutas inválidas en el Registro
│   ├── registry_tweaks.py     # Ajustes rápidos de registro y sistema
│   └── uninstaller.py         # Gestión de desinstalación y limpieza de restos
├── gui/
│   └── app_windows.py         # Interfaz gráfica principal (CustomTkinter)
├── main.py                    # Punto de entrada y elevación UAC (Administrador)
├── version_info.txt           # Metadatos de versión y autoría para Windows
└── README.md                  # Documentación del proyecto
```

---

## Requisitos e Instalación

* **Sistema Operativo:** Windows 10 / Windows 11 (x64).
* **Python:** 3.10 o superior.
* **Privilegios:** Se requieren permisos de **Administrador** (la aplicación solicita elevación UAC automáticamente al iniciar).

### Configuración del entorno de desarrollo

```bash
# 1. Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate

# 2. Instalar dependencias
pip install customtkinter psutil pyinstaller

# 3. Ejecutar la aplicación
python main.py
```

---

## Compilación a Ejecutable Portable (.exe)

Para empaquetar la aplicación junto con todas sus dependencias y metadatos en un único archivo `.exe` portable:

```cmd
pyinstaller --noconfirm --onefile --windowed --name "WinOptimizerPro_AlfredoDefoy" --version-file "version_info.txt" --collect-all customtkinter --hidden-import "psutil" main.py
```

El ejecutable final se generará en la carpeta `dist\WinOptimizerPro_AlfredoDefoy.exe`.

---

## Aviso de Uso

Esta utilidad realiza operaciones directas sobre archivos del sistema, servicios y claves del Registro de Windows. Se recomienda revisar los hallazgos antes de confirmar su eliminación y conservar los archivos de reporte `.log` generados por la herramienta.

---

## Autor

**Alfredo Damián Defoy** — *Defoy System*  
GitHub: [https://github.com/DefoyAlfredo](https://github.com/DefoyAlfredo)
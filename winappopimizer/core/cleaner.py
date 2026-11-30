import os
import shutil
import winreg
import subprocess
import psutil


class SystemCleaner:
    @staticmethod
    def kill_processes(process_names):
        """Cierra procesos antes de limpiar (ej: chrome.exe, msedge.exe)"""
        killed = []
        for proc in psutil.process_iter(["name"]):
            try:
                if proc.info["name"] and proc.info["name"].lower() in process_names:
                    proc.kill()
                    killed.append(proc.info["name"])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return killed

    @staticmethod
    def clean_temp_folders():
        """Limpia carpetas %TEMP%, C:\\Windows\\Temp y Prefetch"""
        temp_paths = [
            os.environ.get("TEMP"),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Temp"),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Prefetch"),
        ]

        deleted_files = 0
        freed_bytes = 0

        for path in temp_paths:
            if not path or not os.path.exists(path):
                continue
            for item in os.listdir(path):
                item_path = os.path.join(path, item)
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        size = os.path.getsize(item_path)
                        os.unlink(item_path)
                        deleted_files += 1
                        freed_bytes += size
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                        deleted_files += 1
                except Exception:
                    pass

        return deleted_files, round(freed_bytes / (1024 * 1024), 2)

    @staticmethod
    def clean_tray_notify(reload_explorer=True):
        """Limpia iconos antiguos de la bandeja y devuelve (ok, mensajes_ui, registros_limpiados)"""
        key_path = r"Software\Classes\Local Settings\Software\Microsoft\Windows\CurrentVersion\TrayNotify"
        full_reg_path = f"HKCU\\{key_path}"
        values_to_delete = [
            "IconStreams",
            "PromotedIconCache",
            "UserStartTime",
            "LastAdvertisement",
            "PastIconsStream",
        ]
        ui_results = []
        cleaned_entries = []

        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            for val in values_to_delete:
                try:
                    winreg.DeleteValue(key, val)
                    entry = f"[ELIMINADO VALOR] {full_reg_path}\\{val}"
                    ui_results.append(entry)
                    cleaned_entries.append(entry)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)

            if reload_explorer:
                subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], capture_output=True)
                subprocess.Popen("explorer.exe")
                ui_results.append("Explorer.exe reiniciado.")

            if not cleaned_entries:
                ui_results.append(f"Sin valores residuales en {full_reg_path}.")

            return True, ui_results, cleaned_entries
        except Exception as e:
            return False, [f"Error en {full_reg_path}: {e}"], cleaned_entries<s
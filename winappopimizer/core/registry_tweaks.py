import winreg
import subprocess

class RegistryOptimizer:
    @staticmethod
    def set_reg_value(root, path, name, value, reg_type=winreg.REG_DWORD):
        """Crea la clave si no existe y escribe el valor de forma segura"""
        try:
            key = winreg.CreateKeyEx(root, path, 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key, name, 0, reg_type, value)
            winreg.CloseKey(key)
            return True
        except Exception as e:
            return False

    @classmethod
    def apply_privacy_tweaks(cls):
        """Aplica las optimizaciones del Script 10[cite: 10]"""
        log = []
        
        # 1. Deshabilitar servicios de telemetría[cite: 10]
        services = ["DiagTrack", "dmwappushservice"]
        for srv in services:
            subprocess.run(["sc", "stop", srv], capture_output=True)
            res = subprocess.run(["sc", "config", srv, "start=", "disabled"], capture_output=True)
            log.append(f"Servicio {srv}: Deshabilitado" if res.returncode == 0 else f"Servicio {srv}: Error/No existe")

        # 2. Lista de Tweaks (Root, Ruta, Nombre, Valor, Tipo, Descripción)
        tweaks = [
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\AdvertisingInfo", "Enabled", 0, winreg.REG_DWORD, "ID de publicidad desactivado"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Siuf\Rules", "NumberOfSIUFInPeriod", 0, winreg.REG_DWORD, "Feedback de Windows desactivado"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Search", "BingSearchEnabled", 0, winreg.REG_DWORD, "Búsqueda web en menú inicio desactivada"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "ShowSyncProviderNotifications", 0, winreg.REG_DWORD, "Anuncios en el Explorador desactivados"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows\Windows Search", "AllowCortana", 0, winreg.REG_DWORD, "Cortana deshabilitada"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows\DataCollection", "AllowTelemetry", 0, winreg.REG_DWORD, "Telemetría de diagnóstico desactivada"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\Windows Error Reporting", "Disabled", 1, winreg.REG_DWORD, "Informe de errores desactivado"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows\CloudContent", "DisableWindowsConsumerFeatures", 1, winreg.REG_DWORD, "Instalación automática de apps (Candy Crush, etc.) bloqueada"),
        ]

        for root, path, name, val, rtype, desc in tweaks:
            ok = cls.set_reg_value(root, path, name, val, rtype)
            status = "OK" if ok else "ERROR"
            log.append(f"[{status}] {desc}")

        return log

    @classmethod
    def toggle_drag_full_windows(cls, enable=True):
        """Replica del Script 7: Mostrar contenido de ventana al arrastrar[cite: 7]"""
        val = "1" if enable else "0"
        return cls.set_reg_value(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", "DragFullWindows", val, winreg.REG_SZ)
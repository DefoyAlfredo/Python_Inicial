import subprocess
import winreg


class PrivacyAuditor:
    """Audita configuraciones de privacidad en Windows 10/11 y permite remediarlas de forma selectiva."""

    CHECKS = [
        {
            "id": "telemetry_level",
            "name": "Nivel de Telemetría y Datos de Diagnóstico",
            "description": "Windows envía datos de uso y diagnóstico a Microsoft si AllowTelemetry no está en 0 (Seguridad).",
            "hkey": winreg.HKEY_LOCAL_MACHINE,
            "root_label": "HKLM",
            "path": r"SOFTWARE\Policies\Microsoft\Windows\DataCollection",
            "value_name": "AllowTelemetry",
            "expected_type": winreg.REG_DWORD,
            "expected_value": 0,
            "remediation_label": "Establecer AllowTelemetry = 0 (Mínimo)",
        },
        {
            "id": "advertising_id",
            "name": "ID de Publicidad del Usuario",
            "description": "Permite a las aplicaciones rastrear tu actividad mediante un identificador único para anuncios.",
            "hkey": winreg.HKEY_CURRENT_USER,
            "root_label": "HKCU",
            "path": r"Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo",
            "value_name": "Enabled",
            "expected_type": winreg.REG_DWORD,
            "expected_value": 0,
            "remediation_label": "Deshabilitar ID de publicidad (Enabled = 0)",
        },
        {
            "id": "activity_history",
            "name": "Historial de Actividad y Sincronización",
            "description": "Registra aplicaciones abiertas y archivos usados, pudiendo sincronizarlos con la nube.",
            "hkey": winreg.HKEY_LOCAL_MACHINE,
            "root_label": "HKLM",
            "path": r"SOFTWARE\Policies\Microsoft\Windows\System",
            "value_name": "PublishUserActivities",
            "expected_type": winreg.REG_DWORD,
            "expected_value": 0,
            "remediation_label": "Bloquear publicación de actividades (PublishUserActivities = 0)",
        },
        {
            "id": "location_tracking",
            "name": "Acceso Global a la Ubicación del Dispositivo",
            "description": "Permite que el sistema y aplicaciones consulten la ubicación geográfica del equipo.",
            "hkey": winreg.HKEY_LOCAL_MACHINE,
            "root_label": "HKLM",
            "path": r"SOFTWARE\Policies\Microsoft\Windows\LocationAndSensors",
            "value_name": "DisableLocation",
            "expected_type": winreg.REG_DWORD,
            "expected_value": 1,
            "remediation_label": "Deshabilitar sensores y ubicación (DisableLocation = 1)",
        },
        {
            "id": "tailored_experiences",
            "name": "Experiencias Personalizadas con Datos de Diagnóstico",
            "description": "Usa tus datos de diagnóstico para ofrecer sugerencias y anuncios dentro de Windows.",
            "hkey": winreg.HKEY_CURRENT_USER,
            "root_label": "HKCU",
            "path": r"Software\Microsoft\Windows\CurrentVersion\Privacy",
            "value_name": "TailoredExperiencesWithDiagnosticDataEnabled",
            "expected_type": winreg.REG_DWORD,
            "expected_value": 0,
            "remediation_label": "Desactivar experiencias personalizadas (= 0)",
        },
        {
            "id": "diagtrack_service",
            "name": "Servicio de Telemetría (DiagTrack / Connected User Experiences)",
            "description": "Servicio en segundo plano encargado de recopilar y transmitir telemetría de Windows.",
            "is_service": True,
            "service_name": "DiagTrack",
            "remediation_label": "Detener y deshabilitar servicio DiagTrack",
        },
    ]

    @staticmethod
    def _read_dword(hkey, path, value_name):
        try:
            with winreg.OpenKey(hkey, path, 0, winreg.KEY_READ) as key:
                val, reg_type = winreg.QueryValueEx(key, value_name)
                if reg_type == winreg.REG_DWORD:
                    return int(val)
        except OSError:
            return None
        return None

    @staticmethod
    def _check_service_disabled(service_name):
        """Devuelve (is_safe, status_detail). is_safe=True si está detenido y deshabilitado."""
        try:
            qc = subprocess.run(
                ["sc", "qc", service_name],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            query = subprocess.run(
                ["sc", "query", service_name],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            is_disabled = "DISABLED" in qc.stdout.upper() or "4  DISABLED" in qc.stdout.upper()
            is_stopped = "STOPPED" in query.stdout.upper()

            if is_disabled and is_stopped:
                return True, "Detenido y Deshabilitado"
            state_txt = "En ejecución" if not is_stopped else "Detenido"
            start_txt = "Habilitado" if not is_disabled else "Deshabilitado"
            return False, f"{state_txt} / Inicio: {start_txt}"
        except Exception as e:
            return False, f"No se pudo consultar ({e})"

    @classmethod
    def run_audit(cls):
        """Ejecuta todas las pruebas de privacidad y devuelve una lista de resultados."""
        results = []
        for check in cls.CHECKS:
            if check.get("is_service"):
                is_safe, detail = cls._check_service_disabled(check["service_name"])
                results.append({
                    **check,
                    "passed": is_safe,
                    "current_state": detail,
                })
            else:
                current_val = cls._read_dword(check["hkey"], check["path"], check["value_name"])
                passed = (current_val == check["expected_value"])
                if current_val is None:
                    state_str = f"No configurado (por defecto Windows expone datos; esperado: {check['expected_value']})"
                else:
                    state_str = f"Valor actual: {current_val} (esperado: {check['expected_value']})"

                results.append({
                    **check,
                    "passed": passed,
                    "current_state": state_str,
                })
        return results

    @classmethod
    def remediate_items(cls, selected_checks):
        """Aplica la solución únicamente a los controles seleccionados por el usuario."""
        ui_logs = []
        registry_audit_entries = []

        for item in selected_checks:
            if item.get("is_service"):
                svc = item["service_name"]
                try:
                    subprocess.run(
                        ["sc", "stop", svc],
                        capture_output=True,
                        text=True,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                    res = subprocess.run(
                        ["sc", "config", svc, "start=", "disabled"],
                        capture_output=True,
                        text=True,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                    if res.returncode == 0:
                        msg = f"[PRIVACIDAD CORREGIDA] Servicio {svc} detenido y deshabilitado."
                        ui_logs.append(msg)
                        registry_audit_entries.append(msg)
                    else:
                        ui_logs.append(f"[ERROR SERVICIO] No se pudo deshabilitar {svc}: {res.stderr.strip()}")
                except Exception as e:
                    ui_logs.append(f"[ERROR SERVICIO] {svc}: {e}")
            else:
                hkey = item["hkey"]
                path = item["path"]
                val_name = item["value_name"]
                expected = item["expected_value"]
                full_display = f"{item['root_label']}\\{path}\\{val_name} = {expected}"

                try:
                    with winreg.CreateKeyEx(hkey, path, 0, winreg.KEY_SET_VALUE) as key:
                        winreg.SetValueEx(key, val_name, 0, item["expected_type"], expected)
                    msg = f"[PRIVACIDAD CORREGIDA] {full_display}"
                    ui_logs.append(msg)
                    registry_audit_entries.append(msg)
                except OSError as e:
                    ui_logs.append(f"[ERROR REGISTRO] {full_display}: {e}")

        return ui_logs, registry_audit_entries
    
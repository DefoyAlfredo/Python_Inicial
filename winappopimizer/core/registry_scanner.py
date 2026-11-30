import os
import re
import winreg


class RegistryScanner:
    ROOT_MAP = {
        "HKCU": winreg.HKEY_CURRENT_USER,
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
        "HKCR": winreg.HKEY_CLASSES_ROOT,
    }

    SCAN_TARGETS = [
        ("HKCU", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", "DisplayIcon"),
        ("HKLM", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", "DisplayIcon"),
        ("HKLM", r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall", "DisplayIcon"),
        ("HKCU", r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths", ""),
        ("HKLM", r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths", ""),
    ]

    @classmethod
    def _extract_path(cls, raw_value):
        if not raw_value or not isinstance(raw_value, str):
            return None
        expanded = os.path.expandvars(raw_value.strip())
        if not expanded:
            return None

        expanded = re.sub(r",\s*-?\d+$", "", expanded).strip()
        if expanded.startswith('"'):
            end_q = expanded.find('"', 1)
            if end_q != -1:
                expanded = expanded[1:end_q]
        else:
            if not os.path.exists(expanded):
                m = re.match(r"^(.*?\.(?:exe|dll|ico|msc|bat|cmd))(?:\s+.*)?$", expanded, flags=re.IGNORECASE)
                if m:
                    expanded = m.group(1)

        expanded = expanded.strip().strip('"')
        if not expanded or expanded.startswith("\\\\") or "://" in expanded:
            return None
        return expanded

    @classmethod
    def scan_invalid_entries(cls, selected_roots, deep_scan=False, progress_callback=None):
        """
        Escanea entradas con rutas faltantes en las colmenas seleccionadas.
        progress_callback(fraction_0_to_1, detail_text) se invoca durante el recorrido.
        """
        findings = []
        active = set(selected_roots)

        targets = [t for t in cls.SCAN_TARGETS if t[0] in active]
        total_targets = max(len(targets), 1)

        if progress_callback:
            progress_callback(0.0, "Iniciando escaneo del registro...")

        for t_idx, (root_label, subkey_path, specific_value) in enumerate(targets):
            hkey = cls.ROOT_MAP.get(root_label)
            base_progress = t_idx / total_targets
            slice_progress = 1.0 / total_targets

            if progress_callback:
                progress_callback(base_progress, f"Analizando {root_label}\\{subkey_path}...")

            if not hkey:
                continue

            try:
                with winreg.OpenKey(hkey, subkey_path, 0, winreg.KEY_READ) as parent:
                    sub_count = winreg.QueryInfoKey(parent)[0]
                    for i in range(sub_count):
                        if progress_callback and sub_count > 0 and (i % 5 == 0 or i == sub_count - 1):
                            inner_frac = (i + 1) / sub_count
                            pct = min(base_progress + inner_frac * slice_progress, 0.99)
                            progress_callback(pct, f"[{root_label}] {subkey_path} ({i + 1}/{sub_count})")

                        try:
                            child_name = winreg.EnumKey(parent, i)
                            child_path = f"{subkey_path}\\{child_name}"
                            with winreg.OpenKey(hkey, child_path, 0, winreg.KEY_READ) as child:
                                if specific_value:
                                    try:
                                        val, _ = winreg.QueryValueEx(child, specific_value)
                                        target_file = cls._extract_path(val)
                                        if target_file and not os.path.exists(target_file):
                                            findings.append({
                                                "root_label": root_label,
                                                "hkey": hkey,
                                                "key_path": child_path,
                                                "value_name": specific_value,
                                                "missing_path": target_file,
                                                "reason": "Archivo de icono/referencia inexistente",
                                            })
                                    except OSError:
                                        pass
                                else:
                                    try:
                                        val, _ = winreg.QueryValueEx(child, "")
                                        target_file = cls._extract_path(val)
                                        if target_file and not os.path.exists(target_file):
                                            findings.append({
                                                "root_label": root_label,
                                                "hkey": hkey,
                                                "key_path": child_path,
                                                "value_name": "",
                                                "missing_path": target_file,
                                                "reason": "Ejecutable en App Paths no encontrado",
                                            })
                                    except OSError:
                                        pass

                                if deep_scan:
                                    val_count = winreg.QueryInfoKey(child)[1]
                                    for v_idx in range(val_count):
                                        try:
                                            v_name, v_data, v_type = winreg.EnumValue(child, v_idx)
                                            if v_type in (winreg.REG_SZ, winreg.REG_EXPAND_SZ):
                                                if v_name.lower() in ("uninstallstring", "quietuninstallstring", "modifypath"):
                                                    continue
                                                target_file = cls._extract_path(v_data)
                                                if target_file and not os.path.exists(target_file):
                                                    already = any(
                                                        f["root_label"] == root_label
                                                        and f["key_path"] == child_path
                                                        and f["value_name"] == v_name
                                                        for f in findings
                                                    )
                                                    if not already:
                                                        findings.append({
                                                            "root_label": root_label,
                                                            "hkey": hkey,
                                                            "key_path": child_path,
                                                            "value_name": v_name,
                                                            "missing_path": target_file,
                                                            "reason": "Ruta de archivo faltante (Deep scan)",
                                                        })
                                        except OSError:
                                            continue
                        except OSError:
                            continue
            except OSError:
                continue

        if progress_callback:
            progress_callback(1.0, f"Escaneo completado ({len(findings)} encontrada(s)).")

        return findings

    @classmethod
    def delete_selected_entries(cls, entries):
        """Elimina los valores seleccionados del Registro y devuelve (ui_logs, cleaned_entries)."""
        ui_logs = []
        cleaned_entries = []

        for item in entries:
            root_label = item["root_label"]
            hkey = item["hkey"]
            key_path = item["key_path"]
            val_name = item["value_name"]
            full_display = f"{root_label}\\{key_path}" + (f"\\{val_name}" if val_name else " (Predeterminado)")

            try:
                with winreg.OpenKey(hkey, key_path, 0, winreg.KEY_SET_VALUE) as key:
                    winreg.DeleteValue(key, val_name)
                msg = f"[ELIMINADO REGISTRO] {full_display} (faltaba: {item['missing_path']})"
                ui_logs.append(msg)
                cleaned_entries.append(msg)
            except OSError as e:
                ui_logs.append(f"[ERROR REGISTRO] {full_display}: {e}")

        return ui_logs, cleaned_entries
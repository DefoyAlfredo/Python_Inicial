import os
import re
import shlex
import subprocess
import winreg


class SoftwareUninstaller:
    UNINSTALL_PATHS = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]

    SEARCH_ROOTS = [
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node"),
    ]

    ROOT_NAMES = {
        winreg.HKEY_CURRENT_USER: "HKCU",
        winreg.HKEY_LOCAL_MACHINE: "HKLM",
        winreg.HKEY_CLASSES_ROOT: "HKCR",
    }

    PROTECTED_KEYS = {
        "microsoft",
        "windows",
        "classes",
        "clients",
        "policies",
        "registeredapplications",
        "wow6432node",
    }

    GENERIC_WORDS = {
        "the", "for", "and", "with", "app", "tool", "tools", "utility",
        "utilities", "client", "server", "setup", "update", "driver",
        "drivers", "runtime", "redistributable", "python", "visual",
        "studio", "microsoft", "windows", "intel", "amd", "nvidia",
    }

    @classmethod
    def get_installed_apps(cls):
        """Devuelve una lista ordenada de programas con comando de desinstalación."""
        apps = []
        seen = set()

        for root, path in cls.UNINSTALL_PATHS:
            try:
                with winreg.OpenKey(root, path, 0, winreg.KEY_READ) as parent_key:
                    subkey_count = winreg.QueryInfoKey(parent_key)[0]
                    for i in range(subkey_count):
                        try:
                            subkey_name = winreg.EnumKey(parent_key, i)
                            with winreg.OpenKey(parent_key, subkey_name, 0, winreg.KEY_READ) as item_key:
                                name = cls._safe_query(item_key, "DisplayName")
                                if not name or not str(name).strip():
                                    continue

                                uninstall_cmd = (
                                    cls._safe_query(item_key, "QuietUninstallString")
                                    or cls._safe_query(item_key, "UninstallString")
                                    or ""
                                )
                                publisher = cls._safe_query(item_key, "Publisher") or ""
                                version = cls._safe_query(item_key, "DisplayVersion") or ""

                                name_str = str(name).strip()
                                ver_str = str(version).strip()
                                unique_id = (name_str.lower(), ver_str.lower())
                                if unique_id in seen:
                                    continue
                                seen.add(unique_id)

                                apps.append({
                                    "name": name_str,
                                    "version": ver_str,
                                    "publisher": str(publisher).strip(),
                                    "uninstall_cmd": str(uninstall_cmd).strip(),
                                })
                        except OSError:
                            continue
            except OSError:
                continue

        apps.sort(key=lambda x: x["name"].lower())
        return apps

    @staticmethod
    def _safe_query(key, value_name):
        try:
            val, _ = winreg.QueryValueEx(key, value_name)
            return val
        except OSError:
            return None

    @staticmethod
    def _split_args(raw_args):
        if not raw_args:
            return []
        try:
            return shlex.split(raw_args, posix=False)
        except ValueError:
            return raw_args.split()

    @classmethod
    def _build_command(cls, raw_cmd):
        """Expande variables y separa ejecutable + argumentos de forma segura."""
        cmd = os.path.expandvars(raw_cmd.strip())
        if not cmd:
            return None

        if cmd.startswith('"'):
            end_quote = cmd.find('"', 1)
            if end_quote != -1:
                exe = cmd[1:end_quote]
                rest_args = cls._split_args(cmd[end_quote + 1 :].strip())
                return [exe] + rest_args

        lower_cmd = cmd.lower()
        for ext in (".exe", ".msi", ".bat", ".cmd"):
            idx = lower_cmd.find(ext)
            if idx != -1:
                candidate_exe = cmd[: idx + len(ext)].strip()
                if os.path.exists(candidate_exe) or os.path.basename(candidate_exe).lower() == "msiexec.exe":
                    rest_args = cls._split_args(cmd[idx + len(ext) :].strip())
                    if ext == ".msi":
                        filtered = [a for a in rest_args if a.lower() not in ("/i", "/x")]
                        return ["msiexec.exe", "/x", candidate_exe] + filtered
                    return [candidate_exe] + rest_args

        return cls._split_args(cmd)

    @classmethod
    def uninstall_app(cls, app_info):
        """Ejecuta el desinstalador del programa y devuelve (ok, mensaje)."""
        raw_cmd = app_info.get("uninstall_cmd", "").strip()
        if not raw_cmd:
            return False, f"'{app_info['name']}' no tiene UninstallString registrado en Windows."

        cmd_list = cls._build_command(raw_cmd)
        if not cmd_list:
            return False, "No se pudo interpretar el comando de desinstalación."

        normalized = []
        for arg in cmd_list:
            if arg.lower() == "/i":
                normalized.append("/x")
            elif re.match(r"^/i\{.+\}$", arg, flags=re.IGNORECASE):
                normalized.append("/x" + arg[2:])
            else:
                normalized.append(arg)

        try:
            completed = subprocess.run(normalized, shell=False)
            if completed.returncode in (0, 3010):
                return True, f"Desinstalación finalizada para '{app_info['name']}' (código {completed.returncode})."
            return False, f"El desinstalador de '{app_info['name']}' finalizó con código {completed.returncode}."
        except FileNotFoundError:
            return False, f"No se encontró el ejecutable del desinstalador: {normalized[0]}"
        except OSError as e:
            return False, f"Error del sistema al lanzar desinstalador ({normalized[0]}): {e}"

    @classmethod
    def clean_registry_leftovers(cls, app_name, publisher=""):
        """Busca y elimina claves residuales en el registro asociadas al programa."""
        logs = []
        terms = set()

        clean_name = app_name.strip().lower()
        if len(clean_name) >= 3 and clean_name not in cls.GENERIC_WORDS:
            terms.add(clean_name)
            first_word = re.sub(r"[^a-z0-9_-]", "", clean_name.split()[0])
            if len(first_word) >= 4 and first_word not in cls.GENERIC_WORDS:
                terms.add(first_word)

        clean_pub = publisher.strip().lower()
        if (
            clean_pub
            and len(clean_pub) >= 4
            and clean_pub not in cls.PROTECTED_KEYS
            and clean_pub not in cls.GENERIC_WORDS
        ):
            terms.add(clean_pub)

        if not terms:
            return ["No se generaron términos específicos (sin riesgo de falsos positivos) para buscar restos."]

        for root, base_path in cls.SEARCH_ROOTS:
            try:
                with winreg.OpenKey(root, base_path, 0, winreg.KEY_READ) as base_key:
                    count = winreg.QueryInfoKey(base_key)[0]
                    subkeys_to_delete = []

                    for i in range(count):
                        try:
                            sub_name = winreg.EnumKey(base_key, i)
                            low_sub = sub_name.lower()
                            if low_sub in cls.PROTECTED_KEYS:
                                continue
                            if any(t in low_sub for t in terms):
                                subkeys_to_delete.append(sub_name)
                        except OSError:
                            continue

                    root_label = cls.ROOT_NAMES.get(root, "REG")
                    for sub_name in subkeys_to_delete:
                        full_sub = f"{base_path}\\{sub_name}"
                        display_full = f"{root_label}\\{full_sub}"
                        if cls._delete_key_tree(root, full_sub):
                            logs.append(f"[ELIMINADA CLAVE] {display_full}")
                        else:
                            logs.append(f"[ERROR AL ELIMINAR] {display_full}")
            except OSError:
                continue

        if not logs:
            logs.append("No se encontraron claves residuales coincidentes en SOFTWARE.")

        return logs

    @classmethod
    def _delete_key_tree(cls, root, key_path):
        """Elimina recursivamente una subclave y todo su árbol."""
        try:
            with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
                while True:
                    try:
                        subkey_name = winreg.EnumKey(key, 0)
                        if not cls._delete_key_tree(root, f"{key_path}\\{subkey_name}"):
                            return False
                    except OSError:
                        break
            winreg.DeleteKey(root, key_path)
            return True
        except OSError:
            return False
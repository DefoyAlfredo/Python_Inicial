from datetime import datetime
import os
import platform
import threading
from tkinter import filedialog, messagebox
import webbrowser
import customtkinter as ctk
from core.cleaner import SystemCleaner
from core.privacy_auditor import PrivacyAuditor
from core.registry_scanner import RegistryScanner
from core.registry_tweaks import RegistryOptimizer
from core.uninstaller import SoftwareUninstaller


ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WinOptimizer & Diagnostico — Alfredo Damián Defoy (DefoySystem)")
        self.geometry("860x650")
        self.resizable(False, False)

        self.installed_apps = []
        self.filtered_apps = []
        self._pending_logs = []
        self.registry_clean_history = []

        self.tabview = ctk.CTkTabview(self, width=820, height=390)
        self.tabview.pack(pady=10, padx=20)

        self.tab_clean = self.tabview.add("Limpieza del Sistema")
        self.tab_regclean = self.tabview.add("Limpiar Registro")
        self.tab_tweaks = self.tabview.add("Optimización y Privacidad")
        self.tab_uninstall = self.tabview.add("Desinstalador")
        self.tab_diag = self.tabview.add("Diagnóstico OS")

        # Consola de logs
        self.log_box = ctk.CTkTextbox(self, width=820, height=130, font=("Consolas", 12))
        self.log_box.pack(pady=5, padx=20)

        # Barra de acciones de log + firma
        bottom_bar = ctk.CTkFrame(self, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=20, pady=(2, 6))

        btn_save_reg_log = ctk.CTkButton(
            bottom_bar,
            text="Guardar Log de Registro...",
            width=185,
            height=26,
            font=("Arial", 11),
            command=lambda: self.prompt_save_registry_log(ask_first=False),
        )
        btn_save_reg_log.pack(side="left")

        GIT_URL = "https://github.com/DefoyAlfredo"

        footer_frame = ctk.CTkFrame(bottom_bar, fg_color="transparent")
        footer_frame.pack(side="right")

        lbl_author = ctk.CTkLabel(
            footer_frame,
            text="Alfredo Damián Defoy | Defoy System — ",
            font=("Consolas", 11),
            text_color="#888888",
        )
        lbl_author.pack(side="left")

        lbl_git = ctk.CTkLabel(
            footer_frame,
            text=GIT_URL,
            font=("Consolas", 11, "underline"),
            text_color="#4da6ff",
            cursor="hand2",
        )
        lbl_git.pack(side="left")
        lbl_git.bind("<Button-1>", lambda _e: webbrowser.open_new_tab(GIT_URL))
        lbl_git.bind("<Enter>", lambda _e: lbl_git.configure(text_color="#80c1ff"))
        lbl_git.bind("<Leave>", lambda _e: lbl_git.configure(text_color="#4da6ff"))

        self.setup_clean_tab()
        self.setup_regclean_tab()
        self.setup_tweaks_tab()
        self.setup_uninstall_tab()
        self.setup_diag_tab()

        for msg in self._pending_logs:
            self.log_box.insert("end", f"> {msg}\n")
        self._pending_logs.clear()
        self.log("Desarrollado por Alfredo Damián Defoy — Defoy System.")
        self.log("Sistema listo. Ejecutando con privilegios de Administrador.")

    def log(self, text):
        if not hasattr(self, "log_box"):
            self._pending_logs.append(text)
            return
        self.log_box.insert("end", f"> {text}\n")
        self.log_box.see("end")

    def _copy_reg_path(self, full_path):
        self.clipboard_clear()
        self.clipboard_append(full_path)
        self.log(f"Ruta copiada al portapapeles: {full_path}")

    def record_cleaned_registry(self, entries, context_label):
        """Registra entradas limpiadas y pregunta al usuario si desea guardar el archivo de log."""
        if not entries:
            return
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for item in entries:
            self.registry_clean_history.append(f"[{timestamp}] ({context_label}) {item}")
        self.prompt_save_registry_log(ask_first=True, latest_entries=entries, context_label=context_label)

    def prompt_save_registry_log(self, ask_first=True, latest_entries=None, context_label="Limpieza de Registro"):
        entries_to_save = latest_entries if latest_entries else self.registry_clean_history
        if not entries_to_save:
            messagebox.showinfo("Log de Registro", "Todavía no se han limpiado entradas del Registro en esta sesión.")
            return

        if ask_first:
            want_save = messagebox.askyesno(
                "Guardar log de registro",
                f"Se limpiaron {len(entries_to_save)} entrada(s) del Registro de Windows ({context_label}).\n\n"
                "¿Deseas guardar el detalle en un archivo de log?",
            )
            if not want_save:
                return

        default_name = f"registro_limpiado_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_path = filedialog.asksaveasfilename(
            title="Guardar log de registros limpiados",
            defaultextension=".log",
            initialfile=default_name,
            filetypes=[("Archivo de Log (*.log)", "*.log"), ("Archivo de Texto (*.txt)", "*.txt")],
        )
        if not file_path:
            self.log("Guardado de log de registro cancelado por el usuario.")
            return

        try:
            header = (
                "============================================================\n"
                "REPORTE DE LIMPIEZA DE REGISTRO DE WINDOWS\n"
                "Herramienta: WinOptimizer & Diagnostico — Defoy System\n"
                "Autor: Alfredo Damián Defoy\n"
                f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Equipo: {os.environ.get('COMPUTERNAME', 'N/A')} | Usuario: {os.environ.get('USERNAME', 'N/A')}\n"
                "============================================================\n\n"
            )
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(header)
                for line in entries_to_save:
                    f.write(line + "\n")
            self.log(f"Log de registros limpiados guardado en: {file_path}")
        except OSError as e:
            messagebox.showerror("Error al guardar", f"No se pudo guardar el archivo de log:\n{e}")

    # --- PESTAÑA 1: LIMPIEZA ---
    def setup_clean_tab(self):
        self.chk_kill_browsers = ctk.CTkCheckBox(
            self.tab_clean, text="Cerrar navegadores antes de limpiar (Chrome, Edge, IE)"
        )
        self.chk_kill_browsers.pack(anchor="w", pady=10, padx=20)
        self.chk_kill_browsers.select()

        self.chk_temp = ctk.CTkCheckBox(
            self.tab_clean, text="Limpiar archivos temporales (%TEMP%, Windows\\Temp, Prefetch)"
        )
        self.chk_temp.pack(anchor="w", pady=10, padx=20)
        self.chk_temp.select()

        self.chk_tray = ctk.CTkCheckBox(
            self.tab_clean, text="Limpiar caché de iconos de notificación (Reinicia Explorer.exe)"
        )
        self.chk_tray.pack(anchor="w", pady=10, padx=20)

        btn_run_clean = ctk.CTkButton(
            self.tab_clean,
            text="Ejecutar Limpieza Ahora",
            command=self.run_cleaning,
            fg_color="#2ecc71",
            hover_color="#27ae60",
        )
        btn_run_clean.pack(pady=20)

    def run_cleaning(self):
        if self.chk_kill_browsers.get():
            killed = SystemCleaner.kill_processes(["chrome.exe", "msedge.exe", "iexplore.exe"])
            if killed:
                self.log(f"Procesos cerrados: {', '.join(set(killed))}")

        if self.chk_temp.get():
            files, mb = SystemCleaner.clean_temp_folders()
            self.log(f"Limpieza de temporales: {files} elementos eliminados ({mb} MB liberados).")

        if self.chk_tray.get():
            if messagebox.askyesno("Confirmar", "¿Limpiar iconos de notificación? Se reiniciará la barra de tareas."):
                _, res, cleaned_entries = SystemCleaner.clean_tray_notify(reload_explorer=True)
                for r in res:
                    self.log(r)
                if cleaned_entries:
                    self.record_cleaned_registry(cleaned_entries, "TrayNotify")

    # --- PESTAÑA 2: LIMPIAR REGISTRO ---
    def setup_regclean_tab(self):
        self.reg_findings = []
        self.reg_check_vars = []
        self._reg_scanning = False

        top_opts = ctk.CTkFrame(self.tab_regclean, fg_color="transparent")
        top_opts.pack(fill="x", padx=15, pady=(6, 2))

        self.chk_reg_hkcu = ctk.CTkCheckBox(top_opts, text="HKEY_CURRENT_USER")
        self.chk_reg_hkcu.pack(side="left", padx=(0, 15))
        self.chk_reg_hkcu.select()

        self.chk_reg_hklm = ctk.CTkCheckBox(top_opts, text="HKEY_LOCAL_MACHINE")
        self.chk_reg_hklm.pack(side="left", padx=(0, 15))
        self.chk_reg_hklm.select()

        self.chk_reg_deep = ctk.CTkCheckBox(top_opts, text="Búsqueda profunda (Deep scan)")
        self.chk_reg_deep.pack(side="left", padx=(0, 15))

        self.btn_reg_scan = ctk.CTkButton(
            top_opts,
            text="Escanear Registro",
            width=150,
            command=self.run_reg_scan,
        )
        self.btn_reg_scan.pack(side="right")

        prog_frame = ctk.CTkFrame(self.tab_regclean, fg_color="transparent")
        prog_frame.pack(fill="x", padx=15, pady=(4, 2))

        self.reg_progress_bar = ctk.CTkProgressBar(prog_frame, height=14)
        self.reg_progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.reg_progress_bar.set(0)

        self.lbl_reg_progress = ctk.CTkLabel(
            prog_frame,
            text="0% — Listo",
            width=260,
            anchor="e",
            font=("Consolas", 11),
            text_color="#aaaaaa",
        )
        self.lbl_reg_progress.pack(side="right")

        self.reg_results_frame = ctk.CTkScrollableFrame(self.tab_regclean, width=780, height=195)
        self.reg_results_frame.pack(pady=6, padx=15)

        lbl_empty = ctk.CTkLabel(
            self.reg_results_frame,
            text="Pulsa 'Escanear Registro' para buscar referencias rotas en las colmenas seleccionadas.",
            text_color="#aaaaaa",
        )
        lbl_empty.pack(pady=20)

        bottom_btns = ctk.CTkFrame(self.tab_regclean, fg_color="transparent")
        bottom_btns.pack(pady=(2, 6))

        self.btn_reg_delete = ctk.CTkButton(
            bottom_btns,
            text="Limpiar Seleccionados",
            fg_color="#e74c3c",
            hover_color="#c0392b",
            width=200,
            command=self.run_reg_delete,
        )
        self.btn_reg_delete.pack(side="left", padx=10)

    def _set_reg_progress(self, fraction, detail=""):
        pct = int(max(0.0, min(1.0, fraction)) * 100)
        self.reg_progress_bar.set(max(0.0, min(1.0, fraction)))
        short_detail = detail if len(detail) <= 36 else "..." + detail[-33:]
        suffix = f" — {short_detail}" if short_detail else ""
        self.lbl_reg_progress.configure(text=f"{pct}%{suffix}")

    def run_reg_scan(self):
        if self._reg_scanning:
            return

        roots = []
        if self.chk_reg_hkcu.get():
            roots.append("HKCU")
        if self.chk_reg_hklm.get():
            roots.append("HKLM")

        if not roots:
            messagebox.showwarning("Aviso", "Selecciona al menos una colmena del Registro (HKCU o HKLM).")
            return

        deep = bool(self.chk_reg_deep.get())
        self._reg_scanning = True
        self.btn_reg_scan.configure(state="disabled")
        self.btn_reg_delete.configure(state="disabled")
        self._set_reg_progress(0.0, "Preparando...")
        self.log(f"Escaneando registro en {', '.join(roots)} (deep={deep})...")

        for widget in self.reg_results_frame.winfo_children():
            widget.destroy()
        self.reg_check_vars.clear()
        ctk.CTkLabel(
            self.reg_results_frame,
            text="Buscando entradas en el Registro de Windows...",
            text_color="#4da6ff",
        ).pack(pady=20)

        def on_progress(frac, text):
            self.after(0, lambda f=frac, t=text: self._set_reg_progress(f, t))

        def worker():
            results = RegistryScanner.scan_invalid_entries(roots, deep_scan=deep, progress_callback=on_progress)
            self.after(0, lambda r=results: self._finish_reg_scan(r))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_reg_scan(self, results):
        self.reg_findings = results
        self._reg_scanning = False
        self.btn_reg_scan.configure(state="normal")
        self.btn_reg_delete.configure(state="normal")
        self._set_reg_progress(1.0, f"{len(self.reg_findings)} hallazgo(s)")

        for widget in self.reg_results_frame.winfo_children():
            widget.destroy()
        self.reg_check_vars.clear()

        if not self.reg_findings:
            ctk.CTkLabel(
                self.reg_results_frame,
                text="No se encontraron referencias rotas en las rutas analizadas.",
                text_color="#2ecc71",
            ).pack(pady=20)
            self.log("Escaneo de registro finalizado: 0 entradas inválidas detectadas.")
            return

        for idx, item in enumerate(self.reg_findings):
            var = ctk.BooleanVar(value=True)
            val_label = item["value_name"] if item["value_name"] else "(Predeterminado)"
            full_reg_path = f"{item['root_label']}\\{item['key_path']}\\{val_label}"
            texto = f"{full_reg_path}\n  ↳ Ruta faltante: {item['missing_path']}"

            row_frame = ctk.CTkFrame(self.reg_results_frame, fg_color="#242424", corner_radius=6)
            row_frame.pack(fill="x", pady=3, padx=4)

            chk = ctk.CTkCheckBox(
                row_frame,
                text="",
                variable=var,
                width=24,
            )
            chk.pack(side="left", padx=(8, 2), pady=6)

            lbl_path = ctk.CTkLabel(
                row_frame,
                text=texto,
                font=("Consolas", 11),
                wraplength=610,
                justify="left",
                anchor="w",
            )
            lbl_path.pack(side="left", padx=(4, 8), pady=6, fill="x", expand=True)
            lbl_path.bind("<Button-1>", lambda _e, v=var: v.set(not v.get()))

            btn_copy = ctk.CTkButton(
                row_frame,
                text="Copiar ruta",
                width=90,
                height=24,
                font=("Arial", 11),
                command=lambda p=full_reg_path: self._copy_reg_path(p),
            )
            btn_copy.pack(side="right", padx=8, pady=6)

            self.reg_check_vars.append(var)

        self.log(f"Escaneo finalizado: {len(self.reg_findings)} entrada(s) candidata(s) encontradas.")

    def run_reg_delete(self):
        if self._reg_scanning:
            return

        selected = [
            item for item, var in zip(self.reg_findings, self.reg_check_vars)
            if var.get()
        ]
        if not selected:
            messagebox.showinfo("Sin selección", "Marca al menos una entrada del listado para limpiar.")
            return

        if not messagebox.askyesno(
            "Confirmar limpieza de Registro",
            f"¿Eliminar {len(selected)} entrada(s) seleccionada(s) del Registro de Windows?",
        ):
            return

        ui_logs, cleaned_entries = RegistryScanner.delete_selected_entries(selected)
        for line in ui_logs:
            self.log(line)

        if cleaned_entries:
            self.record_cleaned_registry(cleaned_entries, "Escáner de Registro")

        self.run_reg_scan()

    # --- PESTAÑA 3: AUDITORÍA Y PRIVACIDAD ---
    def setup_tweaks_tab(self):
        self.privacy_results = []
        self.privacy_check_vars = []

        header_frame = ctk.CTkFrame(self.tab_tweaks, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=(8, 4))

        lbl_title = ctk.CTkLabel(
            header_frame,
            text="Auditoría de Privacidad y Telemetría del SO",
            font=("Arial", 14, "bold"),
        )
        lbl_title.pack(side="left")

        btn_audit = ctk.CTkButton(
            header_frame,
            text="Ejecutar Prueba de Privacidad",
            width=200,
            command=self.run_privacy_audit,
        )
        btn_audit.pack(side="right")

        self.lbl_privacy_summary = ctk.CTkLabel(
            self.tab_tweaks,
            text="Presiona 'Ejecutar Prueba de Privacidad' para analizar el estado actual del sistema.",
            font=("Consolas", 11),
            text_color="#aaaaaa",
        )
        self.lbl_privacy_summary.pack(anchor="w", padx=15, pady=(2, 4))

        self.privacy_scroll = ctk.CTkScrollableFrame(self.tab_tweaks, width=780, height=205)
        self.privacy_scroll.pack(padx=15, pady=4)

        bottom_frame = ctk.CTkFrame(self.tab_tweaks, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=15, pady=(4, 6))

        self.switch_drag = ctk.CTkSwitch(
            bottom_frame,
            text="Mostrar contenido al arrastrar (DragFullWindows)",
            command=self.toggle_drag,
            font=("Arial", 11),
        )
        self.switch_drag.select()
        self.switch_drag.pack(side="left")

        self.btn_fix_privacy = ctk.CTkButton(
            bottom_frame,
            text="Solucionar Problemas Seleccionados",
            fg_color="#e67e22",
            hover_color="#d35400",
            width=240,
            command=self.run_privacy_remediation,
        )
        self.btn_fix_privacy.pack(side="right")

    def run_privacy_audit(self):
        self.log("Ejecutando auditoría de privacidad del Sistema Operativo...")
        self.privacy_results = PrivacyAuditor.run_audit()

        for widget in self.privacy_scroll.winfo_children():
            widget.destroy()
        self.privacy_check_vars.clear()

        exposed_count = sum(1 for r in self.privacy_results if not r["passed"])
        passed_count = len(self.privacy_results) - exposed_count

        if exposed_count == 0:
            self.lbl_privacy_summary.configure(
                text=f"Estado óptimo: {passed_count}/{len(self.privacy_results)} controles protegidos. Sin riesgos detectados.",
                text_color="#2ecc71",
            )
        else:
            self.lbl_privacy_summary.configure(
                text=f"Atención: {exposed_count} problema(s) de privacidad detectado(s) ({passed_count} protegido(s)). Marca los que deseas corregir:",
                text_color="#f39c12",
            )

        for item in self.privacy_results:
            is_ok = item["passed"]
            var = ctk.BooleanVar(value=not is_ok)

            card = ctk.CTkFrame(self.privacy_scroll, fg_color="#242424", corner_radius=6)
            card.pack(fill="x", pady=3, padx=4)

            if is_ok:
                badge = ctk.CTkLabel(
                    card,
                    text=" [OK] ",
                    font=("Consolas", 11, "bold"),
                    text_color="#2ecc71",
                    width=65,
                )
                badge.pack(side="left", padx=(8, 4), pady=6)
                var.set(False)
            else:
                chk = ctk.CTkCheckBox(
                    card,
                    text="",
                    variable=var,
                    width=24,
                )
                chk.pack(side="left", padx=(10, 4), pady=6)

            status_tag = "PROTEGIDO" if is_ok else "EXPUESTO"
            detail_text = (
                f"[{status_tag}] {item['name']}\n"
                f"  • {item['description']}\n"
                f"  • Estado: {item['current_state']}"
            )
            lbl_info = ctk.CTkLabel(
                card,
                text=detail_text,
                font=("Consolas", 11),
                wraplength=670,
                justify="left",
                anchor="w",
                text_color="#dcdcdc" if is_ok else "#ffffff",
            )
            lbl_info.pack(side="left", padx=6, pady=6, fill="x", expand=True)

            if not is_ok:
                lbl_info.bind("<Button-1>", lambda _e, v=var: v.set(not v.get()))

            self.privacy_check_vars.append(var)

        self.log(f"Auditoría de privacidad finalizada: {exposed_count} hallazgo(s) expuesto(s), {passed_count} seguro(s).")

    def run_privacy_remediation(self):
        if not self.privacy_results:
            messagebox.showinfo("Auditoría requerida", "Primero ejecuta 'Ejecutar Prueba de Privacidad' para detectar problemas.")
            return

        selected = [
            item for item, var in zip(self.privacy_results, self.privacy_check_vars)
            if not item["passed"] and var.get()
        ]

        if not selected:
            messagebox.showinfo("Sin acciones pendientes", "No hay problemas seleccionados para corregir (o el sistema ya está protegido).")
            return

        summary_list = "\n".join(f"• {s['name']} -> {s['remediation_label']}" for s in selected)
        confirm = messagebox.askyesno(
            "Confirmar corrección de privacidad",
            f"Se aplicarán las siguientes {len(selected)} corrección(es) en el sistema:\n\n"
            f"{summary_list}\n\n"
            "¿Deseas continuar?",
        )
        if not confirm:
            self.log("Remediación de privacidad cancelada por el usuario.")
            return

        ui_logs, audit_entries = PrivacyAuditor.remediate_items(selected)
        for line in ui_logs:
            self.log(line)

        if audit_entries:
            self.record_cleaned_registry(audit_entries, "Remediación de Privacidad")

        self.run_privacy_audit()

    def toggle_drag(self):
        state = bool(self.switch_drag.get())
        RegistryOptimizer.toggle_drag_full_windows(state)
        self.log(f"DragFullWindows establecido en: {'Activado' if state else 'Desactivado'}")

    # --- PESTAÑA 4: DESINSTALADOR ---
    def setup_uninstall_tab(self):
        top_bar = ctk.CTkFrame(self.tab_uninstall, fg_color="transparent")
        top_bar.pack(fill="x", padx=15, pady=(10, 5))

        self.entry_search = ctk.CTkEntry(top_bar, placeholder_text="Buscar programa instalado...", width=420)
        self.entry_search.pack(side="left", padx=(0, 10))
        self.entry_search.bind("<KeyRelease>", lambda _e: self.filter_apps())

        btn_refresh = ctk.CTkButton(top_bar, text="Actualizar lista", width=130, command=self.load_apps)
        btn_refresh.pack(side="left")

        self.app_listbox = ctk.CTkComboBox(self.tab_uninstall, values=[], width=720)
        self.app_listbox.pack(pady=10, padx=15)

        self.chk_clean_reg = ctk.CTkCheckBox(
            self.tab_uninstall, text="Limpiar claves residuales del programa en el Registro al desinstalar"
        )
        self.chk_clean_reg.pack(anchor="w", padx=20, pady=5)
        self.chk_clean_reg.select()

        btn_frame = ctk.CTkFrame(self.tab_uninstall, fg_color="transparent")
        btn_frame.pack(pady=15)

        btn_uninstall = ctk.CTkButton(
            btn_frame,
            text="Desinstalar y Limpiar Registro",
            command=self.run_uninstall,
            fg_color="#e74c3c",
            hover_color="#c0392b",
            width=220,
        )
        btn_uninstall.pack(side="left", padx=10)

        btn_only_reg = ctk.CTkButton(
            btn_frame,
            text="Limpiar Solo Restos de Registro",
            command=self.run_only_reg_clean,
            width=210,
        )
        btn_only_reg.pack(side="left", padx=10)

        self.load_apps()

    def load_apps(self):
        self.installed_apps = SoftwareUninstaller.get_installed_apps()
        self.filter_apps()
        self.log(f"Cargados {len(self.installed_apps)} programas desde el registro de Windows.")

    def filter_apps(self):
        query = self.entry_search.get().strip().lower()
        if not query:
            self.filtered_apps = self.installed_apps
        else:
            self.filtered_apps = [
                a for a in self.installed_apps
                if query in a["name"].lower() or query in a["publisher"].lower()
            ]

        display_values = [
            f"{a['name']} ({a['version']})" if a["version"] else a["name"]
            for a in self.filtered_apps
        ]
        self.app_listbox.configure(values=display_values)
        if display_values:
            self.app_listbox.set(display_values[0])
        else:
            self.app_listbox.set("Sin coincidencias")

    def _get_selected_app(self):
        idx = self.app_listbox.cget("values")
        current = self.app_listbox.get()
        if not self.filtered_apps or current not in idx:
            messagebox.showwarning("Aviso", "Selecciona un programa válido de la lista.")
            return None
        selected_index = idx.index(current)
        return self.filtered_apps[selected_index]

    def run_uninstall(self):
        app = self._get_selected_app()
        if not app:
            return

        clean_reg = bool(self.chk_clean_reg.get())
        msg = f"¿Desinstalar '{app['name']}'?"
        if clean_reg:
            msg += "\nTambién se buscarán y eliminarán claves residuales en el Registro."

        if not messagebox.askyesno("Confirmar desinstalación", msg):
            return

        self.log(f"Iniciando desinstalación de: {app['name']}...")

        def worker():
            ok, status_msg = SoftwareUninstaller.uninstall_app(app)
            self.after(0, lambda: self.log(status_msg))

            if ok and clean_reg:
                reg_logs = SoftwareUninstaller.clean_registry_leftovers(app["name"], app["publisher"])
                cleaned_only = [line for line in reg_logs if line.startswith("[ELIMINADA")]
                for line in reg_logs:
                    self.after(0, lambda l=line: self.log(l))
                if cleaned_only:
                    self.after(
                        0,
                        lambda ce=cleaned_only, n=app["name"]: self.record_cleaned_registry(ce, f"Desinstalación: {n}"),
                    )
            elif not ok and clean_reg:
                self.after(
                    0,
                    lambda: self.log("Limpieza de registro omitida porque el desinstalador no completó correctamente."),
                )

            self.after(0, self.load_apps)

        threading.Thread(target=worker, daemon=True).start()

    def run_only_reg_clean(self):
        app = self._get_selected_app()
        if not app:
            return

        if not messagebox.askyesno(
            "Confirmar limpieza de registro",
            f"¿Buscar y eliminar claves residuales en el Registro para '{app['name']}'?",
        ):
            return

        self.log(f"Buscando restos de registro para: {app['name']}...")
        reg_logs = SoftwareUninstaller.clean_registry_leftovers(app["name"], app["publisher"])
        cleaned_only = [line for line in reg_logs if line.startswith("[ELIMINADA")]
        for line in reg_logs:
            self.log(line)
        if cleaned_only:
            self.record_cleaned_registry(cleaned_only, f"Restos de {app['name']}")

    # --- PESTAÑA 5: DIAGNÓSTICO ---
    def setup_diag_tab(self):
        info = (
            f"Equipo: {os.environ.get('COMPUTERNAME', 'N/A')}\n"
            f"Usuario: {os.environ.get('USERNAME', 'N/A')} | Dominio: {os.environ.get('USERDOMAIN', 'N/A')}\n"
            f"Sistema Operativo: {platform.system()} {platform.release()} (Build {platform.version()})\n"
            f"Arquitectura: {platform.machine()}\n"
            f"Directorio Windows: {os.environ.get('WINDIR', 'N/A')}"
        )
        lbl_info = ctk.CTkLabel(self.tab_diag, text=info, justify="left", font=("Consolas", 13))
        lbl_info.pack(pady=20, padx=20, anchor="w")
import ctypes
import os
import sys
import traceback

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

os.chdir(BASE_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def run_app():
    from gui.app_windows import App

    app = App()
    app.mainloop()


if __name__ == "__main__":
    if not is_admin():
        if getattr(sys, "frozen", False):
            params = " ".join(f'"{a}"' for a in sys.argv[1:])
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, BASE_DIR, 1)
        else:
            all_args = [os.path.abspath(__file__)] + sys.argv[1:]
            params = " ".join(f'"{a}"' for a in all_args)
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, BASE_DIR, 1)
        sys.exit(0)

    try:
        run_app()
    except Exception:
        err_text = traceback.format_exc()
        with open(os.path.join(BASE_DIR, "error.log"), "w", encoding="utf-8") as f:
            f.write(err_text)
        print("\n--- ERROR AL INICIAR LA APLICACIÓN ---")
        print(err_text)
        input("\nPresiona Enter para cerrar esta ventana...")
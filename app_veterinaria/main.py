import tkinter as tk 
from base_datos import inicializar_db
from ui import VeterinariaApp


def main() -> None:
    inicializar_db()
    root = tk.Tk()
    app = VeterinariaApp(root)
    root.mainloop()
    
    
if __name__ == "__main__":
    main()
    
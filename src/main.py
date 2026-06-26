import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseManager
from controllers import AppController
from views import MainWindow

def main():
    root = tk.Tk()
    root.title("Sistema de Gestion de Bases de Datos")
    root.geometry("800x600")
    root.resizable(True, True)
    
    db_manager = DatabaseManager()
    controller = AppController(db_manager)
    app = MainWindow(root, controller)
    
    root.mainloop()

if __name__ == "__main__":
    main()
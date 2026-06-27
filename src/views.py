import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import List, Dict, Any
from controllers import AppController
import config

class MainWindow:
    def __init__(self, root: tk.Tk, controller: AppController):
        self.root = root
        self.controller = controller
        self.current_table = None
        self.setup_ui()
        
    def setup_ui(self):
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            self.main_frame, 
            text="Sistema de Gestion de Bases de Datos",
            font=('Arial', 16, 'bold')
        )
        title_label.pack(pady=10)
        
        welcome_label = ttk.Label(
            self.main_frame,
            text="Bienvenido al sistema de gestion de bases de datos",
            font=('Arial', 12)
        )
        welcome_label.pack(pady=5)
        
        desc_label = ttk.Label(
            self.main_frame,
            text="Este sistema le permite crear y administrar bases de datos PostgreSQL",
            font=('Arial', 10)
        )
        desc_label.pack(pady=5)
        
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=20)
        
        create_db_btn = ttk.Button(
            button_frame,
            text="Crear Base de Datos",
            command=self.show_create_database_dialog,
            width=30
        )
        create_db_btn.pack(pady=5)
        
        existing_db_btn = ttk.Button(
            button_frame,
            text="Abrir Base de Datos Existente",
            command=self.show_open_database_dialog,
            width=30
        )
        existing_db_btn.pack(pady=5)
        
        self.status_frame = ttk.Frame(self.main_frame)
        self.status_frame.pack(fill=tk.X, pady=10)
        
        self.status_label = ttk.Label(
            self.status_frame,
            text="Estado: Conectando a PostgreSQL..."
        )
        self.status_label.pack(side=tk.LEFT)
        
        self.update_status()
        
    def update_status(self):
        if self.controller.is_connected():
            db_name = self.controller.get_current_database()
            if db_name:
                self.status_label.config(text=f"Estado: Conectado a la base de datos '{db_name}'")
            else:
                self.status_label.config(text="Estado: Conectado a PostgreSQL")
        else:
            self.status_label.config(text="Estado: Desconectado")
    
    def show_create_database_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Crear Base de Datos")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Nombre de la base de datos:").pack(pady=5)
        db_name_entry = ttk.Entry(frame, width=30)
        db_name_entry.pack(pady=5)
        db_name_entry.focus()
        
        info_label = ttk.Label(
            frame,
            text="Solo letras, numeros y guion bajo",
            font=('Arial', 9),
            foreground='gray'
        )
        info_label.pack(pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        def create_db():
            db_name = db_name_entry.get().strip()
            if not db_name:
                messagebox.showerror("Error", "Ingrese un nombre para la base de datos")
                return
            if self.controller.create_database(db_name):
                messagebox.showinfo("Exito", f"Base de datos '{db_name}' creada correctamente")
                dialog.destroy()
                self.update_status()
                self.show_table_management_window()
            else:
                messagebox.showerror("Error", "No se pudo crear la base de datos")
        
        ttk.Button(button_frame, text="Crear", command=create_db).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def show_open_database_dialog(self):
        databases = self.controller.get_database_list()
        if not databases:
            messagebox.showinfo("Info", "No hay bases de datos disponibles")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Abrir Base de Datos")
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Seleccione una base de datos:").pack(pady=5)
        
        listbox = tk.Listbox(frame, height=8)
        listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        for db in databases:
            listbox.insert(tk.END, db)
        
        if databases:
            listbox.selection_set(0)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=10)
        
        def open_db():
            selection = listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Seleccione una base de datos")
                return
            db_name = listbox.get(selection[0])
            if self.controller.switch_database(db_name):
                messagebox.showinfo("Exito", f"Base de datos '{db_name}' abierta")
                dialog.destroy()
                self.update_status()
                self.show_table_management_window()
            else:
                messagebox.showerror("Error", "No se pudo abrir la base de datos")
        
        ttk.Button(button_frame, text="Abrir", command=open_db).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def show_table_management_window(self):
        window = tk.Toplevel(self.root)
        window.title("Gestion de Tablas")
        window.geometry("900x700")
        window.transient(self.root)
        
        controller = TableManagementController(window, self.controller)
        controller.show()

class TableManagementController:
    def __init__(self, window: tk.Toplevel, controller: AppController):
        self.window = window
        self.controller = controller
        self.current_table = None
        self.setup_ui()
        self.load_tables()
    
    def setup_ui(self):
        self.main_frame = ttk.Frame(self.window, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(
            header_frame,
            text=f"Gestion de Tablas - Base de Datos: {self.controller.get_current_database()}",
            font=('Arial', 12, 'bold')
        ).pack(side=tk.LEFT)
        
        ttk.Button(
            header_frame,
            text="Crear Tablas",
            command=self.show_create_tables_dialog
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            header_frame,
            text="Actualizar",
            command=self.load_tables
        ).pack(side=tk.RIGHT, padx=5)
        
        paned = ttk.PanedWindow(self.main_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, pady=5)
        
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=3)
        
        ttk.Label(left_frame, text="Tablas disponibles:", font=('Arial', 10, 'bold')).pack(pady=5)
        
        table_frame = ttk.Frame(left_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.table_listbox = tk.Listbox(
            table_frame,
            yscrollcommand=scrollbar.set,
            height=20
        )
        self.table_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.table_listbox.yview)
        
        self.table_listbox.bind('<<ListboxSelect>>', self.on_table_select)
        
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(
            button_frame,
            text="Eliminar Tabla",
            command=self.delete_table
        ).pack(side=tk.LEFT, padx=2)
        
        self.right_frame = right_frame
        self.show_table_info("Seleccione una tabla para ver su contenido")
    
    def load_tables(self):
        self.table_listbox.delete(0, tk.END)
        tables = self.controller.get_tables()
        for table in tables:
            self.table_listbox.insert(tk.END, table)
        if tables:
            self.table_listbox.selection_set(0)
            self.on_table_select(None)
    
    def on_table_select(self, event):
        selection = self.table_listbox.curselection()
        if not selection:
            return
        table_name = self.table_listbox.get(selection[0])
        self.current_table = table_name
        self.show_table_content(table_name)
    
    def show_table_content(self, table_name: str):
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        
        header_frame = ttk.Frame(self.right_frame)
        header_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(
            header_frame,
            text=f"Tabla: {table_name}",
            font=('Arial', 11, 'bold')
        ).pack(side=tk.LEFT)
        
        btn_frame = ttk.Frame(header_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(
            btn_frame,
            text="Editar Estructura",
            command=self.show_edit_structure_dialog
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            btn_frame,
            text="Agregar Registro",
            command=self.show_add_record_dialog
        ).pack(side=tk.LEFT, padx=2)
        
        schema = self.controller.get_table_schema(table_name)
        if schema:
            schema_frame = ttk.Frame(self.right_frame)
            schema_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(schema_frame, text="Estructura:", font=('Arial', 9, 'bold')).pack(anchor=tk.W)
            
            tree_frame = ttk.Frame(self.right_frame)
            tree_frame.pack(fill=tk.BOTH, expand=True, pady=5)
            
            columns = ['id'] + [col['name'] for col in schema if col['name'] != 'id']
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100, anchor=tk.W)
            
            scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            records = self.controller.get_records(table_name)
            for record in records:
                values = [record.get(col, '') for col in columns]
                tree.insert('', tk.END, values=values)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            tree.bind('<Double-Button-1>', lambda e: self.show_edit_record_dialog(table_name, tree))
            
            button_frame = ttk.Frame(self.right_frame)
            button_frame.pack(fill=tk.X, pady=5)
            
            ttk.Button(
                button_frame,
                text="Eliminar Registro Seleccionado",
                command=lambda: self.delete_selected_record(table_name, tree)
            ).pack(side=tk.LEFT, padx=2)
            
            ttk.Button(
                button_frame,
                text="Actualizar Datos",
                command=lambda: self.load_tables()
            ).pack(side=tk.LEFT, padx=2)
    
    def show_table_info(self, message: str):
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        label = ttk.Label(
            self.right_frame,
            text=message,
            font=('Arial', 11),
            foreground='gray'
        )
        label.pack(expand=True)
    
    def show_create_tables_dialog(self):
        dialog = tk.Toplevel(self.window)
        dialog.title("Crear Tablas")
        dialog.geometry("400x300")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(
            frame,
            text="Cantidad de tablas a crear",
            font=('Arial', 11)
        ).pack(pady=10)
        
        ttk.Label(
            frame,
            text=f"Minimo: {config.MIN_TABLES} | Maximo: {config.MAX_TABLES}",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5)
        
        var = tk.StringVar(value="1")
        spinbox = ttk.Spinbox(
            frame,
            from_=config.MIN_TABLES,
            to=config.MAX_TABLES,
            textvariable=var,
            width=10
        )
        spinbox.pack(pady=10)
        
        ttk.Label(
            frame,
            text="Ingrese el nombre de cada tabla cuando se solicite",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        def create_tables():
            try:
                count = int(var.get())
                if count < config.MIN_TABLES or count > config.MAX_TABLES:
                    messagebox.showerror("Error", f"El numero debe estar entre {config.MIN_TABLES} y {config.MAX_TABLES}")
                    return
                dialog.destroy()
                self.create_tables_sequentially(count)
            except ValueError:
                messagebox.showerror("Error", "Ingrese un numero valido")
        
        ttk.Button(button_frame, text="Crear", command=create_tables).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def create_tables_sequentially(self, count: int):
        for i in range(count):
            if not self.show_single_table_creation_dialog(i + 1, count):
                break
    
    def show_single_table_creation_dialog(self, current: int, total: int) -> bool:
        dialog = tk.Toplevel(self.window)
        dialog.title(f"Crear Tabla {current}/{total}")
        dialog.geometry("500x400")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(
            frame,
            text=f"Tabla {current} de {total}",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)
        
        ttk.Label(frame, text="Nombre de la tabla:").pack(pady=5)
        name_entry = ttk.Entry(frame, width=30)
        name_entry.pack(pady=5)
        name_entry.focus()
        
        ttk.Label(
            frame,
            text="La tabla se creara con las columnas: id (SERIAL), nombre (VARCHAR), descripcion (TEXT)",
            font=('Arial', 9),
            foreground='gray',
            wraplength=400
        ).pack(pady=10)
        
        ttk.Label(
            frame,
            text="Puede modificar la estructura posteriormente",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        result = [False]
        
        def create_single_table():
            table_name = name_entry.get().strip()
            if not table_name:
                messagebox.showerror("Error", "Ingrese un nombre para la tabla")
                return
            
            validation = self.controller.validate_table_name(table_name)
            if not validation.is_valid():
                messagebox.showerror("Error", "\n".join(validation.get_errors()))
                return
            
            columns = [
                {'name': 'id', 'type': 'SERIAL', 'primary_key': True},
                {'name': 'nombre', 'type': 'VARCHAR(100)'},
                {'name': 'descripcion', 'type': 'TEXT'}
            ]
            
            if self.controller.create_table(table_name, columns):
                messagebox.showinfo("Exito", f"Tabla '{table_name}' creada correctamente")
                result[0] = True
                dialog.destroy()
                self.load_tables()
            else:
                messagebox.showerror("Error", f"No se pudo crear la tabla '{table_name}'")
        
        ttk.Button(button_frame, text="Crear", command=create_single_table).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Saltar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        self.window.wait_window(dialog)
        return result[0]
    
    def delete_table(self):
        selection = self.table_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una tabla para eliminar")
            return
        
        table_name = self.table_listbox.get(selection[0])
        if not messagebox.askyesno("Confirmar", f"¿Eliminar la tabla '{table_name}'?"):
            return
        
        if self.controller.delete_table(table_name):
            messagebox.showinfo("Exito", f"Tabla '{table_name}' eliminada")
            self.load_tables()
        else:
            messagebox.showerror("Error", f"No se pudo eliminar la tabla '{table_name}'")
    
    def show_edit_structure_dialog(self):
        if not self.current_table:
            return
        
        dialog = tk.Toplevel(self.window)
        dialog.title(f"Editar Estructura - {self.current_table}")
        dialog.geometry("700x500")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(
            frame,
            text=f"Estructura de la tabla: {self.current_table}",
            font=('Arial', 11, 'bold')
        ).pack(pady=5)
        
        schema = self.controller.get_table_schema(self.current_table)
        
        columns_frame = ttk.Frame(frame)
        columns_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tree = ttk.Treeview(
            columns_frame,
            columns=('Nombre', 'Tipo', 'Nulable', 'Default'),
            show='headings',
            height=10
        )
        
        tree.heading('Nombre', text='Nombre')
        tree.heading('Tipo', text='Tipo')
        tree.heading('Nulable', text='Nulable')
        tree.heading('Default', text='Default')
        
        tree.column('Nombre', width=150)
        tree.column('Tipo', width=150)
        tree.column('Nulable', width=80)
        tree.column('Default', width=150)
        
        for col in schema:
            nullable = 'Si' if col['nullable'] else 'No'
            default = col['default'] or ''
            tree.insert('', tk.END, values=(col['name'], col['type'], nullable, default))
        
        scrollbar = ttk.Scrollbar(columns_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        def add_column():
            self.show_add_column_dialog(self.current_table, tree)
        
        def delete_column():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Advertencia", "Seleccione una columna")
                return
            values = tree.item(selection[0])['values']
            col_name = values[0]
            if col_name == 'id':
                messagebox.showwarning("Advertencia", "No se puede eliminar la columna 'id'")
                return
            if messagebox.askyesno("Confirmar", f"¿Eliminar la columna '{col_name}'?"):
                if self.controller.delete_column(self.current_table, col_name):
                    messagebox.showinfo("Exito", "Columna eliminada")
                    self.load_tables()
                    dialog.destroy()
                    self.show_edit_structure_dialog()
                else:
                    messagebox.showerror("Error", "No se pudo eliminar la columna")
        
        def rename_column():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Advertencia", "Seleccione una columna")
                return
            values = tree.item(selection[0])['values']
            col_name = values[0]
            if col_name == 'id':
                messagebox.showwarning("Advertencia", "No se puede renombrar la columna 'id'")
                return
            self.show_rename_column_dialog(self.current_table, col_name)
        
        def change_type():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Advertencia", "Seleccione una columna")
                return
            values = tree.item(selection[0])['values']
            col_name = values[0]
            if col_name == 'id':
                messagebox.showwarning("Advertencia", "No se puede cambiar el tipo de 'id'")
                return
            self.show_change_type_dialog(self.current_table, col_name)
        
        ttk.Button(button_frame, text="Agregar Columna", command=add_column).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Eliminar Columna", command=delete_column).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Renombrar Columna", command=rename_column).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Cambiar Tipo", command=change_type).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Cerrar", command=dialog.destroy).pack(side=tk.RIGHT, padx=2)
    
    def show_add_column_dialog(self, table_name: str, tree: ttk.Treeview):
        dialog = tk.Toplevel(self.window)
        dialog.title("Agregar Columna")
        dialog.geometry("400x300")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Nombre de la columna:").pack(pady=5)
        name_entry = ttk.Entry(frame, width=30)
        name_entry.pack(pady=5)
        
        ttk.Label(frame, text="Tipo de dato:").pack(pady=5)
        type_combo = ttk.Combobox(frame, values=config.DATA_TYPES, width=27)
        type_combo.set('VARCHAR')
        type_combo.pack(pady=5)
        
        ttk.Label(
            frame,
            text="Seleccione un tipo de dato para la nueva columna",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        def add():
            col_name = name_entry.get().strip()
            col_type = type_combo.get().strip()
            
            if not col_name:
                messagebox.showerror("Error", "Ingrese un nombre para la columna")
                return
            
            validation = self.controller.validate_column_name(col_name)
            if not validation.is_valid():
                messagebox.showerror("Error", "\n".join(validation.get_errors()))
                return
            
            if not col_type:
                messagebox.showerror("Error", "Seleccione un tipo de dato")
                return
            
            if self.controller.add_column(table_name, col_name, col_type):
                messagebox.showinfo("Exito", "Columna agregada correctamente")
                dialog.destroy()
                self.load_tables()
                self.show_edit_structure_dialog()
            else:
                messagebox.showerror("Error", "No se pudo agregar la columna")
        
        ttk.Button(button_frame, text="Agregar", command=add).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def show_rename_column_dialog(self, table_name: str, old_name: str):
        dialog = tk.Toplevel(self.window)
        dialog.title("Renombrar Columna")
        dialog.geometry("400x200")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"Nombre actual: {old_name}").pack(pady=5)
        ttk.Label(frame, text="Nuevo nombre:").pack(pady=5)
        name_entry = ttk.Entry(frame, width=30)
        name_entry.pack(pady=5)
        name_entry.focus()
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        def rename():
            new_name = name_entry.get().strip()
            if not new_name:
                messagebox.showerror("Error", "Ingrese un nuevo nombre")
                return
            
            validation = self.controller.validate_column_name(new_name)
            if not validation.is_valid():
                messagebox.showerror("Error", "\n".join(validation.get_errors()))
                return
            
            if self.controller.rename_column(table_name, old_name, new_name):
                messagebox.showinfo("Exito", "Columna renombrada correctamente")
                dialog.destroy()
                self.load_tables()
                self.show_edit_structure_dialog()
            else:
                messagebox.showerror("Error", "No se pudo renombrar la columna")
        
        ttk.Button(button_frame, text="Renombrar", command=rename).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def show_change_type_dialog(self, table_name: str, column_name: str):
        dialog = tk.Toplevel(self.window)
        dialog.title("Cambiar Tipo de Columna")
        dialog.geometry("400x250")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"Columna: {column_name}").pack(pady=5)
        ttk.Label(frame, text="Nuevo tipo de dato:").pack(pady=5)
        type_combo = ttk.Combobox(frame, values=config.DATA_TYPES, width=27)
        type_combo.pack(pady=5)
        
        ttk.Label(
            frame,
            text="Seleccione el nuevo tipo de dato",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        def change():
            new_type = type_combo.get().strip()
            if not new_type:
                messagebox.showerror("Error", "Seleccione un tipo de dato")
                return
            
            if self.controller.change_column_type(table_name, column_name, new_type):
                messagebox.showinfo("Exito", "Tipo cambiado correctamente")
                dialog.destroy()
                self.load_tables()
                self.show_edit_structure_dialog()
            else:
                messagebox.showerror("Error", "No se pudo cambiar el tipo")
        
        ttk.Button(button_frame, text="Cambiar", command=change).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def show_add_record_dialog(self):
        if not self.current_table:
            return
        
        schema = self.controller.get_table_schema(self.current_table)
        
        dialog = tk.Toplevel(self.window)
        dialog.title(f"Agregar Registro - {self.current_table}")
        dialog.geometry("500x400")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        entries = {}
        
        for col in schema:
            if col['name'] == 'id':
                continue
            
            row_frame = ttk.Frame(scrollable_frame)
            row_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(row_frame, text=f"{col['name']} ({col['type']}):", width=20).pack(side=tk.LEFT)
            
            if col['type'].upper() in ['BOOLEAN']:
                var = tk.StringVar(value="False")
                entry = ttk.Combobox(row_frame, textvariable=var, values=['True', 'False'], width=20)
            else:
                entry = ttk.Entry(row_frame, width=30)
            
            entry.pack(side=tk.LEFT, padx=5)
            entries[col['name']] = entry
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def add_record():
            data = {}
            for col_name, entry in entries.items():
                value = entry.get().strip()
                if value:
                    data[col_name] = value
            
            if not data:
                messagebox.showerror("Error", "Ingrese al menos un campo")
                return
            
            if self.controller.insert_record(self.current_table, data):
                messagebox.showinfo("Exito", "Registro agregado correctamente")
                dialog.destroy()
                self.load_tables()
            else:
                messagebox.showerror("Error", "No se pudo agregar el registro")
        
        ttk.Button(button_frame, text="Agregar", command=add_record).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def show_edit_record_dialog(self, table_name: str, tree: ttk.Treeview):
        selection = tree.selection()
        if not selection:
            return
        
        values = tree.item(selection[0])['values']
        if not values:
            return
        
        record_id = values[0]
        
        schema = self.controller.get_table_schema(table_name)
        
        dialog = tk.Toplevel(self.window)
        dialog.title(f"Editar Registro - {table_name}")
        dialog.geometry("500x400")
        dialog.transient(self.window)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        entries = {}
        
        for i, col in enumerate(schema):
            if col['name'] == 'id':
                continue
            
            row_frame = ttk.Frame(scrollable_frame)
            row_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(row_frame, text=f"{col['name']} ({col['type']}):", width=20).pack(side=tk.LEFT)
            
            current_value = values[i] if i < len(values) else ''
            
            if col['type'].upper() in ['BOOLEAN']:
                var = tk.StringVar(value=str(current_value))
                entry = ttk.Combobox(row_frame, textvariable=var, values=['True', 'False'], width=20)
            else:
                entry = ttk.Entry(row_frame, width=30)
                entry.insert(0, str(current_value) if current_value else '')
            
            entry.pack(side=tk.LEFT, padx=5)
            entries[col['name']] = entry
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def update_record():
            data = {}
            for col_name, entry in entries.items():
                value = entry.get().strip()
                if value:
                    data[col_name] = value
            
            if not data:
                messagebox.showerror("Error", "Ingrese al menos un campo")
                return
            
            if self.controller.update_record(table_name, record_id, data):
                messagebox.showinfo("Exito", "Registro actualizado correctamente")
                dialog.destroy()
                self.load_tables()
            else:
                messagebox.showerror("Error", "No se pudo actualizar el registro")
        
        ttk.Button(button_frame, text="Actualizar", command=update_record).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def delete_selected_record(self, table_name: str, tree: ttk.Treeview):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un registro para eliminar")
            return
        
        values = tree.item(selection[0])['values']
        if not values:
            return
        
        record_id = values[0]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar el registro con ID {record_id}?"):
            if self.controller.delete_record(table_name, record_id):
                messagebox.showinfo("Exito", "Registro eliminado correctamente")
                self.load_tables()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el registro")
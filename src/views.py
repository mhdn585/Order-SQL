import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Any
from controllers import AppController
import config
from utils import ThemeManager

class MainWindow:
    def __init__(self, root: tk.Tk, controller: AppController):
        self.root = root
        self.controller = controller
        self.current_table = None
        self.setup_ui()
        self.show_start_frame()
        ThemeManager.configure_ttk_styles()
        ThemeManager.apply_theme_to_widget(self.root)

    def setup_ui(self):
        self.root.title("Sistema de Gestion de Bases de Datos")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)

        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self.status_frame = ttk.Frame(self.root)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=5, padx=10)

        self.status_label = ttk.Label(
            self.status_frame,
            text="Estado: Conectando a PostgreSQL..."
        )
        self.status_label.pack(side=tk.LEFT)

        self.theme_btn = ttk.Button(
            self.status_frame,
            text="Modo Oscuro",
            command=self.toggle_theme,
            width=15
        )
        self.theme_btn.pack(side=tk.RIGHT, padx=5)

        self.content_frame = ttk.Frame(self.main_container)
        self.content_frame.pack(fill=tk.BOTH, expand=True)

    def toggle_theme(self):
        theme = ThemeManager.toggle_theme()
        ThemeManager.configure_ttk_styles()
        ThemeManager.apply_theme_to_all_windows(self.root)
        if theme == "dark":
            self.theme_btn.config(text="Modo Claro")
        else:
            self.theme_btn.config(text="Modo Oscuro")

    def update_status(self):
        if self.controller.is_connected():
            db_name = self.controller.get_current_database()
            if db_name:
                self.status_label.config(text=f"Estado: Conectado a la base de datos '{db_name}'")
            else:
                self.status_label.config(text="Estado: Conectado a PostgreSQL")
        else:
            self.status_label.config(text="Estado: Desconectado")

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_start_frame(self):
        self.clear_content()
        self.update_status()

        frame = ttk.Frame(self.content_frame, padding="40")
        frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            frame,
            text="Sistema de Gestion de Bases de Datos",
            font=('Arial', 18, 'bold')
        )
        title_label.pack(pady=20)

        subtitle_label = ttk.Label(
            frame,
            text="Administracion de bases de datos PostgreSQL",
            font=('Arial', 12)
        )
        subtitle_label.pack(pady=10)

        description_label = ttk.Label(
            frame,
            text="Este sistema le permite crear y administrar bases de datos PostgreSQL",
            font=('Arial', 10),
            foreground='gray'
        )
        description_label.pack(pady=5)

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=40)

        ttk.Button(
            button_frame,
            text="Crear Base de Datos",
            command=self.show_create_database_dialog,
            width=30,
            padding=10
        ).pack(pady=8)

        ttk.Button(
            button_frame,
            text="Abrir Base de Datos Existente",
            command=self.show_open_database_dialog,
            width=30,
            padding=10
        ).pack(pady=8)

    def show_management_frame(self):
        self.clear_content()
        self.update_status()

        self.management_frame = ttk.Frame(self.content_frame)
        self.management_frame.pack(fill=tk.BOTH, expand=True)

        header_frame = ttk.Frame(self.management_frame)
        header_frame.pack(fill=tk.X, pady=5, padx=10)

        db_name = self.controller.get_current_database() or "Sin base de datos"
        ttk.Label(
            header_frame,
            text=f"Gestion de Tablas - Base de Datos: {db_name}",
            font=('Arial', 12, 'bold')
        ).pack(side=tk.LEFT)

        btn_frame = ttk.Frame(header_frame)
        btn_frame.pack(side=tk.RIGHT)

        ttk.Button(
            btn_frame,
            text="Crear Tabla",
            command=self.show_create_table_dialog
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            btn_frame,
            text="Actualizar",
            command=self.load_tables
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            btn_frame,
            text="Volver al Inicio",
            command=self.show_start_frame
        ).pack(side=tk.LEFT, padx=2)

        paned = ttk.PanedWindow(self.management_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, pady=5, padx=10)

        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)

        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=3)

        ttk.Label(left_frame, text="Tablas disponibles:", font=('Arial', 10, 'bold')).pack(pady=5, anchor=tk.W)

        table_frame = ttk.Frame(left_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        colors = ThemeManager.get_colors()
        self.table_listbox = tk.Listbox(
            table_frame,
            yscrollcommand=scrollbar.set,
            height=20,
            font=('Arial', 10),
            bg=colors["listbox_bg"],
            fg=colors["listbox_fg"],
            selectbackground=colors["selectbg"],
            selectforeground=colors["selectfg"]
        )
        self.table_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.table_listbox.yview)

        self.table_listbox.bind('<<ListboxSelect>>', self.on_table_select)

        table_btn_frame = ttk.Frame(left_frame)
        table_btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(
            table_btn_frame,
            text="Eliminar Tabla",
            command=self.delete_table
        ).pack(side=tk.LEFT, padx=2)

        self.right_frame = right_frame
        self.show_table_info("Seleccione una tabla para ver su contenido")
        self.load_tables()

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

    def load_tables(self):
        if not hasattr(self, 'table_listbox'):
            return
        self.table_listbox.delete(0, tk.END)
        tables = self.controller.get_tables()
        for table in tables:
            self.table_listbox.insert(tk.END, table)
        if tables:
            self.table_listbox.selection_set(0)
            self.on_table_select(None)
        else:
            self.show_table_info("No hay tablas disponibles. Cree una nueva tabla.")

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

            columns = ['id'] + [col['name'] for col in schema if col['name'] != 'id']

            tree_frame = ttk.Frame(self.right_frame)
            tree_frame.pack(fill=tk.BOTH, expand=True, pady=5)

            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100, anchor=tk.W, minwidth=80)

            scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)

            records = self.controller.get_records(table_name)
            for record in records:
                values = [record.get(col, '') for col in columns]
                tree.insert('', tk.END, values=values)

            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            tree.bind('<Double-Button-1>', lambda e: self.show_edit_record_dialog(table_name, tree))

            action_frame = ttk.Frame(self.right_frame)
            action_frame.pack(fill=tk.X, pady=5)

            ttk.Button(
                action_frame,
                text="Eliminar Registro Seleccionado",
                command=lambda: self.delete_selected_record(table_name, tree)
            ).pack(side=tk.LEFT, padx=2)

            ttk.Button(
                action_frame,
                text="Actualizar Datos",
                command=lambda: self.load_tables()
            ).pack(side=tk.LEFT, padx=2)

    def show_create_database_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Crear Base de Datos")
        dialog.geometry("450x220")
        dialog.minsize(400, 200)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="30")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Nombre de la base de datos:", font=('Arial', 10)).pack(pady=5, anchor=tk.W)
        db_name_entry = ttk.Entry(frame, width=35, font=('Arial', 10))
        db_name_entry.pack(pady=5, fill=tk.X)
        db_name_entry.focus()

        ttk.Label(
            frame,
            text="Solo letras, numeros y guion bajo",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5, anchor=tk.W)

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=15)

        def create_db():
            db_name = db_name_entry.get().strip()
            if not db_name:
                messagebox.showerror("Error", "Ingrese un nombre para la base de datos")
                return
            if self.controller.create_database(db_name):
                messagebox.showinfo("Exito", f"Base de datos '{db_name}' creada correctamente")
                dialog.destroy()
                self.update_status()
                self.show_management_frame()
            else:
                messagebox.showerror("Error", "No se pudo crear la base de datos")

        ttk.Button(button_frame, text="Crear", command=create_db, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def show_open_database_dialog(self):
        databases = self.controller.get_database_list()
        if not databases:
            messagebox.showinfo("Info", "No hay bases de datos disponibles")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Abrir Base de Datos")
        dialog.geometry("450x300")
        dialog.minsize(400, 250)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Seleccione una base de datos:", font=('Arial', 10)).pack(pady=5, anchor=tk.W)

        listbox_frame = ttk.Frame(frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        colors = ThemeManager.get_colors()
        listbox = tk.Listbox(
            listbox_frame,
            yscrollcommand=scrollbar.set,
            height=8,
            font=('Arial', 10),
            bg=colors["listbox_bg"],
            fg=colors["listbox_fg"],
            selectbackground=colors["selectbg"],
            selectforeground=colors["selectfg"]
        )
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        for db in databases:
            listbox.insert(tk.END, db)

        if databases:
            listbox.selection_set(0)

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=15)

        def open_db():
            selection = listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Seleccione una base de datos")
                return
            db_name = listbox.get(selection[0])
            if self.controller.switch_database(db_name):
                dialog.destroy()
                self.update_status()
                self.show_management_frame()
            else:
                messagebox.showerror("Error", "No se pudo abrir la base de datos")

        ttk.Button(button_frame, text="Abrir", command=open_db, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def show_create_table_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Crear Tabla")
        dialog.geometry("500x450")
        dialog.minsize(450, 400)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="25")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Crear Nueva Tabla", font=('Arial', 14, 'bold')).pack(pady=10)

        ttk.Label(frame, text="Nombre de la tabla:", font=('Arial', 10)).pack(pady=5, anchor=tk.W)
        name_entry = ttk.Entry(frame, width=35, font=('Arial', 10))
        name_entry.pack(pady=5, fill=tk.X)
        name_entry.focus()

        ttk.Label(
            frame,
            text="La tabla se creara con las columnas: id (SERIAL), nombre (VARCHAR), descripcion (TEXT)",
            font=('Arial', 9),
            foreground='gray',
            wraplength=450
        ).pack(pady=10, anchor=tk.W)

        ttk.Label(
            frame,
            text="Puede modificar la estructura posteriormente",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5, anchor=tk.W)

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)

        def create_table():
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
                dialog.destroy()
                self.load_tables()
            else:
                messagebox.showerror("Error", f"No se pudo crear la tabla '{table_name}'")

        ttk.Button(button_frame, text="Crear", command=create_table, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def delete_table(self):
        if not hasattr(self, 'table_listbox'):
            return
        selection = self.table_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una tabla para eliminar")
            return

        table_name = self.table_listbox.get(selection[0])
        if not messagebox.askyesno("Confirmar", f"Eliminar la tabla '{table_name}'?"):
            return

        if self.controller.delete_table(table_name):
            messagebox.showinfo("Exito", f"Tabla '{table_name}' eliminada")
            self.load_tables()
        else:
            messagebox.showerror("Error", f"No se pudo eliminar la tabla '{table_name}'")

    def show_edit_structure_dialog(self):
        if not self.current_table:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title(f"Editar Estructura - {self.current_table}")
        dialog.geometry("750x550")
        dialog.minsize(600, 450)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text=f"Estructura de la tabla: {self.current_table}",
            font=('Arial', 12, 'bold')
        ).pack(pady=5, anchor=tk.W)

        schema = self.controller.get_table_schema(self.current_table)

        columns_frame = ttk.Frame(frame)
        columns_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        tree = ttk.Treeview(
            columns_frame,
            columns=('Nombre', 'Tipo', 'Nulable', 'Default'),
            show='headings',
            height=12
        )

        tree.heading('Nombre', text='Nombre')
        tree.heading('Tipo', text='Tipo')
        tree.heading('Nulable', text='Nulable')
        tree.heading('Default', text='Default')

        tree.column('Nombre', width=150)
        tree.column('Tipo', width=150)
        tree.column('Nulable', width=80)
        tree.column('Default', width=180)

        for col in schema:
            nullable = 'Si' if col['nullable'] else 'No'
            default = col['default'] or ''
            tree.insert('', tk.END, values=(col['name'], col['type'], nullable, default))

        scrollbar = ttk.Scrollbar(columns_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(
            button_frame,
            text="Agregar Columna",
            command=lambda: self.show_add_column_dialog(self.current_table, tree, dialog)
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            button_frame,
            text="Eliminar Columna",
            command=lambda: self.delete_column_dialog(self.current_table, tree, dialog)
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            button_frame,
            text="Renombrar Columna",
            command=lambda: self.show_rename_column_dialog(self.current_table, tree, dialog)
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            button_frame,
            text="Cambiar Tipo",
            command=lambda: self.show_change_type_dialog(self.current_table, tree, dialog)
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            button_frame,
            text="Cerrar",
            command=dialog.destroy
        ).pack(side=tk.RIGHT, padx=2)

    def show_add_column_dialog(self, table_name: str, tree: ttk.Treeview, parent_dialog: tk.Toplevel):
        dialog = tk.Toplevel(self.root)
        dialog.title("Agregar Columna")
        dialog.geometry("450x300")
        dialog.minsize(400, 250)
        dialog.transient(parent_dialog)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="25")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Agregar Nueva Columna", font=('Arial', 12, 'bold')).pack(pady=10)

        ttk.Label(frame, text="Nombre de la columna:", font=('Arial', 10)).pack(pady=5, anchor=tk.W)
        name_entry = ttk.Entry(frame, width=30, font=('Arial', 10))
        name_entry.pack(pady=5, fill=tk.X)
        name_entry.focus()

        ttk.Label(frame, text="Tipo de dato:", font=('Arial', 10)).pack(pady=5, anchor=tk.W)
        type_combo = ttk.Combobox(frame, values=config.DATA_TYPES, width=28, font=('Arial', 10))
        type_combo.set('VARCHAR')
        type_combo.pack(pady=5, fill=tk.X)

        ttk.Label(
            frame,
            text="Seleccione un tipo de dato para la nueva columna",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5, anchor=tk.W)

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=15)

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
                parent_dialog.destroy()
                self.load_tables()
                self.show_edit_structure_dialog()
            else:
                messagebox.showerror("Error", "No se pudo agregar la columna")

        ttk.Button(button_frame, text="Agregar", command=add, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def delete_column_dialog(self, table_name: str, tree: ttk.Treeview, parent_dialog: tk.Toplevel):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una columna")
            return

        values = tree.item(selection[0])['values']
        col_name = values[0]

        if col_name == 'id':
            messagebox.showwarning("Advertencia", "No se puede eliminar la columna 'id'")
            return

        if not messagebox.askyesno("Confirmar", f"Eliminar la columna '{col_name}'?"):
            return

        if self.controller.delete_column(table_name, col_name):
            messagebox.showinfo("Exito", "Columna eliminada correctamente")
            parent_dialog.destroy()
            self.load_tables()
            self.show_edit_structure_dialog()
        else:
            messagebox.showerror("Error", "No se pudo eliminar la columna")

    def show_rename_column_dialog(self, table_name: str, tree: ttk.Treeview, parent_dialog: tk.Toplevel):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una columna")
            return

        values = tree.item(selection[0])['values']
        old_name = values[0]

        if old_name == 'id':
            messagebox.showwarning("Advertencia", "No se puede renombrar la columna 'id'")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Renombrar Columna")
        dialog.geometry("450x200")
        dialog.minsize(400, 180)
        dialog.transient(parent_dialog)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="25")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text=f"Nombre actual: {old_name}", font=('Arial', 10)).pack(pady=5, anchor=tk.W)
        ttk.Label(frame, text="Nuevo nombre:", font=('Arial', 10)).pack(pady=5, anchor=tk.W)
        name_entry = ttk.Entry(frame, width=30, font=('Arial', 10))
        name_entry.pack(pady=5, fill=tk.X)
        name_entry.focus()

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=15)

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
                parent_dialog.destroy()
                self.load_tables()
                self.show_edit_structure_dialog()
            else:
                messagebox.showerror("Error", "No se pudo renombrar la columna")

        ttk.Button(button_frame, text="Renombrar", command=rename, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def show_change_type_dialog(self, table_name: str, tree: ttk.Treeview, parent_dialog: tk.Toplevel):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una columna")
            return

        values = tree.item(selection[0])['values']
        column_name = values[0]

        if column_name == 'id':
            messagebox.showwarning("Advertencia", "No se puede cambiar el tipo de 'id'")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Cambiar Tipo de Columna")
        dialog.geometry("450x250")
        dialog.minsize(400, 220)
        dialog.transient(parent_dialog)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="25")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text=f"Columna: {column_name}", font=('Arial', 10, 'bold')).pack(pady=5, anchor=tk.W)
        ttk.Label(frame, text="Nuevo tipo de dato:", font=('Arial', 10)).pack(pady=10, anchor=tk.W)
        type_combo = ttk.Combobox(frame, values=config.DATA_TYPES, width=28, font=('Arial', 10))
        type_combo.pack(pady=5, fill=tk.X)
        type_combo.focus()

        ttk.Label(
            frame,
            text="Seleccione el nuevo tipo de dato",
            font=('Arial', 9),
            foreground='gray'
        ).pack(pady=5, anchor=tk.W)

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=15)

        def change():
            new_type = type_combo.get().strip()
            if not new_type:
                messagebox.showerror("Error", "Seleccione un tipo de dato")
                return

            if self.controller.change_column_type(table_name, column_name, new_type):
                messagebox.showinfo("Exito", "Tipo cambiado correctamente")
                dialog.destroy()
                parent_dialog.destroy()
                self.load_tables()
                self.show_edit_structure_dialog()
            else:
                messagebox.showerror("Error", "No se pudo cambiar el tipo")

        ttk.Button(button_frame, text="Cambiar", command=change, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def show_add_record_dialog(self):
        if not self.current_table:
            return

        schema = self.controller.get_table_schema(self.current_table)

        dialog = tk.Toplevel(self.root)
        dialog.title(f"Agregar Registro - {self.current_table}")
        dialog.geometry("550x450")
        dialog.minsize(500, 400)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text=f"Agregar Registro a {self.current_table}",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)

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

            label_text = f"{col['name']} ({col['type']}):"
            ttk.Label(row_frame, text=label_text, width=25, anchor=tk.W).pack(side=tk.LEFT, padx=5)

            if col['type'].upper() in ['BOOLEAN']:
                var = tk.StringVar(value="False")
                entry = ttk.Combobox(row_frame, textvariable=var, values=['True', 'False'], width=25)
            else:
                entry = ttk.Entry(row_frame, width=30)
                if col['type'].upper() in ['INTEGER', 'BIGINT', 'SMALLINT']:
                    entry.insert(0, "0")

            entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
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

        ttk.Button(button_frame, text="Agregar", command=add_record, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def show_edit_record_dialog(self, table_name: str, tree: ttk.Treeview):
        selection = tree.selection()
        if not selection:
            return

        values = tree.item(selection[0])['values']
        if not values:
            return

        record_id = values[0]
        schema = self.controller.get_table_schema(table_name)

        dialog = tk.Toplevel(self.root)
        dialog.title(f"Editar Registro - {table_name}")
        dialog.geometry("550x450")
        dialog.minsize(500, 400)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()
        ThemeManager.apply_theme_to_widget(dialog)

        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text=f"Editar Registro ID: {record_id}",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)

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

            label_text = f"{col['name']} ({col['type']}):"
            ttk.Label(row_frame, text=label_text, width=25, anchor=tk.W).pack(side=tk.LEFT, padx=5)

            current_value = values[i] if i < len(values) else ''

            if col['type'].upper() in ['BOOLEAN']:
                var = tk.StringVar(value=str(current_value))
                entry = ttk.Combobox(row_frame, textvariable=var, values=['True', 'False'], width=25)
            else:
                entry = ttk.Entry(row_frame, width=30)
                entry.insert(0, str(current_value) if current_value else '')

            entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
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

        ttk.Button(button_frame, text="Actualizar", command=update_record, padding=8).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy, padding=8).pack(side=tk.LEFT, padx=5)

    def delete_selected_record(self, table_name: str, tree: ttk.Treeview):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un registro para eliminar")
            return

        values = tree.item(selection[0])['values']
        if not values:
            return

        record_id = values[0]

        if messagebox.askyesno("Confirmar", f"Eliminar el registro con ID {record_id}?"):
            if self.controller.delete_record(table_name, record_id):
                messagebox.showinfo("Exito", "Registro eliminado correctamente")
                self.load_tables()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el registro")
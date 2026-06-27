import os
import sys

DB_HOST = "localhost"
DB_PORT = "5432"
DB_USER = "postgres"
DB_PASSWORD = "postgres"
DB_NAME = "postgres"

APP_NAME = "Sistema de Gestion de Bases de Datos"
APP_VERSION = "1.0.0"

MIN_TABLES = 1
MAX_TABLES = 10

DATA_TYPES = [
    "INTEGER",
    "BIGINT",
    "SMALLINT",
    "DECIMAL",
    "NUMERIC",
    "REAL",
    "DOUBLE PRECISION",
    "VARCHAR",
    "CHAR",
    "TEXT",
    "DATE",
    "TIME",
    "TIMESTAMP",
    "BOOLEAN",
    "UUID",
    "JSON",
    "JSONB"
]

DEFAULT_COLUMNS = [
    {"name": "id", "type": "SERIAL", "primary_key": True},
    {"name": "nombre", "type": "VARCHAR(100)"},
    {"name": "descripcion", "type": "TEXT"}
]

ERROR_MESSAGES = {
    "connection_failed": "Error de conexion a PostgreSQL",
    "db_create_failed": "Error al crear la base de datos",
    "table_create_failed": "Error al crear la tabla",
    "invalid_number": "Numero invalido",
    "empty_field": "Campo vacio",
    "duplicate_table": "Nombre de tabla duplicado",
    "invalid_data_type": "Tipo de dato invalido"
}

LIGHT_THEME = {
    "bg": "#f0f0f0",
    "fg": "#000000",
    "selectbg": "#0066cc",
    "selectfg": "#ffffff",
    "entry_bg": "#ffffff",
    "entry_fg": "#000000",
    "listbox_bg": "#ffffff",
    "listbox_fg": "#000000",
    "tree_bg": "#ffffff",
    "tree_fg": "#000000",
    "button_bg": "#e1e1e1",
    "button_fg": "#000000",
    "disabled_fg": "#a0a0a0",
    "frame_bg": "#f0f0f0",
    "label_fg": "#000000",
    "tooltip_bg": "#ffffe0",
    "tooltip_fg": "#000000"
}

DARK_THEME = {
    "bg": "#2b2b2b",
    "fg": "#d3d3d3",
    "selectbg": "#4a6a8a",
    "selectfg": "#ffffff",
    "entry_bg": "#3c3c3c",
    "entry_fg": "#d3d3d3",
    "listbox_bg": "#3c3c3c",
    "listbox_fg": "#d3d3d3",
    "tree_bg": "#3c3c3c",
    "tree_fg": "#d3d3d3",
    "button_bg": "#4a4a4a",
    "button_fg": "#d3d3d3",
    "disabled_fg": "#707070",
    "frame_bg": "#2b2b2b",
    "label_fg": "#d3d3d3",
    "tooltip_bg": "#3c3c3c",
    "tooltip_fg": "#d3d3d3"
}

CURRENT_THEME = "light"
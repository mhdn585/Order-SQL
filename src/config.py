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
import psycopg2
from psycopg2 import sql, extensions
from psycopg2.extras import RealDictCursor
import config
from typing import List, Dict, Any, Optional

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.current_db = None
        
    def connect(self, dbname: str = None) -> bool:
        try:
            if dbname:
                self.connection = psycopg2.connect(
                    host=config.DB_HOST,
                    port=config.DB_PORT,
                    user=config.DB_USER,
                    password=config.DB_PASSWORD,
                    dbname=dbname
                )
                self.current_db = dbname
            else:
                self.connection = psycopg2.connect(
                    host=config.DB_HOST,
                    port=config.DB_PORT,
                    user=config.DB_USER,
                    password=config.DB_PASSWORD,
                    dbname=config.DB_NAME
                )
            self.connection.autocommit = True
            self.cursor = self.connection.cursor()
            return True
        except Exception as e:
            print(f"Error de conexion: {e}")
            return False
    
    def disconnect(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        self.connection = None
        self.cursor = None
        
    def create_database(self, db_name: str) -> bool:
        try:
            if not self.connection:
                if not self.connect():
                    return False
            self.cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            if self.cursor.fetchone():
                return True
            self.cursor.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(db_name)
            ))
            return True
        except Exception as e:
            print(f"Error creando base de datos: {e}")
            return False
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        try:
            if not self.connection:
                return []
            self.cursor.execute(query, params or ())
            if query.strip().upper().startswith("SELECT"):
                return self.cursor.fetchall()
            return []
        except Exception as e:
            print(f"Error ejecutando query: {e}")
            return []
    
    def create_table(self, table_name: str, columns: List[Dict[str, Any]]) -> bool:
        try:
            if not self.connection:
                return False
            col_defs = []
            for col in columns:
                col_def = f"{col['name']} {col['type']}"
                if col.get('primary_key', False):
                    col_def += " PRIMARY KEY"
                if col.get('not_null', False):
                    col_def += " NOT NULL"
                if col.get('unique', False):
                    col_def += " UNIQUE"
                col_defs.append(col_def)
            query = sql.SQL("CREATE TABLE IF NOT EXISTS {} ({})").format(
                sql.Identifier(table_name),
                sql.SQL(", ").join(sql.SQL(cd) for cd in col_defs)
            )
            self.cursor.execute(query)
            return True
        except Exception as e:
            print(f"Error creando tabla: {e}")
            return False
    
    def drop_table(self, table_name: str) -> bool:
        try:
            if not self.connection:
                return False
            self.cursor.execute(sql.SQL("DROP TABLE IF EXISTS {} CASCADE").format(
                sql.Identifier(table_name)
            ))
            return True
        except Exception as e:
            print(f"Error eliminando tabla: {e}")
            return False
    
    def get_tables(self) -> List[str]:
        try:
            if not self.connection:
                return []
            self.cursor.execute("""
                SELECT tablename FROM pg_tables 
                WHERE schemaname = 'public'
                ORDER BY tablename
            """)
            return [row[0] for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error obteniendo tablas: {e}")
            return []
    
    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        try:
            if not self.connection:
                return []
            self.cursor.execute("""
                SELECT 
                    column_name,
                    data_type,
                    is_nullable,
                    column_default
                FROM information_schema.columns
                WHERE table_name = %s
                ORDER BY ordinal_position
            """, (table_name,))
            rows = self.cursor.fetchall()
            schema = []
            for row in rows:
                schema.append({
                    'name': row[0],
                    'type': row[1],
                    'nullable': row[2] == 'YES',
                    'default': row[3]
                })
            return schema
        except Exception as e:
            print(f"Error obteniendo schema: {e}")
            return []
    
    def insert_record(self, table_name: str, data: Dict[str, Any]) -> bool:
        try:
            if not self.connection:
                return False
            columns = list(data.keys())
            values = list(data.values())
            placeholders = sql.SQL(', ').join([sql.Placeholder() for _ in values])
            query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                sql.Identifier(table_name),
                sql.SQL(', ').join([sql.Identifier(col) for col in columns]),
                placeholders
            )
            self.cursor.execute(query, values)
            return True
        except Exception as e:
            print(f"Error insertando registro: {e}")
            return False
    
    def update_record(self, table_name: str, record_id: Any, data: Dict[str, Any]) -> bool:
        try:
            if not self.connection:
                return False
            set_clause = sql.SQL(', ').join([
                sql.SQL("{} = {}").format(sql.Identifier(col), sql.Placeholder())
                for col in data.keys()
            ])
            query = sql.SQL("UPDATE {} SET {} WHERE id = {}").format(
                sql.Identifier(table_name),
                set_clause,
                sql.Placeholder()
            )
            values = list(data.values()) + [record_id]
            self.cursor.execute(query, values)
            return True
        except Exception as e:
            print(f"Error actualizando registro: {e}")
            return False
    
    def delete_record(self, table_name: str, record_id: Any) -> bool:
        try:
            if not self.connection:
                return False
            query = sql.SQL("DELETE FROM {} WHERE id = {}").format(
                sql.Identifier(table_name),
                sql.Placeholder()
            )
            self.cursor.execute(query, (record_id,))
            return True
        except Exception as e:
            print(f"Error eliminando registro: {e}")
            return False
    
    def get_records(self, table_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            if not self.connection:
                return []
            self.cursor.execute(
                f"SELECT * FROM {table_name} LIMIT {limit}"
            )
            columns = [desc[0] for desc in self.cursor.description]
            records = []
            for row in self.cursor.fetchall():
                records.append(dict(zip(columns, row)))
            return records
        except Exception as e:
            print(f"Error obteniendo registros: {e}")
            return []
    
    def add_column(self, table_name: str, column_name: str, column_type: str) -> bool:
        try:
            if not self.connection:
                return False
            query = sql.SQL("ALTER TABLE {} ADD COLUMN {} {}").format(
                sql.Identifier(table_name),
                sql.Identifier(column_name),
                sql.SQL(column_type)
            )
            self.cursor.execute(query)
            return True
        except Exception as e:
            print(f"Error agregando columna: {e}")
            return False
    
    def drop_column(self, table_name: str, column_name: str) -> bool:
        try:
            if not self.connection:
                return False
            query = sql.SQL("ALTER TABLE {} DROP COLUMN {} CASCADE").format(
                sql.Identifier(table_name),
                sql.Identifier(column_name)
            )
            self.cursor.execute(query)
            return True
        except Exception as e:
            print(f"Error eliminando columna: {e}")
            return False
    
    def rename_column(self, table_name: str, old_name: str, new_name: str) -> bool:
        try:
            if not self.connection:
                return False
            query = sql.SQL("ALTER TABLE {} RENAME COLUMN {} TO {}").format(
                sql.Identifier(table_name),
                sql.Identifier(old_name),
                sql.Identifier(new_name)
            )
            self.cursor.execute(query)
            return True
        except Exception as e:
            print(f"Error renombrando columna: {e}")
            return False
    
    def change_column_type(self, table_name: str, column_name: str, new_type: str) -> bool:
        try:
            if not self.connection:
                return False
            query = sql.SQL("ALTER TABLE {} ALTER COLUMN {} TYPE {} USING {}::{}").format(
                sql.Identifier(table_name),
                sql.Identifier(column_name),
                sql.SQL(new_type),
                sql.Identifier(column_name),
                sql.SQL(new_type)
            )
            self.cursor.execute(query)
            return True
        except Exception as e:
            print(f"Error cambiando tipo de columna: {e}")
            return False
    
    def table_exists(self, table_name: str) -> bool:
        try:
            if not self.connection:
                return False
            self.cursor.execute("""
                SELECT 1 FROM information_schema.tables 
                WHERE table_name = %s
            """, (table_name,))
            return bool(self.cursor.fetchone())
        except Exception as e:
            print(f"Error verificando tabla: {e}")
            return False
    
    def get_database_list(self) -> List[str]:
        try:
            if not self.connection:
                return []
            self.cursor.execute("""
                SELECT datname FROM pg_database 
                WHERE datistemplate = false
                ORDER BY datname
            """)
            return [row[0] for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error obteniendo lista de bases de datos: {e}")
            return []
    
    def switch_database(self, db_name: str) -> bool:
        try:
            self.disconnect()
            return self.connect(db_name)
        except Exception as e:
            print(f"Error cambiando de base de datos: {e}")
            return False
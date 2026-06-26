from typing import List, Dict, Any, Optional
from database import DatabaseManager
from models import Table, Column, Record, TableValidator, ValidationResult
import config
import re

class AppController:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.current_database = None
        self.current_table = None
        
    def create_database(self, db_name: str) -> bool:
        try:
            if not db_name or not db_name.strip():
                return False
            db_name = db_name.strip().lower()
            db_name = re.sub(r'[^a-z0-9_]', '_', db_name)
            if not self.db_manager.connect():
                return False
            result = self.db_manager.create_database(db_name)
            if result:
                self.current_database = db_name
                self.db_manager.switch_database(db_name)
            return result
        except Exception as e:
            print(f"Error en create_database: {e}")
            return False
    
    def get_database_list(self) -> List[str]:
        try:
            if not self.db_manager.connect():
                return []
            return self.db_manager.get_database_list()
        except Exception as e:
            print(f"Error en get_database_list: {e}")
            return []
    
    def switch_database(self, db_name: str) -> bool:
        try:
            if self.db_manager.switch_database(db_name):
                self.current_database = db_name
                return True
            return False
        except Exception as e:
            print(f"Error en switch_database: {e}")
            return False
    
    def create_table(self, table_name: str, columns: List[Dict[str, Any]]) -> bool:
        try:
            if not self.current_database:
                return False
            if not table_name or not table_name.strip():
                return False
            table_name = table_name.strip().lower()
            table_name = re.sub(r'[^a-z0-9_]', '_', table_name)
            if self.db_manager.table_exists(table_name):
                return False
            if len(columns) == 0:
                return False
            return self.db_manager.create_table(table_name, columns)
        except Exception as e:
            print(f"Error en create_table: {e}")
            return False
    
    def get_tables(self) -> List[str]:
        try:
            if not self.current_database:
                return []
            return self.db_manager.get_tables()
        except Exception as e:
            print(f"Error en get_tables: {e}")
            return []
    
    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        try:
            if not self.current_database:
                return []
            return self.db_manager.get_table_schema(table_name)
        except Exception as e:
            print(f"Error en get_table_schema: {e}")
            return []
    
    def delete_table(self, table_name: str) -> bool:
        try:
            if not self.current_database:
                return False
            return self.db_manager.drop_table(table_name)
        except Exception as e:
            print(f"Error en delete_table: {e}")
            return False
    
    def get_records(self, table_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            if not self.current_database:
                return []
            return self.db_manager.get_records(table_name, limit)
        except Exception as e:
            print(f"Error en get_records: {e}")
            return []
    
    def insert_record(self, table_name: str, data: Dict[str, Any]) -> bool:
        try:
            if not self.current_database:
                return False
            schema = self.get_table_schema(table_name)
            if not schema:
                return False
            filtered_data = {}
            for col in schema:
                if col['name'] in data:
                    value = data[col['name']]
                    if value == '':
                        value = None
                    if value is not None:
                        filtered_data[col['name']] = value
            if not filtered_data:
                return False
            return self.db_manager.insert_record(table_name, filtered_data)
        except Exception as e:
            print(f"Error en insert_record: {e}")
            return False
    
    def update_record(self, table_name: str, record_id: Any, data: Dict[str, Any]) -> bool:
        try:
            if not self.current_database:
                return False
            schema = self.get_table_schema(table_name)
            if not schema:
                return False
            filtered_data = {}
            for col in schema:
                if col['name'] in data and col['name'] != 'id':
                    value = data[col['name']]
                    if value == '':
                        value = None
                    if value is not None:
                        filtered_data[col['name']] = value
            if not filtered_data:
                return False
            return self.db_manager.update_record(table_name, record_id, filtered_data)
        except Exception as e:
            print(f"Error en update_record: {e}")
            return False
    
    def delete_record(self, table_name: str, record_id: Any) -> bool:
        try:
            if not self.current_database:
                return False
            return self.db_manager.delete_record(table_name, record_id)
        except Exception as e:
            print(f"Error en delete_record: {e}")
            return False
    
    def add_column(self, table_name: str, column_name: str, column_type: str) -> bool:
        try:
            if not self.current_database:
                return False
            if not column_name or not column_name.strip():
                return False
            column_name = column_name.strip().lower()
            column_name = re.sub(r'[^a-z0-9_]', '_', column_name)
            if not column_type or not column_type.strip():
                return False
            schema = self.get_table_schema(table_name)
            for col in schema:
                if col['name'] == column_name:
                    return False
            return self.db_manager.add_column(table_name, column_name, column_type)
        except Exception as e:
            print(f"Error en add_column: {e}")
            return False
    
    def delete_column(self, table_name: str, column_name: str) -> bool:
        try:
            if not self.current_database:
                return False
            if column_name == 'id':
                return False
            return self.db_manager.drop_column(table_name, column_name)
        except Exception as e:
            print(f"Error en delete_column: {e}")
            return False
    
    def rename_column(self, table_name: str, old_name: str, new_name: str) -> bool:
        try:
            if not self.current_database:
                return False
            if old_name == 'id' or new_name == 'id':
                return False
            if not new_name or not new_name.strip():
                return False
            new_name = new_name.strip().lower()
            new_name = re.sub(r'[^a-z0-9_]', '_', new_name)
            schema = self.get_table_schema(table_name)
            for col in schema:
                if col['name'] == new_name:
                    return False
            return self.db_manager.rename_column(table_name, old_name, new_name)
        except Exception as e:
            print(f"Error en rename_column: {e}")
            return False
    
    def change_column_type(self, table_name: str, column_name: str, new_type: str) -> bool:
        try:
            if not self.current_database:
                return False
            if column_name == 'id':
                return False
            if not new_type or not new_type.strip():
                return False
            return self.db_manager.change_column_type(table_name, column_name, new_type)
        except Exception as e:
            print(f"Error en change_column_type: {e}")
            return False
    
    def validate_table_name(self, name: str) -> ValidationResult:
        return TableValidator.validate_table_name(name)
    
    def validate_column_name(self, name: str) -> ValidationResult:
        return TableValidator.validate_column_name(name)
    
    def validate_data_type(self, data_type: str) -> ValidationResult:
        return TableValidator.validate_data_type(data_type)
    
    def get_available_data_types(self) -> List[str]:
        return config.DATA_TYPES
    
    def is_connected(self) -> bool:
        return self.db_manager.connection is not None
    
    def get_current_database(self) -> Optional[str]:
        return self.current_database
import re
import hashlib
from datetime import datetime
from typing import Any, Dict, List, Optional
import config

class StringUtils:
    @staticmethod
    def sanitize_name(name: str) -> str:
        if not name:
            return ""
        name = name.strip().lower()
        name = re.sub(r'[^a-z0-9_]', '_', name)
        name = re.sub(r'_+', '_', name)
        name = name.strip('_')
        if not name:
            return "table"
        if name[0].isdigit():
            name = "_" + name
        return name
    
    @staticmethod
    def truncate_string(value: str, max_length: int = 100) -> str:
        if not value:
            return ""
        if len(value) <= max_length:
            return value
        return value[:max_length - 3] + "..."
    
    @staticmethod
    def is_valid_identifier(name: str) -> bool:
        if not name or not name.strip():
            return False
        pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*$'
        return bool(re.match(pattern, name))

class ValidationUtils:
    @staticmethod
    def validate_number(value: Any, min_val: int = None, max_val: int = None) -> bool:
        try:
            num = int(value)
            if min_val is not None and num < min_val:
                return False
            if max_val is not None and num > max_val:
                return False
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_required(value: Any) -> bool:
        if value is None:
            return False
        if isinstance(value, str) and not value.strip():
            return False
        return True
    
    @staticmethod
    def validate_data_type_value(value: Any, data_type: str) -> bool:
        data_type = data_type.upper()
        
        if value is None or value == '':
            return True
        
        try:
            if data_type in ['INTEGER', 'SMALLINT', 'BIGINT']:
                int(value)
                return True
            elif data_type in ['DECIMAL', 'NUMERIC', 'REAL', 'DOUBLE PRECISION']:
                float(value)
                return True
            elif data_type in ['BOOLEAN']:
                return str(value).upper() in ['TRUE', 'FALSE', 'T', 'F', '1', '0']
            elif data_type in ['DATE']:
                datetime.strptime(str(value), '%Y-%m-%d')
                return True
            elif data_type in ['TIME']:
                datetime.strptime(str(value), '%H:%M:%S')
                return True
            elif data_type in ['TIMESTAMP']:
                datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S')
                return True
            elif data_type in ['VARCHAR', 'CHAR', 'TEXT', 'UUID']:
                return True
            elif data_type in ['JSON', 'JSONB']:
                return True
            else:
                return True
        except (ValueError, TypeError):
            return False

class HashUtils:
    @staticmethod
    def generate_hash(data: str) -> str:
        return hashlib.sha256(data.encode('utf-8')).hexdigest()
    
    @staticmethod
    def generate_short_hash(data: str) -> str:
        return hashlib.md5(data.encode('utf-8')).hexdigest()[:8]

class FormatUtils:
    @staticmethod
    def format_datetime(dt: datetime) -> str:
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    
    @staticmethod
    def format_date(dt: datetime) -> str:
        return dt.strftime('%Y-%m-%d')
    
    @staticmethod
    def format_time(dt: datetime) -> str:
        return dt.strftime('%H:%M:%S')
    
    @staticmethod
    def format_size(size: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

class TypeUtils:
    @staticmethod
    def convert_value(value: Any, target_type: str) -> Any:
        if value is None or value == '':
            return None
        
        target_type = target_type.upper()
        
        try:
            if target_type in ['INTEGER', 'SMALLINT', 'BIGINT']:
                return int(value)
            elif target_type in ['DECIMAL', 'NUMERIC', 'REAL', 'DOUBLE PRECISION']:
                return float(value)
            elif target_type in ['BOOLEAN']:
                if isinstance(value, bool):
                    return value
                if isinstance(value, str):
                    return value.upper() in ['TRUE', 'T', '1']
                return bool(value)
            elif target_type in ['DATE']:
                if isinstance(value, datetime):
                    return value.date()
                return datetime.strptime(str(value), '%Y-%m-%d').date()
            elif target_type in ['TIME']:
                if isinstance(value, datetime):
                    return value.time()
                return datetime.strptime(str(value), '%H:%M:%S').time()
            elif target_type in ['TIMESTAMP']:
                if isinstance(value, datetime):
                    return value
                return datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S')
            else:
                return str(value)
        except (ValueError, TypeError):
            return str(value)

class TableUtils:
    @staticmethod
    def generate_default_columns() -> List[Dict[str, Any]]:
        return [
            {'name': 'id', 'type': 'SERIAL', 'primary_key': True},
            {'name': 'nombre', 'type': 'VARCHAR(100)'},
            {'name': 'descripcion', 'type': 'TEXT'}
        ]
    
    @staticmethod
    def get_column_names(schema: List[Dict[str, Any]]) -> List[str]:
        return [col['name'] for col in schema]
    
    @staticmethod
    def get_column_types(schema: List[Dict[str, Any]]) -> Dict[str, str]:
        return {col['name']: col['type'] for col in schema}

class ConnectionUtils:
    @staticmethod
    def build_connection_string(host: str, port: str, user: str, password: str, dbname: str) -> str:
        return f"host={host} port={port} user={user} password={password} dbname={dbname}"
    
    @staticmethod
    def validate_connection_params(host: str, port: str, user: str, password: str) -> bool:
        if not host or not host.strip():
            return False
        if not port or not port.strip():
            return False
        try:
            int(port)
        except ValueError:
            return False
        if not user or not user.strip():
            return False
        return True

class ErrorUtils:
    @staticmethod
    def get_error_message(error_code: str) -> str:
        return config.ERROR_MESSAGES.get(error_code, "Error desconocido")
    
    @staticmethod
    def format_error(error: Exception) -> str:
        return f"{type(error).__name__}: {str(error)}"
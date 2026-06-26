from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime

@dataclass
class Column:
    name: str
    data_type: str
    primary_key: bool = False
    not_null: bool = False
    unique: bool = False
    default: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'type': self.data_type,
            'primary_key': self.primary_key,
            'not_null': self.not_null,
            'unique': self.unique,
            'default': self.default
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Column':
        return cls(
            name=data.get('name', ''),
            data_type=data.get('type', 'VARCHAR'),
            primary_key=data.get('primary_key', False),
            not_null=data.get('not_null', False),
            unique=data.get('unique', False),
            default=data.get('default')
        )

@dataclass
class Table:
    name: str
    columns: List[Column]
    created_at: datetime = None
    updated_at: datetime = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'columns': [col.to_dict() for col in self.columns],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Table':
        columns = [Column.from_dict(col) for col in data.get('columns', [])]
        return cls(
            name=data.get('name', ''),
            columns=columns,
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else None
        )

@dataclass
class Record:
    table_name: str
    data: Dict[str, Any]
    id: Optional[Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        result = {'table_name': self.table_name, 'data': self.data}
        if self.id is not None:
            result['id'] = self.id
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Record':
        return cls(
            table_name=data.get('table_name', ''),
            data=data.get('data', {}),
            id=data.get('id')
        )

@dataclass
class DatabaseProject:
    name: str
    tables: List[Table]
    created_at: datetime = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'tables': [table.to_dict() for table in self.tables],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DatabaseProject':
        tables = [Table.from_dict(table) for table in data.get('tables', [])]
        return cls(
            name=data.get('name', ''),
            tables=tables,
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None
        )

class ValidationResult:
    def __init__(self, valid: bool = True, errors: List[str] = None):
        self.valid = valid
        self.errors = errors or []
    
    def add_error(self, error: str):
        self.errors.append(error)
        self.valid = False
    
    def is_valid(self) -> bool:
        return self.valid
    
    def get_errors(self) -> List[str]:
        return self.errors

class TableValidator:
    @staticmethod
    def validate_table_name(name: str) -> ValidationResult:
        result = ValidationResult()
        if not name or not name.strip():
            result.add_error("El nombre de la tabla no puede estar vacio")
        elif len(name.strip()) > 63:
            result.add_error("El nombre de la tabla no puede exceder 63 caracteres")
        elif not name[0].isalpha() and name[0] != '_':
            result.add_error("El nombre de la tabla debe comenzar con una letra o guion bajo")
        elif not all(c.isalnum() or c == '_' for c in name):
            result.add_error("El nombre de la tabla solo puede contener letras, numeros y guion bajo")
        return result
    
    @staticmethod
    def validate_column_name(name: str) -> ValidationResult:
        result = ValidationResult()
        if not name or not name.strip():
            result.add_error("El nombre de la columna no puede estar vacio")
        elif len(name.strip()) > 63:
            result.add_error("El nombre de la columna no puede exceder 63 caracteres")
        elif not name[0].isalpha() and name[0] != '_':
            result.add_error("El nombre de la columna debe comenzar con una letra o guion bajo")
        elif not all(c.isalnum() or c == '_' for c in name):
            result.add_error("El nombre de la columna solo puede contener letras, numeros y guion bajo")
        return result
    
    @staticmethod
    def validate_data_type(data_type: str) -> ValidationResult:
        result = ValidationResult()
        if not data_type or not data_type.strip():
            result.add_error("El tipo de dato no puede estar vacio")
        return result
    
    @staticmethod
    def validate_record_data(table: Table, data: Dict[str, Any]) -> ValidationResult:
        result = ValidationResult()
        for column in table.columns:
            if column.name not in data:
                if column.not_null and not column.default:
                    result.add_error(f"El campo {column.name} es requerido")
                continue
            value = data[column.name]
            if value is None and column.not_null:
                result.add_error(f"El campo {column.name} no puede ser nulo")
        return result
# 📊 Guía de Integración con Airtable - Tutorial Generalizado

Esta guía te permite conectar **cualquier aplicación Python** con **cualquier tabla de Airtable** usando la biblioteca `pyairtable`. Es un tutorial paso a paso que puedes seguir para cualquier proyecto.

## 🎯 Objetivo

Aprender a configurar y usar la API de Airtable para leer y escribir datos en cualquier base y tabla, de forma genérica y reutilizable.

---

## 📋 Prerrequisitos

### 1. Cuenta Airtable
- Cuenta activa en [Airtable.com](https://airtable.com)
- Base de datos existente o permisos para crear una nueva

### 2. Entorno Python
```bash
# Instalar biblioteca oficial de Airtable
pip install pyairtable

# Opcional: para manejo de configuración
pip install python-dotenv
```

---

## 🔧 Paso 1: Configuración inicial de Airtable

### 1.1 Crear/Acceder a una Base

1. Ve a [Airtable.com](https://airtable.com)
2. Accede a tu workspace
3. Crea una nueva base o selecciona una existente
4. Anota el nombre de la tabla que quieres usar

### 1.2 Identificar la estructura de la tabla

**Campos importantes a documentar:**
- **Nombres exactos** de los campos (case-sensitive)
- **Tipos de datos** (text, number, single select, multiple select, etc.)
- **Campos obligatorios** vs opcionales
- **Valores válidos** para campos de selección

**Ejemplo de documentación:**
```markdown
Tabla: "Empleados"
- Nombre: Single line text (obligatorio)
- Email: Email (obligatorio, único)
- Departamento: Single select (Marketing, IT, Ventas)
- Activo: Checkbox (por defecto: true)
- Fecha_Ingreso: Date
```

---

## 🔑 Paso 2: Obtener credenciales de Airtable

### 2.1 Generar Personal Access Token

1. Ve a [Airtable Developer Hub](https://airtable.com/developers/web/api/introduction)
2. Click en **"Create token"**
3. **Configurar el token:**

```
Name: [NOMBRE_PROYECTO] - [TU_NOMBRE] - [FECHA]
Ejemplo: CRM_Integration - Juan_Perez - Nov2025

Scopes (permisos):
✅ data.records:read    - Leer registros
✅ data.records:write   - Escribir/actualizar registros
✅ schema.bases:read    - Leer estructura de la base
❌ data.records:delete  - (solo si necesitas eliminar)
❌ schema.bases:write   - (solo si necesitas modificar estructura)

Access (bases):
✅ [Selecciona tu base específica]
❌ No selecciones "All current and future bases"
```

4. **¡CRÍTICO!** Copia el token inmediatamente
   - Formato: `patXXXXXXXXXXXXXX.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`
   - Solo se muestra una vez
   - Guárdalo en lugar seguro

### 2.2 Obtener Base ID

**Método 1 - Desde URL del navegador:**
```
URL: https://airtable.com/appABCDEF12345678/tblXYZ789/viwMNO456
Base ID: appABCDEF12345678 (parte después de airtable.com/)
```

**Método 2 - Desde API Documentation:**
1. Ve a [Airtable API Docs](https://airtable.com/api)
2. Selecciona tu base
3. El Base ID aparece en la documentación

### 2.3 Obtener Table ID/Name

**Opción A - Usar nombre de tabla (más simple):**
```python
table_name = "Empleados"  # Nombre visible en Airtable
```

**Opción B - Usar Table ID (más robusto):**
```
URL: https://airtable.com/appABCDEF12345678/tblXYZ123789/viwMNO456
Table ID: tblXYZ123789 (parte después de Base ID)
```

---

## ⚙️ Paso 3: Estructura de configuración

### 3.1 Archivo config.json

Crea un archivo de configuración estándar:

```json
{
  "airtable": {
    "token": "TU_TOKEN_AQUI",
    "base_id": "TU_BASE_ID_AQUI",
    "table_name": "TU_TABLA_AQUI"
  },
  "app_settings": {
    "batch_size": 100,
    "timeout": 30,
    "retry_count": 3,
    "delay_between_requests": 1
  },
  "field_mapping": {
    "id_field": "ID",
    "status_field": "Estado",
    "timestamp_field": "Ultima_Actualizacion"
  }
}
```

### 3.2 Variables de entorno (.env)

Para mayor seguridad, usa variables de entorno:

```bash
# .env
AIRTABLE_TOKEN=patXXXXXXXXXXXXXX.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
AIRTABLE_BASE_ID=appABCDEF12345678
AIRTABLE_TABLE_NAME=MiTabla
```

---

## 🐍 Paso 4: Código Python genérico

### 4.1 Clase base para Airtable

```python
import json
import os
from typing import List, Dict, Optional
from pyairtable import Api
from dotenv import load_dotenv

class AirtableConnector:
    """Conector genérico para cualquier tabla de Airtable"""
    
    def __init__(self, config_path: str = "config.json"):
        """Inicializar conector"""
        self.config = self.load_config(config_path)
        self.api = None
        self.table = None
        self.connect()
    
    def load_config(self, config_path: str) -> Dict:
        """Cargar configuración desde archivo o variables de entorno"""
        
        # Intentar cargar desde archivo
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
        else:
            config = {"airtable": {}, "app_settings": {}}
        
        # Cargar variables de entorno (tienen prioridad)
        load_dotenv()
        
        config["airtable"]["token"] = os.getenv("AIRTABLE_TOKEN", 
                                                config.get("airtable", {}).get("token"))
        config["airtable"]["base_id"] = os.getenv("AIRTABLE_BASE_ID", 
                                                  config.get("airtable", {}).get("base_id"))
        config["airtable"]["table_name"] = os.getenv("AIRTABLE_TABLE_NAME", 
                                                     config.get("airtable", {}).get("table_name"))
        
        # Validar configuración
        required_fields = ["token", "base_id", "table_name"]
        airtable_config = config.get("airtable", {})
        
        for field in required_fields:
            if not airtable_config.get(field) or airtable_config[field] == "TU_TOKEN_AQUI":
                raise ValueError(f"Configuración requerida: airtable.{field}")
        
        return config
    
    def connect(self):
        """Establecer conexión con Airtable"""
        try:
            token = self.config["airtable"]["token"]
            base_id = self.config["airtable"]["base_id"]
            table_name = self.config["airtable"]["table_name"]
            
            self.api = Api(token)
            self.table = self.api.table(base_id, table_name)
            
            # Verificar conexión
            self.table.first()
            print(f"✅ Conectado a Airtable: {table_name}")
            
        except Exception as e:
            print(f"❌ Error conectando a Airtable: {e}")
            raise
    
    def get_all_records(self, formula: str = None) -> List[Dict]:
        """Obtener todos los registros"""
        try:
            if formula:
                return self.table.all(formula=formula)
            else:
                return self.table.all()
        except Exception as e:
            print(f"❌ Error obteniendo registros: {e}")
            return []
    
    def create_record(self, fields: Dict) -> Dict:
        """Crear nuevo registro"""
        try:
            return self.table.create(fields)
        except Exception as e:
            print(f"❌ Error creando registro: {e}")
            return {}
    
    def update_record(self, record_id: str, fields: Dict) -> Dict:
        """Actualizar registro existente"""
        try:
            return self.table.update(record_id, fields)
        except Exception as e:
            print(f"❌ Error actualizando registro {record_id}: {e}")
            return {}
    
    def search_records(self, field_name: str, value: str) -> List[Dict]:
        """Buscar registros por campo específico"""
        formula = f"{{{field_name}}} = '{value}'"
        return self.get_all_records(formula)
    
    def get_field_structure(self) -> Dict:
        """Obtener estructura de campos de la tabla"""
        try:
            first_record = self.table.first()
            if first_record:
                fields = first_record.get('fields', {})
                structure = {}
                for field_name, value in fields.items():
                    structure[field_name] = {
                        'type': type(value).__name__,
                        'sample_value': str(value)[:50] + ('...' if len(str(value)) > 50 else '')
                    }
                return structure
            return {}
        except Exception as e:
            print(f"❌ Error obteniendo estructura: {e}")
            return {}
```

### 4.2 Script de ejemplo de uso

```python
# ejemplo_uso.py
from airtable_connector import AirtableConnector
from datetime import datetime

def main():
    # Conectar a Airtable
    connector = AirtableConnector("config.json")
    
    # 1. Mostrar estructura de campos
    print("\n📋 Estructura de la tabla:")
    structure = connector.get_field_structure()
    for field, info in structure.items():
        print(f"  - {field}: {info['type']} = {info['sample_value']}")
    
    # 2. Leer registros con filtro
    print("\n📖 Registros activos:")
    active_records = connector.get_all_records("AND({Activo} = TRUE())")
    for record in active_records[:5]:  # Mostrar solo 5
        fields = record.get('fields', {})
        print(f"  - ID: {record['id']} | Nombre: {fields.get('Nombre', 'N/A')}")
    
    # 3. Crear nuevo registro
    print("\n➕ Creando registro de prueba:")
    new_record_data = {
        "Nombre": "Usuario de Prueba",
        "Email": "prueba@ejemplo.com",
        "Activo": True,
        "Fecha_Ingreso": datetime.now().isoformat()[:10]
    }
    
    new_record = connector.create_record(new_record_data)
    if new_record:
        print(f"✅ Registro creado: {new_record['id']}")
    
    # 4. Actualizar registro
    if new_record:
        print(f"\n🔄 Actualizando registro {new_record['id']}:")
        updated_data = {"Nombre": "Usuario Actualizado"}
        updated_record = connector.update_record(new_record['id'], updated_data)
        if updated_record:
            print("✅ Registro actualizado")
    
    # 5. Buscar registros
    print("\n🔍 Buscando por email:")
    found_records = connector.search_records("Email", "prueba@ejemplo.com")
    print(f"Encontrados: {len(found_records)} registros")

if __name__ == "__main__":
    main()
```

---

## 🔍 Paso 5: Exploración de tablas

### 5.1 Script para explorar cualquier tabla

```python
# explorar_tabla.py
from airtable_connector import AirtableConnector

def explorar_tabla():
    """Script para explorar estructura y contenido de cualquier tabla"""
    
    connector = AirtableConnector()
    
    print("🔍 EXPLORANDO TABLA DE AIRTABLE")
    print("=" * 50)
    
    # Información básica
    config = connector.config["airtable"]
    print(f"📊 Base ID: {config['base_id']}")
    print(f"📋 Tabla: {config['table_name']}")
    
    # Obtener estructura
    print(f"\n📋 ESTRUCTURA DE CAMPOS:")
    structure = connector.get_field_structure()
    for i, (field, info) in enumerate(structure.items(), 1):
        print(f"{i:2d}. {field}")
        print(f"    Tipo: {info['type']}")
        print(f"    Ejemplo: {info['sample_value']}")
        print()
    
    # Contar registros totales
    all_records = connector.get_all_records()
    print(f"📊 ESTADÍSTICAS:")
    print(f"   Total registros: {len(all_records)}")
    
    # Analizar campos de selección
    print(f"\n🎛️  ANÁLISIS DE CAMPOS:")
    for field_name, info in structure.items():
        if info['type'] == 'str' and len(set([r['fields'].get(field_name) for r in all_records if r['fields'].get(field_name)])) <= 10:
            unique_values = set([r['fields'].get(field_name) for r in all_records if r['fields'].get(field_name)])
            if len(unique_values) <= 10:
                print(f"   {field_name}: {list(unique_values)}")
    
    # Mostrar algunos registros de ejemplo
    print(f"\n📝 REGISTROS DE EJEMPLO (primeros 3):")
    for i, record in enumerate(all_records[:3], 1):
        print(f"\n{i}. Record ID: {record['id']}")
        for field, value in record['fields'].items():
            print(f"   {field}: {str(value)[:100]}")

if __name__ == "__main__":
    explorar_tabla()
```

---

## 🔒 Paso 6: Mejores prácticas de seguridad

### 6.1 Gestión de tokens

```bash
# .env (NUNCA subir a Git)
AIRTABLE_TOKEN=patXXXXXXXXXXXXXX.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
AIRTABLE_BASE_ID=appABCDEF12345678

# .gitignore
.env
config.json
secrets/
*.key
```

### 6.2 Rotación de tokens

```python
# token_manager.py
from datetime import datetime, timedelta

class TokenManager:
    """Gestor para rotación automática de tokens"""
    
    def __init__(self):
        self.token_created = datetime.now()
        self.rotation_days = 90  # Rotar cada 90 días
    
    def should_rotate_token(self) -> bool:
        """Verificar si el token debe rotarse"""
        days_since_creation = (datetime.now() - self.token_created).days
        return days_since_creation >= self.rotation_days
    
    def log_token_usage(self, operation: str, success: bool):
        """Registrar uso del token para auditoría"""
        timestamp = datetime.now().isoformat()
        log_entry = f"{timestamp} - {operation} - {'SUCCESS' if success else 'FAILED'}"
        
        with open("token_usage.log", "a") as f:
            f.write(log_entry + "\n")
```

### 6.3 Manejo de errores robusto

```python
# error_handler.py
import time
from functools import wraps

def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """Decorator para reintentar operaciones fallidas"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    print(f"Intento {attempt + 1} falló: {e}. Reintentando en {delay}s...")
                    time.sleep(delay * (attempt + 1))  # Backoff exponencial
            return None
        return wrapper
    return decorator

# Uso:
@retry_on_failure(max_retries=3, delay=2.0)
def operacion_critica():
    # Tu código aquí
    pass
```

---

## 📊 Paso 7: Casos de uso comunes

### 7.1 Sincronización de datos

```python
def sincronizar_datos(source_connector, target_connector, field_mapping):
    """Sincronizar datos entre dos tablas de Airtable"""
    
    # Obtener datos de origen
    source_records = source_connector.get_all_records()
    
    for record in source_records:
        source_fields = record['fields']
        
        # Mapear campos
        target_fields = {}
        for source_field, target_field in field_mapping.items():
            if source_field in source_fields:
                target_fields[target_field] = source_fields[source_field]
        
        # Verificar si existe en destino
        existing = target_connector.search_records("ID_Externo", record['id'])
        
        if existing:
            # Actualizar existente
            target_connector.update_record(existing[0]['id'], target_fields)
        else:
            # Crear nuevo
            target_fields["ID_Externo"] = record['id']
            target_connector.create_record(target_fields)
```

### 7.2 Validación de datos

```python
def validar_registro(fields: Dict, validation_rules: Dict) -> List[str]:
    """Validar campos según reglas definidas"""
    errors = []
    
    for field, rules in validation_rules.items():
        value = fields.get(field)
        
        # Campo obligatorio
        if rules.get('required') and not value:
            errors.append(f"Campo {field} es obligatorio")
        
        # Tipo de dato
        if value and 'type' in rules:
            expected_type = rules['type']
            if not isinstance(value, expected_type):
                errors.append(f"Campo {field} debe ser tipo {expected_type.__name__}")
        
        # Valores válidos
        if value and 'valid_values' in rules:
            if value not in rules['valid_values']:
                errors.append(f"Campo {field} debe ser uno de: {rules['valid_values']}")
        
        # Longitud máxima
        if value and 'max_length' in rules:
            if len(str(value)) > rules['max_length']:
                errors.append(f"Campo {field} excede longitud máxima de {rules['max_length']}")
    
    return errors
```

---

## 🚀 Paso 8: Template de proyecto

### 8.1 Estructura de carpetas recomendada

```
mi_proyecto_airtable/
├── config/
│   ├── config.json
│   ├── config.example.json
│   └── .env
├── src/
│   ├── airtable_connector.py
│   ├── validators.py
│   └── main.py
├── docs/
│   └── SETUP.md
├── tests/
│   └── test_connector.py
├── logs/
├── .gitignore
├── requirements.txt
└── README.md
```

### 8.2 requirements.txt

```
pyairtable>=2.0.0
python-dotenv>=0.19.0
requests>=2.28.0
```

---

## ✅ Checklist de verificación

### Antes de ir a producción:

- [ ] **Token configurado** correctamente
- [ ] **Base ID** verificado
- [ ] **Nombres de tabla** confirmados
- [ ] **Estructura de campos** documentada
- [ ] **Permisos mínimos** del token
- [ ] **Manejo de errores** implementado
- [ ] **Logs** configurados
- [ ] **Validaciones** de datos
- [ ] **Backup** de configuración
- [ ] **Documentación** actualizada

---

## 📞 Soporte y recursos

### Documentación oficial:
- [Airtable API Documentation](https://airtable.com/developers/web/api/introduction)
- [pyairtable GitHub](https://github.com/gtalarico/pyairtable)

### Herramientas útiles:
- [Postman para testing API](https://www.postman.com/)
- [Airtable API Explorer](https://airtable.com/api)

### Comunidad:
- [Airtable Community](https://community.airtable.com/)
- [Stack Overflow - Airtable tag](https://stackoverflow.com/questions/tagged/airtable)

---

*Esta guía está diseñada para ser reutilizable en cualquier proyecto que requiera integración con Airtable. Adapta los ejemplos a tu caso de uso específico.*
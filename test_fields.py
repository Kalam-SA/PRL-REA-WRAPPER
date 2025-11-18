import json
import os
from pyairtable import Api

# Cargar configuración desde archivo config.json
def load_config():
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Error: No se encontró config.json")
        print("💡 Crea un archivo config.json con:")
        print('{\n  "airtable_token": "TU_TOKEN_AQUI",\n  "base_id": "TU_BASE_ID_AQUI",\n  "table_name": "CI_SUBCONTRATAS"\n}')
        exit(1)
    except json.JSONDecodeError:
        print("❌ Error: config.json no es un JSON válido")
        exit(1)

config = load_config()

# Conectar
api = Api(config['airtable_token'])
table = api.table(config['base_id'], config['table_name'])

# Obtener primer registro para ver estructura
print("🔍 Obteniendo estructura de campos...")
try:
    first_record = table.first()
    
    if first_record:
        fields = first_record.get('fields', {})
        print("\n📋 Campos disponibles:")
        for field_name in sorted(fields.keys()):
            value = fields[field_name]
            print(f"  - {field_name}: {type(value).__name__} = {str(value)[:50]}{'...' if len(str(value)) > 50 else ''}")
    else:
        print("❌ No se encontraron registros")
        
except Exception as e:
    print(f"❌ Error: {e}")
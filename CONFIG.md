# 🔧 Configuración del config.json

Este documento explica cómo configurar correctamente el archivo `config.json` para el PRL REA Wrapper.

## 📋 Requisitos previos

1. **Token de Airtable** con permisos de lectura/escritura
2. **Base ID** de la base de datos Airtable
3. **Acceso** a la tabla `CI_SUBCONTRATAS`

## 🚀 Pasos de configuración

### 1. Crear el archivo config.json

Copia el archivo `config.example.json` y renómbralo a `config.json`:

```bash
cp config.example.json config.json
```

### 2. Obtener Token de Airtable

1. Ve a [Airtable Developer Hub](https://airtable.com/developers/web/api/introduction)
2. Click en **"Create token"**
3. **Name**: `PRL REA Wrapper - [TU_NOMBRE]`
4. **Scopes** necesarios:
   - `data.records:read`
   - `data.records:write` 
   - `schema.bases:read`
5. **Access**: Selecciona la base que contiene `CI_SUBCONTRATAS`
6. Click **"Create token"**
7. **¡IMPORTANTE!** Copia el token inmediatamente (solo se muestra una vez)

### 3. Obtener Base ID

1. Ve a tu base de Airtable en el navegador
2. La URL será algo como: `https://airtable.com/appXXXXXXXXXXXXXX/...`
3. El Base ID es la parte `appXXXXXXXXXXXXXX`

### 4. Configurar config.json

Edita el archivo `config.json` con tus credenciales:

```json
{
  "airtable_token": "patXXXXXXXXXXXXXX.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
  "base_id": "appXXXXXXXXXXXXXX",
  "table_name": "CI_SUBCONTRATAS",
  "rea_url": "https://expinterweb.mites.gob.es/rea/pub/consulta.htm",
  "batch_size": 15,
  "delay_between_requests": 2,
  "timeout": 30
}
```

### 5. Parámetros de configuración

| Parámetro | Descripción | Valor por defecto |
|-----------|-------------|-------------------|
| `airtable_token` | Token de API de Airtable | **REQUERIDO** |
| `base_id` | ID de la base de Airtable | **REQUERIDO** |
| `table_name` | Nombre de la tabla | `CI_SUBCONTRATAS` |
| `rea_url` | URL del servicio REA | URL del MITES |
| `batch_size` | Empresas por ejecución | `15` |
| `delay_between_requests` | Pausa entre consultas (seg) | `2` |
| `timeout` | Timeout HTTP (seg) | `30` |

## 🔒 Seguridad

### ⚠️ IMPORTANTE: 
- **NUNCA** subas `config.json` a Git
- **NUNCA** compartas tu token de Airtable
- **REGENERA** el token si se compromete
- **USA** tokens específicos por proyecto/usuario

### 🛡️ Buenas prácticas:

1. **Tokens específicos**: Crea un token por cada usuario/entorno
2. **Permisos mínimos**: Solo los scopes necesarios
3. **Rotación**: Cambia tokens cada 3-6 meses
4. **Monitoreo**: Revisa el uso en Airtable regularmente

## ✅ Verificar configuración

### Prueba la configuración:

```bash
# Probar estructura de campos
python test_fields.py

# Ejecutar en modo debug
python prl_rea_wrapper.py --debug
```

### Campos requeridos en Airtable:

La tabla `CI_SUBCONTRATAS` debe tener estos campos:

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `SUBCONTRATA` | Single line text | Nombre empresa |
| `CIF` | Single line text | CIF/NIF empresa |
| `TIPO_ID_EMPRESA` | Single select | NIF/NIE/CIF |
| `PROCEDE_REA_AUTO` | Single select | SI_PROCEDE/NO_PROCEDE |
| `EMPRESA_ACTIVA/INACTIVA` | Single select | ACTIVA/INACTIVA |
| `REA_RESULT` | Single line text | Resultado consulta |
| `REA_COMPROBACION_AUT` | Single line text | Timestamp |

## 🚨 Solución de problemas

### Error: "Debes configurar airtable_token"
- Verifica que `config.json` existe
- Verifica que el token no esté vacío o sea "TU_TOKEN_AQUI"

### Error: "Error conectando a Airtable"
- Verifica el token de Airtable
- Verifica el Base ID
- Comprueba permisos del token

### Error: "No se encontraron registros"
- Verifica el nombre de la tabla
- Comprueba que hay registros con `PROCEDE_REA_AUTO = 'SI_PROCEDE'` y `EMPRESA_ACTIVA/INACTIVA = 'ACTIVA'`

## 📞 Soporte

Si tienes problemas con la configuración:
1. Verifica que todos los campos requeridos existen en Airtable
2. Ejecuta `python test_fields.py` para ver la estructura
3. Ejecuta en modo `--debug` para más información
4. Revisa los logs en `logs/prl_rea_YYYYMMDD_HHMMSS.log`
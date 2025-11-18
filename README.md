# PRL-REA-WRAPPER

Automatización REA **SEGURA** para ejecución programada cada 2 horas.

## 🔐 Características de Seguridad:

- ✅ **Sin credenciales hardcodeadas**: Configuración externa obligatoria
- ✅ **Logging local**: Logs se guardan donde está el ejecutable
- ✅ **Validación de tokens**: Verifica formato de credenciales
- ✅ **Configuración portable**: Funciona desde cualquier directorio
- ✅ **Sin dependencias externas**: Ejecutable standalone

## ✅ Características funcionales:

- ✅ **Selección inteligente**: Prioriza registros más antiguos
- ✅ **Procesamiento por lotes**: 15 empresas por ejecución  
- ✅ **Programación automática**: Ideal para Programador de Tareas
- ✅ **Logging completo**: Trazabilidad de todas las operaciones
- ✅ **Recuperación automática**: Continúa donde se quedó si falla

## 🔒 Flujo de seguridad:

1. **Verificación**: Valida credenciales en config.json externo
2. **Conexión**: Verifica acceso a Airtable y REA  
3. **Selección**: Encuentra los 15 registros más antiguos
4. **Procesamiento**: Consulta REA con pausas entre requests
5. **Actualización**: Actualiza resultados y timestamps
6. **Logging**: Guarda log completo en carpeta local

## 📁 Archivos:

- `prl_rea_wrapper.py` - Script principal
- `config.json` - Configuración EXTERNA (no en ejecutable)
- `requirements.txt` - Dependencias Python
- `build_exe.py` - Script para generar ejecutable seguro
- `build_secure.bat` - Instalador automático seguro
- `logs/` - Carpeta de logs automáticos (local)

## 🚀 Uso:

```bash
# Desarrollo
python prl_rea_wrapper.py

# Test con logging detallado
python prl_rea_wrapper.py --debug

# Generar ejecutable SEGURO
.\build_secure.bat
```

## 🔐 Seguridad:

- Las credenciales NUNCA se incluyen en el ejecutable
- config.json debe estar en la misma carpeta que el .exe
- Los logs se guardan localmente sin credenciales
- Validación de formato de tokens antes de usar
- El ejecutable puede distribuirse sin riesgo de exposición
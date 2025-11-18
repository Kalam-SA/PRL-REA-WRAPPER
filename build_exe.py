import os
import sys
import subprocess
import shutil
import json
from pathlib import Path

def build_executable():
    """
    Generar ejecutable SEGURO con PyInstaller
    """
    
    print("🔧 Generando ejecutable PRL-REA-WRAPPER SEGURO...")
    
    # Verificar PyInstaller
    try:
        import PyInstaller
        print("✅ PyInstaller encontrado")
    except ImportError:
        print("❌ PyInstaller no encontrado")
        print("Instala con: pip install pyinstaller")
        return False
    
    # Configuración de build
    script_name = "prl_rea_wrapper.py"
    exe_name = "PRL-REA-WRAPPER"
    
    # Comando PyInstaller - SEGURO (sin incluir credenciales)
    cmd = [
        "pyinstaller",
        "--onefile",                    # Un solo archivo
        "--console",                    # Con ventana de consola para logs
        "--name", exe_name,             # Nombre del ejecutable
        "--distpath", "./dist",         # Carpeta de salida
        "--workpath", "./build",        # Carpeta temporal
        "--specpath", "./build",        # Archivo .spec
        "--clean",                      # Limpiar cache
        script_name
    ]
    
    # Crear carpetas
    os.makedirs("dist", exist_ok=True)
    os.makedirs("build", exist_ok=True)
    
    try:
        # Ejecutar PyInstaller
        print("🏗️  Ejecutando PyInstaller...")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        print("✅ Ejecutable generado exitosamente")
        
        # Verificar archivo
        exe_path = f"./dist/{exe_name}.exe"
        if os.path.exists(exe_path):
            size = os.path.getsize(exe_path) / (1024*1024)  # MB
            print(f"📦 Archivo: {exe_path}")
            print(f"📏 Tamaño: {size:.1f} MB")
            
            # Crear configuración segura
            print("� Creando configuración segura...")
            create_secure_config("./dist/config.json")
            
            # Crear directorio de logs
            os.makedirs("./dist/logs", exist_ok=True)
            
            # Copiar documentación
            print("📋 Copiando documentación...")
            create_security_readme("./dist/")
            
            print("🎉 Build completado!")
            print(f"🚀 Ejecutable listo en: {os.path.abspath(exe_path)}")
            print("\n🔐 INSTRUCCIONES DE SEGURIDAD:")
            print("1. Edita dist/config.json con tus credenciales")
            print("2. NO compartas el archivo config.json")
            print("3. Los logs se guardan en dist/logs/")
            print("4. El ejecutable NO contiene credenciales hardcodeadas")
            
            return True
        else:
            print("❌ No se encontró el ejecutable generado")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Error en PyInstaller: {e}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

def create_secure_config(config_path: str):
    """Crear configuración segura sin credenciales"""
    
    secure_config = {
        "airtable_token": "TU_TOKEN_AQUI",
        "base_id": "TU_BASE_ID_AQUI",
        "table_name": "CI_SUBCONTRATAS",
        "view_name": "ReaAutomaticoList",
        "batch_size": 15,
        "delay_between_requests": 2,
        "max_retries": 3,
        "timeout": 30,
        "rea_url": "https://expinterweb.mites.gob.es/rea/pub/consulta.htm",
        "process_all_records": True,
        "prioritize_unverified": True,
        "_security_note": "Este archivo contiene credenciales sensibles. NO lo compartas."
    }
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(secure_config, f, indent=2, ensure_ascii=False)
        
def create_security_readme(dist_dir: str):
    """Crear README de seguridad"""
    
    readme_content = """# PRL-REA-WRAPPER - Guía de Seguridad

## 🔐 CONFIGURACIÓN SEGURA

### 1. Configurar credenciales
Edita `config.json` y reemplaza:
- `TU_TOKEN_AQUI` con tu Personal Access Token de Airtable
- `TU_BASE_ID_AQUI` con tu Base ID de Airtable

### 2. Proteger credenciales
❌ NO hacer:
- Enviar config.json por email
- Subir config.json a repositorios
- Compartir config.json con terceros

✅ SÍ hacer:
- Mantener config.json en local
- Hacer backup seguro de credenciales
- Renovar tokens periódicamente

## 📁 ESTRUCTURA DE ARCHIVOS

```
PRL-REA-WRAPPER.exe     # Ejecutable principal
config.json            # Configuración (CONFIDENCIAL)
logs/                  # Logs automáticos
  prl_rea_YYYYMMDD_HHMMSS.log
SECURITY.md            # Este archivo
```

## 🚀 USO

### Ejecución normal
```
PRL-REA-WRAPPER.exe
```

### Con logging detallado
```
PRL-REA-WRAPPER.exe --debug
```

## 📊 PROGRAMACIÓN AUTOMÁTICA

Para ejecutar cada 2 horas:
1. Abrir "Programador de tareas" de Windows
2. Crear tarea básica
3. Trigger: Diariamente, repetir cada 2 horas
4. Acción: Iniciar programa `PRL-REA-WRAPPER.exe`
5. Directorio: Ruta donde están los archivos

## 🔍 LOGS

Los logs se guardan automáticamente en `logs/`:
- Timestamp de cada operación
- Empresas procesadas
- Errores y estadísticas
- NO contienen credenciales

## ⚠️ SOLUCIÓN DE PROBLEMAS

Error: "Configuración incompleta"
→ Edita config.json con credenciales reales

Error: "Token no válido"  
→ Verifica el Personal Access Token en Airtable

Error: "Base no encontrada"
→ Verifica el Base ID en Airtable

## 📞 SOPORTE

Para soporte técnico, proporciona:
- Archivo de log (sin credenciales)
- Descripción del error
- Configuración (sin tokens)
"""
    
    with open(os.path.join(dist_dir, "SECURITY.md"), 'w', encoding='utf-8') as f:
        f.write(readme_content)

def main():
    """Función principal"""
    
    print("=" * 50)
    print("🏭 PRL-REA-WRAPPER - Build Script")
    print("=" * 50)
    
    # Verificar archivos requeridos
    required_files = ["prl_rea_wrapper.py", "config.json", "requirements.txt"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ Archivos faltantes: {', '.join(missing_files)}")
        return False
    
    # Generar ejecutable
    success = build_executable()
    
    if success:
        print("\n📝 Instrucciones:")
        print("1. Edita dist/config.json con tus credenciales")
        print("2. Ejecuta PRL-REA-WRAPPER.exe")
        print("3. Programa en Tareas de Windows cada 2 horas")
        
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
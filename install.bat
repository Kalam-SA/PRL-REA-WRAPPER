@echo off
echo =====================================
echo PRL-REA-WRAPPER - Instalador
echo =====================================

echo 📦 Instalando dependencias...
pip install -r requirements.txt

if %ERRORLEVEL% EQU 0 (
    echo ✅ Dependencias instaladas correctamente
    echo.
    echo 🧪 Probando el script...
    python prl_rea_wrapper.py --help
    echo.
    echo 📝 Instrucciones:
    echo 1. Edita config.json con tus credenciales de Airtable
    echo 2. Ejecuta: python prl_rea_wrapper.py
    echo 3. Para generar .exe: python build_exe.py
) else (
    echo ❌ Error instalando dependencias
    echo Verifica tu conexión a internet y pip
)

pause
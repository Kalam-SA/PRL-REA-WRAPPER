@echo off
echo =====================================
echo PRL-REA-WRAPPER - Instalador SEGURO
echo =====================================

echo 📦 Instalando PyInstaller...
pip install pyinstaller

if %ERRORLEVEL% EQU 0 (
    echo ✅ PyInstaller instalado correctamente
    echo.
    echo 🔧 Generando ejecutable seguro...
    python build_exe.py
    echo.
    echo 🔐 IMPORTANTE: 
    echo - El ejecutable NO contiene credenciales
    echo - Edita dist/config.json con tus tokens
    echo - Los logs se guardan en dist/logs/
) else (
    echo ❌ Error instalando PyInstaller
    echo Verifica tu conexión a internet
)

pause
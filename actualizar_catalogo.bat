@echo off
cd /d "%~dp0"
py -m pip install --quiet openpyxl
py admin\actualizar_catalogo.py
pause

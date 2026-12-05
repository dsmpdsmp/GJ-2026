@echo off
chcp 65001 >nul
rem Godot ищется по очереди: у Артура, у тиммейта, рядом с игрой
set "G=C:\Users\petro\OneDrive\Desktop\проект\_godot\Godot_v4.7.2-stable_win64.exe"
if not exist "%G%" set "G=C:\Users\Hp\Documents\Godot_v4.7.2-stable_win64\Godot_v4.7.2-stable_win64.exe"
if not exist "%G%" set "G=%~dp0Godot_v4.7.2-stable_win64.exe"
if not exist "%G%" (echo Не найден Godot 4.7.2. Пропишите путь к нему в Играть.bat & pause & exit /b 1)
start "" "%G%" --path "%~dp0."
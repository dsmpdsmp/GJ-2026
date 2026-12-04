@echo off
chcp 65001 >nul
rem Проверка окна продавца: снимки в test_out\shop
cd /d "%~dp0"
set "G=C:\Users\student\Desktop\Godot\Godot_v4.7.2-stable_win64.exe"
set "O=%~dp0test_out\shop"
if exist "%O%" rmdir /s /q "%O%"
mkdir "%O%"
start "" /wait "%G%" --path "%~dp0игра" --log-file "%O%\log.txt" -- "shopshot=%O%"

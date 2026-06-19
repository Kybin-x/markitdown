@echo off
chcp 65001 >nul
title MarkItDown GUI
echo MarkItDown GUI - 文件转 Markdown 工具
echo.
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.10+
    echo 下载：https://www.python.org/downloads/
    pause & exit /b 1
)
python -c "import markitdown" 2>nul
if %errorlevel% neq 0 (
    echo 正在安装 markitdown...
    pip install "markitdown[all]" -i https://pypi.org/simple/ -q
    if %errorlevel% neq 0 ( echo 安装失败 & pause & exit /b 1 )
)
python "%~dp0main_windows.py"
if %errorlevel% neq 0 pause

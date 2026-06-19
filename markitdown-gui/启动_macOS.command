#!/bin/bash
DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON=""
for cmd in python3.12 python3.11 python3.10 python3 python; do
    if command -v "$cmd" &>/dev/null; then
        VER=$("$cmd" -c "import sys; print(sys.version_info >= (3,10))" 2>/dev/null)
        if [ "$VER" = "True" ]; then PYTHON="$cmd"; break; fi
    fi
done
if [ -z "$PYTHON" ]; then
    osascript -e 'display dialog "未找到 Python 3.10+\n请先安装：https://www.python.org/downloads/" buttons {"确定"} default button 1 with icon caution'
    open "https://www.python.org/downloads/"; exit 1
fi
$PYTHON -c "import markitdown" 2>/dev/null
if [ $? -ne 0 ]; then
    osascript -e 'display dialog "首次运行需安装依赖（约1-2分钟）\n点击确定开始..." buttons {"确定"} default button 1'
    $PYTHON -m pip install "markitdown[all]" -i https://pypi.org/simple/ --quiet 2>/dev/null || \
    $PYTHON -m pip install "markitdown[all]" -i https://pypi.org/simple/ --quiet --break-system-packages 2>/dev/null
    $PYTHON -c "import markitdown" 2>/dev/null || {
        osascript -e 'display dialog "安装失败，请手动运行：\npip install markitdown[all] -i https://pypi.org/simple/" buttons {"确定"} default button 1 with icon stop'
        exit 1
    }
fi
cd "$DIR"
$PYTHON main_mac.py

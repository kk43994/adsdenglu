@echo off
chcp 65001 >nul 2>&1
title AdsPower Pro

echo AdsPower Pro - 高级批量管理系统
echo =====================================
echo.
echo 正在启动程序...
echo.

python ios_style_gui.py

if %errorlevel% neq 0 (
    echo.
    echo 启动iOS界面失败，尝试启动备用界面...
    python modern_gui.py

    if %errorlevel% neq 0 (
        echo.
        echo 所有GUI界面启动失败，请检查PyQt5是否正确安装
        echo 运行: pip install PyQt5
        pause
    )
)

exit
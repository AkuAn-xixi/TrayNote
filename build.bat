@echo off
chcp 65001 >nul
echo ========================================
echo    TrayNote 打包脚本
echo ========================================
echo.

echo 1. 清理之前的打包文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo    清理完成！
echo.

echo 2. 开始打包...
pyinstaller --noconsole --onefile --icon=icon.png --name=TrayNote main.py
echo.

echo 3. 检查打包是否成功...
if exist dist\TrayNote.exe (
    echo ========================================
    echo    打包成功！
    echo ========================================
    echo.
    echo    程序位置: dist\TrayNote.exe
    echo.
    echo    你可以直接运行 dist\TrayNote.exe
    echo    或者把这个文件复制到其他位置使用！
    echo.
) else (
    echo ========================================
    echo    打包失败！
    echo ========================================
    echo.
    echo 请检查错误信息！
    echo.
)

echo 按任意键退出...
pause >nul

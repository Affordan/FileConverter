@echo off
chcp 65001 >nul
echo ========================================
echo FileConverter 自动封装脚本 v2.1 (Conda支持)
echo ========================================

REM 检查 Conda 环境
echo [1/7] 检查 Conda 环境...
conda --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未找到 Conda，请先安装 Anaconda 或 Miniconda
    echo 下载地址：https://docs.conda.io/en/latest/miniconda.html
    pause
    exit /b 1
)
conda --version
echo ✅ Conda 环境检查通过

REM 激活指定的 Conda 环境
echo [2/7] 激活 11_udev Conda 环境...
echo 启用11_udev Conda环境...
conda activate 11_udev
if errorlevel 1 (
    echo ❌ 错误：无法激活 11_udev 环境
    echo 请确认以下内容：
    echo 1. 11_udev 环境已存在
    echo 2. 环境名称拼写正确
    echo 3. Conda 已正确安装
    echo.
    echo 可用环境列表：
    conda env list
    pause
    exit /b 1
)
echo ✅ 11_udev 环境激活成功

REM 检查 Python 环境（在 Conda 环境中）
echo [3/7] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：在 11_udev 环境中未找到 Python
    echo 请在 11_udev 环境中安装 Python：
    echo conda install python=3.12
    pause
    exit /b 1
)
python --version
echo ✅ Python 环境检查通过

REM 检查 PyInstaller
echo [4/7] 检查 PyInstaller...
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  PyInstaller 未安装，正在安装...
    pip install pyinstaller
    if errorlevel 1 (
        echo ❌ PyInstaller 安装失败
        pause
        exit /b 1
    )
)
echo ✅ PyInstaller 检查通过

REM 安装项目依赖
echo [5/7] 安装项目依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ 依赖安装失败，请检查网络连接或 requirements.txt
    pause
    exit /b 1
)
echo ✅ 依赖安装完成

REM 清理旧的构建文件
echo [6/7] 清理旧的构建文件...
if exist build rmdir /s /q build >nul 2>&1
if exist dist rmdir /s /q dist >nul 2>&1
if exist *.spec del *.spec >nul 2>&1
echo ✅ 清理完成

REM 执行封装
echo [7/7] 开始封装应用程序...
echo 这可能需要几分钟时间，请耐心等待...
echo.

REM PyInstaller 参数说明：
REM --onefile: 打包为单个 exe 文件
REM --windowed: 不显示控制台窗口（GUI应用）
REM --name=convertTools: 指定输出文件名
REM --clean: 清理临时文件
REM --noconfirm: 覆盖输出目录而不询问
REM --hidden-import: 显式导入可能缺失的模块
REM --collect-all: 收集整个包（用于 OpenCV 等）
pyinstaller ^
    --onefile ^
    --windowed ^
    --name=convertTools ^
    --clean ^
    --noconfirm ^
    --hidden-import=tkinter ^
    --hidden-import=PIL._tkinter_finder ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    --hidden-import=PyPDF2 ^
    --hidden-import=pydub ^
    --hidden-import=chardet ^
    --collect-all=cv2 ^
    --collect-all=numpy ^
    src/main_gui.py

if errorlevel 1 (
    echo.
    echo ❌ 封装失败！
    echo.
    echo 可能的解决方案：
    echo 1. 检查是否所有依赖都已正确安装
    echo 2. 确保 11_udev 环境包含所需的所有包
    echo 3. 尝试以管理员权限运行此脚本
    echo 4. 查看 docs/BUILD_GUIDE.md 获取详细帮助
    echo.
    pause
    exit /b 1
)

REM 检查输出文件
if exist dist\convertTools.exe (
    echo.
    echo ========================================
    echo ✅ 封装成功！
    echo ========================================
    echo.
    echo 📦 输出信息：
    dir dist\convertTools.exe | find "convertTools.exe"
    echo.
    echo 📁 输出位置：dist\convertTools.exe
    echo 📏 文件大小：已显示在上面的信息中
    echo.
    echo 🚀 使用方法：
    echo    1. 双击 dist\convertTools.exe 运行程序
    echo    2. 或将 exe 文件复制到其他电脑使用
    echo.
    echo 📚 更多信息请查看：docs/BUILD_GUIDE.md
    echo ========================================
) else (
    echo.
    echo ❌ 错误：未找到输出文件 dist\convertTools.exe
    echo 请检查上面的错误信息
    pause
    exit /b 1
)

echo.
echo 🎉 封装流程完成！
echo 按任意键退出...
pause >nul
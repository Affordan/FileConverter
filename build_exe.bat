@echo off
setlocal enabledelayedexpansion

:: 进入脚本所在目录，保证相对路径正确
pushd %~dp0

echo Installing dependencies from requirements.txt...
:: 使用当前 Python 安装 pip，避免环境不一致
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

echo.
echo Building convertTools.exe with PyInstaller...
echo This may take a few minutes.

:: 组装可选图标参数（如果存在则添加）
set ICON_ARG=
if exist assets\icon.ico (
	set ICON_ARG=--icon=assets\icon.ico
	echo Using icon: assets\icon.ico
) else (
	echo Icon not found, building without custom icon.
)

:: --onefile: 打包为单个 exe
:: --windowed: 运行时不显示黑色控制台窗口
:: --name: 指定可执行文件名
:: src/main_gui.py: 你的主程序入口

python -m PyInstaller --onefile --windowed --name=convertTools %ICON_ARG% src/main_gui.py

echo.
echo ========================================================
echo Build complete!
echo Your application is located in the 'dist' folder:
echo dist/convertTools.exe
echo ========================================================
echo.

:: 注意：OpenCV 和 comtypes 的打包有时很复杂。
:: 如果 .exe 运行失败 (特别是关于 'cv2' 或 'comtypes.client' 的错误),
:: 你可能需要移除 --onefile 参数 (生成文件夹模式)，
:: 或者使用 --add-data/--add-binary 显式添加缺失的 .dll 文件。

popd
pause

@echo off
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

echo.
echo Building convertTools.exe with PyInstaller...
echo This may take a few minutes.

:: --onefile: 打包为单个 exe
:: --windowed: 运行时不显示黑色控制台窗口
:: --name: 指定可执行文件名
:: --icon: 指定图标 (如果 assets/icon.ico 存在)
:: src/main_gui.py: 你的主程序入口

pyinstaller --onefile --windowed --name=convertTools --icon=assets/icon.ico src/main_gui.py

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

pause
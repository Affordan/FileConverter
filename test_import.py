import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from main_gui import ConvertToolsApp
    print("Import successful")
    
    # 尝试创建应用实例但不显示
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()  # 隐藏窗口
    
    app = ConvertToolsApp()
    app.withdraw()  # 隐藏窗口
    
    print("App creation successful")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
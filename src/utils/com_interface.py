import comtypes.client

class OfficeApp:
    """
    一个用于管理 Microsoft Office COM 应用程序（如 Word, PowerPoint）
    的简单封装器。
    """
    _instances = {}

    def __init__(self, app_name):
        self.app = None
        self.app_name = app_name
        
        try:
            # 总是创建新实例，避免与用户已打开的窗口冲突
            self.app = comtypes.client.CreateObject(app_name)
            print(f"创建了新的 {app_name} 实例。")
        except Exception as e:
            raise EnvironmentError(
                f"无法启动 {app_name}。请确保已安装 Microsoft Office。错误: {e}"
            )
        
        # 仍然让主窗口可见，以绕过安全限制
        self.app.Visible = 1
        
        # 尝试最小化窗口，使其不那么碍眼
        try:
            # 1 = WdWindowState.wdWindowStateMinimize
            # 2 = PpWindowState.ppWindowMinimized
            if app_name == "Word.Application":
                self.app.WindowState = 1
            elif app_name == "Powerpoint.Application":
                self.app.WindowState = 2
        except Exception:
            pass # 最小化失败也无妨

    def get_app(self):
        """获取 COM 应用程序对象"""
        return self.app

    def quit(self):
        """退出应用程序"""
        if self.app:
            try:
                self.app.Quit()
                print(f"已关闭 {self.app_name} 实例。")
            except comtypes.COMError:
                pass # 进程可能已经关闭
            self.app = None
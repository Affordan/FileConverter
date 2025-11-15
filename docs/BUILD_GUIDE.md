# FileConverter 封装部署指南

## 📋 概述

本文档详细说明如何将 FileConverter 项目打包成独立的 Windows 可执行文件（.exe）。

## 🛠️ 封装工具

我们使用 **PyInstaller** 作为主要的打包工具，它能将 Python 应用程序及其依赖打包成独立的可执行文件。

## 📦 前置要求

### 系统要求
- Windows 10/11 操作系统
- Python 3.7+ 环境 或 Conda 环境
- 管理员权限（用于安装依赖和打包）

### 必需软件

#### 标准Python环境
```bash
# 安装 PyInstaller
pip install pyinstaller

# 安装项目依赖
pip install -r requirements.txt
```

#### Conda环境
```bash
# 安装 Anaconda 或 Miniconda
# 下载地址：https://docs.conda.io/en/latest/miniconda.html

# 创建新环境（可选）
conda create -n 11_udev python=3.12

# 激活环境
conda activate 11_udev

# 安装依赖
pip install -r requirements.txt
```

### Conda环境配置
- **推荐环境名**: `11_udev`
- **Python版本**: 3.12+ (当前环境使用3.14.0)
- **包管理**: 使用pip安装项目依赖
- **激活命令**: `conda activate 11_udev`

## 🔧 快速封装

### 方法一：使用批处理脚本（推荐）

#### 标准Python环境
1. **运行封装脚本**
   ```bash
   build_exe.bat
   ```

2. **等待完成**
   - 脚本会自动检查Python环境
   - 安装项目依赖
   - 执行 PyInstaller 打包
   - 生成的 exe 文件位于 `dist/` 目录

#### Conda环境（11_udev）
脚本已内置Conda环境支持，会自动：
1. 检查Conda是否安装
2. 激活 `11_udev` 环境
3. 在该环境中执行封装

**注意**：如果使用其他Conda环境，请修改脚本中的环境名称：
```batch
conda activate your_env_name
```

### 方法二：手动封装

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **执行封装命令**
   ```bash
   pyinstaller --onefile --windowed --name=convertTools src/main_gui.py
   ```

3. **参数说明**
   - `--onefile`: 生成单个 exe 文件
   - `--windowed`: 不显示控制台窗口
   - `--name=convertTools`: 指定输出文件名
   - `src/main_gui.py`: 主程序入口

## 📁 项目结构

```
FileConverter/
├── src/                    # 源代码目录
│   ├── main_gui.py         # 主程序入口
│   ├── gui_callbacks.py    # 回调函数
│   ├── modules/            # 功能模块
│   └── utils/              # 工具函数
├── docs/                   # 文档目录
├── dist/                   # 打包输出目录
│   └── convertTools.exe    # 生成的可执行文件
├── build/                  # 构建临时文件
├── assets/                 # 资源文件
├── requirements.txt        # 依赖列表
└── build_exe.bat          # 封装脚本
```

## ⚙️ 高级封装选项

### 自定义图标
```bash
pyinstaller --onefile --windowed --name=convertTools --icon=assets/icon.ico src/main_gui.py
```

### 包含额外数据文件
```bash
pyinstaller --onefile --windowed --name=convertTools --add-data="assets;assets" src/main_gui.py
```

### 指定 Python 路径
```bash
pyinstaller --onefile --windowed --name=convertTools --paths=src src/main_gui.py
```

## 🔍 常见问题解决

### 1. Conda环境相关问题

#### 问题：无法激活Conda环境
**错误信息**: `错误：无法激活 11_udev 环境`

**解决方案**:
```bash
# 检查可用环境
conda env list

# 如果环境不存在，创建新环境
conda create -n 11_udev python=3.12

# 激活环境
conda activate 11_udev

# 安装项目依赖
pip install -r requirements.txt
```

#### 问题：Conda未找到
**错误信息**: `错误：未找到 Conda`

**解决方案**:
1. 确保已安装 Anaconda 或 Miniconda
2. 将 Conda 添加到系统 PATH
3. 重新启动命令行窗口

### 2. 打包失败 - 缺少模块

**问题**: `ModuleNotFoundError: No module named 'xxx'`

**解决方案**:
```bash
# 方法一：显式导入缺失模块
pyinstaller --onefile --windowed --name=convertTools --hidden-import=module_name src/main_gui.py

# 方法二：使用 --collect-all
pyinstaller --onefile --windowed --name=convertTools --collect-all=package_name src/main_gui.py
```

### 2. OpenCV 相关错误

**问题**: `cv2` 模块找不到

**解决方案**:
```bash
# 确保 OpenCV 正确安装
pip uninstall opencv-python
pip install opencv-python

# 使用 --collect-all 包含 OpenCV
pyinstaller --onefile --windowed --name=convertTools --collect-all=cv2 src/main_gui.py
```

### 3. 文件过大

**问题**: exe 文件超过 100MB

**解决方案**:
```bash
# 使用 UPX 压缩（需要先安装 UPX）
pip install upx
pyinstaller --onefile --windowed --name=convertTools --upx-dir=upx_path src/main_gui.py

# 或者使用文件夹模式
pyinstaller --windowed --name=convertTools src/main_gui.py
```

### 4. 运行时错误

**问题**: exe 运行时出现 DLL 错误

**解决方案**:
```bash
# 方法一：使用 --noupx
pyinstaller --onefile --windowed --noupx --name=convertTools src/main_gui.py

# 方法二：手动复制 DLL 文件到 dist 目录
```

## 🚀 自动化封装脚本

### 完整的封装脚本 (build_exe.bat)

```batch
@echo off
echo ========================================
echo FileConverter 自动封装脚本
echo ========================================

REM 检查 Python 环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到 Python，请先安装 Python 3.7+
    pause
    exit /b 1
)

REM 安装依赖
echo 正在安装项目依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo 错误：依赖安装失败
    pause
    exit /b 1
)

REM 清理旧的构建文件
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM 执行封装
echo 正在封装应用程序...
pyinstaller --onefile --windowed --name=convertTools src/main_gui.py
if errorlevel 1 (
    echo 错误：封装失败
    pause
    exit /b 1
)

REM 检查输出
if exist dist\convertTools.exe (
    echo.
    echo ========================================
    echo 封装成功！
    echo 输出文件：dist\convertTools.exe
    echo 文件大小：
    dir dist\convertTools.exe | find "convertTools.exe"
    echo ========================================
) else (
    echo 错误：未找到输出文件
    pause
    exit /b 1
)

echo.
echo 封装完成！按任意键退出...
pause >nul
```

## 📊 性能优化

### 1. 减少文件大小

```bash
# 排除不必要的模块
pyinstaller --onefile --windowed --name=convertTools --exclude-module=tkinter.test src/main_gui.py

# 使用 UPX 压缩
pyinstaller --onefile --windowed --name=convertTools --upx-dir=path_to_upx src/main_gui.py
```

### 2. 提高启动速度

```bash
# 使用文件夹模式（启动更快但文件更多）
pyinstaller --windowed --name=convertTools src/main_gui.py
```

### 3. 内存优化

```bash
# 限制内存使用
pyinstaller --onefile --windowed --name=convertTools --runtime-hook=runtime_hooks.py src/main_gui.py
```

## 🧪 测试封装结果

### 基本功能测试
```bash
# 运行封装后的程序
dist\convertTools.exe

# 测试各个功能模块
# 1. Office 转 PDF
# 2. 图像转 PDF
# 3. 视频指纹生成
# 4. 新增的创意工具等
```

### 兼容性测试
- 在不同的 Windows 版本上测试
- 在没有 Python 环境的机器上测试
- 测试所有功能模块

## 📝 版本发布流程

### 1. 准备发布
```bash
# 1. 更新版本号
# 2. 更新 CHANGELOG.md
# 3. 运行完整测试
# 4. 执行封装
```

### 2. 创建发布包
```bash
# 创建发布目录
mkdir release
copy dist\convertTools.exe release\
copy README.md release\
copy LICENSE release\
```

### 3. 生成校验和
```bash
# 生成 MD5 校验和
certutil -hashfile release\convertTools.exe MD5 > release\checksum.txt
```

## 🔧 故障排除

### 查看详细错误信息
```bash
# 生成详细日志
pyinstaller --onefile --windowed --name=convertTools --log-level=DEBUG src/main_gui.py
```

### 调试模式
```bash
# 生成带控制台的版本进行调试
pyinstaller --onefile --console --name=convertTools_debug src/main_gui.py
```

## 📚 相关资源

- [PyInstaller 官方文档](https://pyinstaller.readthedocs.io/)
- [Python 打包最佳实践](https://packaging.python.org/)
- [Windows 应用程序部署指南](https://docs.microsoft.com/en-us/windows/apps/desktop/)

---

**注意**: 封装过程中遇到问题，请先检查依赖是否正确安装，然后查看 PyInstaller 的错误日志。
# FileConverter 项目文档

## 项目概述

FileConverter 是一个基于 Python 的文件格式转换工具，提供图形化界面用于多种文件格式之间的转换。该项目主要使用 Tkinter 构建 GUI，并集成了多个专业库来处理不同的文件转换任务。

### 核心功能

1. **PPT/PPTX 转 PDF** - 使用 Microsoft PowerPoint COM 接口
2. **Word 转 PDF** - 使用 Microsoft Word COM 接口
3. **图像转 PDF** - 使用 Pillow 库处理图像并生成 PDF
4. **视频指纹生成** - 提取视频帧并生成时间轴压缩图像

### 技术架构

- **GUI 框架**: Tkinter (Python 内置)
- **图像处理**: Pillow (PIL)
- **视频处理**: OpenCV (cv2)
- **Windows COM 自动化**: comtypes
- **打包工具**: PyInstaller

## 项目结构

```
FileConverter/
├── src/
│   ├── main_gui.py               # GUI 主界面和逻辑控制
│   ├── modules/                  # 核心功能模块
│   │   ├── pptx_module.py        # PPTX转PDF模块
│   │   ├── image_module.py       # 图像转PDF、排版模块
│   │   ├── word_module.py        # Word转PDF模块
│   │   └── video_fingerprint.py  # 电影指纹模块
│   └── utils/
│       └── com_interface.py      # COM接口封装
├── assets/
│   └── icon.ico                  # 应用程序图标
├── build_exe.bat                 # PyInstaller 打包脚本
├── requirements.txt              # 依赖库列表
└── test.py                       # 测试文件 (LaTeX 图像编译)
```

## 安装和运行

### 环境要求

- Python 3.7+
- Microsoft Office (用于 PPTX/Word 转 PDF 功能)
- Windows 操作系统 (COM 接口需要)

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
python src/main_gui.py
```

### 打包为可执行文件

```bash
# 运行打包脚本
build_exe.bat
```

打包后的可执行文件将位于 `dist/convertTools.exe`。

## 开发指南

### 模块说明

#### main_gui.py
主程序入口，包含 Tkinter GUI 的完整实现。使用标签页组织不同功能模块。

#### com_interface.py
封装了 Microsoft Office COM 应用程序的管理，提供 Word 和 PowerPoint 的统一接口。

#### pptx_module.py
实现 PPT/PPTX 到 PDF 的转换，使用 PowerPoint COM 接口。

#### word_module.py
实现 Word 到 PDF 的转换，使用 Word COM 接口。

#### image_module.py
处理图像文件转 PDF，支持多种图像格式和排版功能。

#### video_fingerprint.py
视频指纹生成核心算法，提取视频帧并生成时间轴压缩图像。

### 开发约定

1. **错误处理**: 所有模块都包含适当的异常处理和用户友好的错误消息
2. **路径处理**: 使用 `os.path.abspath()` 确保路径兼容性
3. **COM 接口**: 遵循 COM 应用程序的最佳实践，包括资源清理
4. **进度反馈**: 长时间操作提供进度回调机制

### 测试

项目包含一个测试文件 `test.py`，用于 LaTeX 图像编译功能的测试。

## 注意事项

1. **Office 依赖**: PPTX 和 Word 转换功能需要安装 Microsoft Office
2. **打包复杂性**: OpenCV 和 comtypes 的打包可能需要额外配置
3. **平台限制**: COM 接口仅支持 Windows 平台
4. **路径处理**: 所有文件路径都应转换为绝对路径以确保 COM 兼容性
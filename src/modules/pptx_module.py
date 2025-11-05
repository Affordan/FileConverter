import os  # <-- 1. 导入 os 库

# PowerPoint 保存为 PDF 的格式编码
PDF_FORMAT = 32  # PowerPoint.PpSaveAsFileType.ppSaveAsPDF

def convert_ppt_to_pdf(powerpoint_app, input_path, output_path):
    """
    使用 PowerPoint COM 接口转换 PPT/PPTX 为 PDF。
    """
    presentation = None
    
    # 2. 关键：将路径转换为 COM 兼容的 Windows 绝对路径
    norm_input_path = os.path.abspath(input_path)
    norm_output_path = os.path.abspath(output_path)
    
    try:
        # 关键：添加 Untitled=False 和 WithWindow=False 
        # msoTrue = True, msoFalse = False
        # 这可以防止 Office 打开文件时弹出“受保护的视图”等模态窗口
        presentation = powerpoint_app.Presentations.Open(
            norm_input_path,  # <-- 3. 使用规范化路径
            ReadOnly=True, 
            Untitled=False, 
            WithWindow=False
        )
        presentation.SaveAs(norm_output_path, PDF_FORMAT) # <-- 4. 使用规范化路径
    except Exception as e:
        raise Exception(f"PPTX 转换失败 ({input_path}): {e}")
    finally:
        if presentation:
            presentation.Close()
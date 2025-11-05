import os  # <-- 1. 导入 os 库

# Word 保存为 PDF 的格式编码
PDF_FORMAT = 17  # Word.WdSaveFormat.wdFormatPDF

def convert_doc_to_pdf(word_app, input_path, output_path):
    """
    使用 Word COM 接口转换 DOC/DOCX 为 PDF。
    """
    doc = None
    
    # 2. 关键：将路径转换为 COM 兼容的 Windows 绝对路径
    norm_input_path = os.path.abspath(input_path)
    norm_output_path = os.path.abspath(output_path)

    try:
        # 关键：添加 Visible=False，使文档窗口在后台打开
        doc = word_app.Documents.Open(
            norm_input_path,  # <-- 3. 使用规范化路径
            ReadOnly=True, 
            Visible=False
        )
        doc.SaveAs(norm_output_path, FileFormat=PDF_FORMAT) # <-- 4. 使用规范化路径
    except Exception as e:
        raise Exception(f"Word 转换失败 ({input_path}): {e}")
    finally:
        if doc:
            doc.Close()
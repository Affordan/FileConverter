import os
import PyPDF2
from PyPDF2 import PdfMerger, PdfReader, PdfWriter

def merge_pdfs(pdf_paths, output_path):
    """
    合并多个PDF文件为一个PDF文件
    """
    if not pdf_paths:
        raise ValueError("未选择任何PDF文件。")
    
    merger = PdfMerger()
    
    try:
        for pdf_path in pdf_paths:
            if not os.path.exists(pdf_path):
                raise FileNotFoundError(f"文件不存在: {pdf_path}")
            merger.append(pdf_path)
        
        merger.write(output_path)
        merger.close()
    except Exception as e:
        merger.close()
        raise Exception(f"PDF合并失败: {e}")

def split_pdf(input_path, output_dir, split_type="page", split_value=1):
    """
    分割PDF文件
    
    Args:
        input_path: 输入PDF路径
        output_dir: 输出目录
        split_type: "page"按页数分割, "chapter"按章节分割
        split_value: 分割值（页数或章节标识）
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    try:
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)
        
        if split_type == "page":
            # 按页数分割
            for i in range(0, total_pages, split_value):
                writer = PdfWriter()
                end_page = min(i + split_value, total_pages)
                
                for j in range(i, end_page):
                    writer.add_page(reader.pages[j])
                
                output_filename = f"{os.path.splitext(os.path.basename(input_path))[0]}_part{i//split_value + 1}.pdf"
                output_path = os.path.join(output_dir, output_filename)
                
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
        
        elif split_type == "chapter":
            # 按章节分割（简单实现，假设每章从新页开始）
            writer = PdfWriter()
            chapter_num = 1
            
            for i, page in enumerate(reader.pages):
                writer.add_page(page)
                
                # 简单的章节检测：每10页一章（可根据需要修改）
                if (i + 1) % split_value == 0 or i == total_pages - 1:
                    output_filename = f"{os.path.splitext(os.path.basename(input_path))[0]}_chapter{chapter_num}.pdf"
                    output_path = os.path.join(output_dir, output_filename)
                    
                    with open(output_path, 'wb') as output_file:
                        writer.write(output_file)
                    
                    writer = PdfWriter()
                    chapter_num += 1
    
    except Exception as e:
        raise Exception(f"PDF分割失败: {e}")

def encrypt_pdf(input_path, output_path, password):
    """
    加密PDF文件
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        # 复制所有页面
        for page in reader.pages:
            writer.add_page(page)
        
        # 添加密码保护
        writer.encrypt(password)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    except Exception as e:
        raise Exception(f"PDF加密失败: {e}")

def decrypt_pdf(input_path, output_path, password):
    """
    解密PDF文件
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    try:
        reader = PdfReader(input_path)
        
        if reader.is_encrypted:
            if not reader.decrypt(password):
                raise ValueError("密码错误或PDF文件损坏")
        
        writer = PdfWriter()
        
        # 复制所有页面
        for page in reader.pages:
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    except Exception as e:
        raise Exception(f"PDF解密失败: {e}")

def get_pdf_info(input_path):
    """
    获取PDF文件信息
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    try:
        reader = PdfReader(input_path)
        info = {
            "页数": len(reader.pages),
            "是否加密": reader.is_encrypted,
            "标题": reader.metadata.get('/Title', '未知') if reader.metadata else '未知',
            "作者": reader.metadata.get('/Author', '未知') if reader.metadata else '未知',
            "创建者": reader.metadata.get('/Creator', '未知') if reader.metadata else '未知',
            "文件大小": f"{os.path.getsize(input_path) / 1024:.2f} KB"
        }
        return info
    except Exception as e:
        raise Exception(f"获取PDF信息失败: {e}")
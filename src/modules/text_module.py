import os
import chardet
import re

def detect_file_encoding(file_path):
    """
    检测文件编码
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read()
            result = chardet.detect(raw_data)
            return result['encoding'], result['confidence']
    except Exception as e:
        raise Exception(f"编码检测失败: {e}")

def convert_text_encoding(input_path, output_path, target_encoding='utf-8'):
    """
    转换文本文件编码
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径
        target_encoding: 目标编码
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    try:
        # 检测源文件编码
        source_encoding, confidence = detect_file_encoding(input_path)
        
        # 如果置信度较低，尝试常见编码
        if confidence < 0.7:
            common_encodings = ['utf-8', 'gbk', 'gb2312', 'big5', 'utf-16']
            for encoding in common_encodings:
                try:
                    with open(input_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    source_encoding = encoding
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise Exception("无法确定文件编码")
        
        # 读取并转换编码
        with open(input_path, 'r', encoding=source_encoding) as f:
            content = f.read()
        
        with open(output_path, 'w', encoding=target_encoding) as f:
            f.write(content)
    
    except Exception as e:
        raise Exception(f"编码转换失败: {e}")

def merge_text_files(file_paths, output_path, add_separator=True, separator_text="\n--- 文件分隔符 ---\n"):
    """
    合并多个文本文件
    
    Args:
        file_paths: 文件路径列表
        output_path: 输出文件路径
        add_separator: 是否添加分隔符
        separator_text: 分隔符文本
    """
    if not file_paths:
        raise ValueError("未选择任何文件。")
    
    try:
        with open(output_path, 'w', encoding='utf-8') as output_file:
            for i, file_path in enumerate(file_paths):
                if not os.path.exists(file_path):
                    print(f"警告: 文件不存在，跳过: {file_path}")
                    continue
                
                # 检测文件编码
                encoding, _ = detect_file_encoding(file_path)
                
                # 尝试读取文件
                try:
                    with open(file_path, 'r', encoding=encoding) as input_file:
                        content = input_file.read()
                except UnicodeDecodeError:
                    # 如果检测的编码失败，尝试常见编码
                    for enc in ['utf-8', 'gbk', 'gb2312', 'big5']:
                        try:
                            with open(file_path, 'r', encoding=enc) as input_file:
                                content = input_file.read()
                            break
                        except UnicodeDecodeError:
                            continue
                    else:
                        print(f"警告: 无法读取文件，跳过: {file_path}")
                        continue
                
                # 写入内容
                output_file.write(content)
                
                # 添加分隔符（除了最后一个文件）
                if add_separator and i < len(file_paths) - 1:
                    output_file.write(separator_text)
    
    except Exception as e:
        raise Exception(f"文件合并失败: {e}")

def split_text_file(input_path, output_dir, split_type="lines", split_value=1000):
    """
    分割文本文件
    
    Args:
        input_path: 输入文件路径
        output_dir: 输出目录
        split_type: "lines"按行数分割, "size"按文件大小分割(KB)
        split_value: 分割值（行数或KB数）
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    try:
        # 检测文件编码
        encoding, _ = detect_file_encoding(input_path)
        
        base_filename = os.path.splitext(os.path.basename(input_path))[0]
        
        if split_type == "lines":
            # 按行数分割
            with open(input_path, 'r', encoding=encoding) as input_file:
                lines = input_file.readlines()
            
            total_lines = len(lines)
            part_num = 1
            
            for i in range(0, total_lines, split_value):
                part_lines = lines[i:i + split_value]
                output_filename = f"{base_filename}_part{part_num}.txt"
                output_path = os.path.join(output_dir, output_filename)
                
                with open(output_path, 'w', encoding='utf-8') as output_file:
                    output_file.writelines(part_lines)
                
                part_num += 1
        
        elif split_type == "size":
            # 按文件大小分割
            split_size_bytes = split_value * 1024  # KB转换为字节
            part_num = 1
            
            with open(input_path, 'r', encoding=encoding) as input_file:
                while True:
                    content = input_file.read(split_size_bytes)
                    if not content:
                        break
                    
                    # 确保不在字符中间分割
                    if not input_file.tell() == os.path.getsize(input_path):
                        # 继续读取直到遇到换行符
                        while True:
                            char = input_file.read(1)
                            if not char or char == '\n':
                                content += char if char == '\n' else ''
                                break
                            content += char
                    
                    output_filename = f"{base_filename}_part{part_num}.txt"
                    output_path = os.path.join(output_dir, output_filename)
                    
                    with open(output_path, 'w', encoding='utf-8') as output_file:
                        output_file.write(content)
                    
                    part_num += 1
    
    except Exception as e:
        raise Exception(f"文件分割失败: {e}")

def find_replace_in_files(file_paths, find_text, replace_text, use_regex=False, case_sensitive=True):
    """
    在多个文件中查找并替换文本
    
    Args:
        file_paths: 文件路径列表
        find_text: 要查找的文本
        replace_text: 替换文本
        use_regex: 是否使用正则表达式
        case_sensitive: 是否区分大小写
    
    Returns:
        list: 处理结果列表
    """
    if not file_paths:
        raise ValueError("未选择任何文件。")
    
    results = []
    
    for file_path in file_paths:
        if not os.path.exists(file_path):
            results.append({"file": file_path, "status": "文件不存在", "replacements": 0})
            continue
        
        try:
            # 检测文件编码
            encoding, _ = detect_file_encoding(file_path)
            
            # 读取文件内容
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
            
            original_content = content
            
            # 执行查找替换
            if use_regex:
                flags = 0 if case_sensitive else re.IGNORECASE
                content = re.sub(find_text, replace_text, content, flags=flags)
            else:
                if case_sensitive:
                    count = content.count(find_text)
                    content = content.replace(find_text, replace_text)
                else:
                    # 不区分大小写的替换
                    pattern = re.compile(re.escape(find_text), re.IGNORECASE)
                    count = len(pattern.findall(content))
                    content = pattern.sub(replace_text, content)
            
            # 如果内容有变化，写回文件
            if content != original_content:
                with open(file_path, 'w', encoding=encoding) as f:
                    f.write(content)
                
                replacements = len(re.findall(find_text, original_content)) if case_sensitive else count
                results.append({"file": file_path, "status": "成功", "replacements": replacements})
            else:
                results.append({"file": file_path, "status": "无匹配", "replacements": 0})
        
        except Exception as e:
            results.append({"file": file_path, "status": f"失败: {str(e)}", "replacements": 0})
    
    return results

def get_text_file_info(file_path):
    """
    获取文本文件信息
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    try:
        # 检测编码
        encoding, confidence = detect_file_encoding(file_path)
        
        # 获取文件信息
        file_size = os.path.getsize(file_path)
        
        # 读取文件内容获取行数
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
            lines = content.splitlines()
            line_count = len(lines)
            char_count = len(content)
            word_count = len(re.findall(r'\b\w+\b', content))
        
        info = {
            "文件大小": f"{file_size / 1024:.2f} KB",
            "编码": f"{encoding} (置信度: {confidence:.2%})",
            "行数": line_count,
            "字符数": char_count,
            "单词数": word_count
        }
        
        return info
    except Exception as e:
        raise Exception(f"获取文件信息失败: {e}")
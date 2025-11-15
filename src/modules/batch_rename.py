import os
import re
from datetime import datetime

def batch_rename_files(file_paths, rename_pattern, start_number=1, preview_mode=False):
    """
    批量重命名文件
    
    Args:
        file_paths: 文件路径列表
        rename_pattern: 重命名模式，支持 {n} 为序号，{name} 为原文件名，{date} 为日期
        start_number: 起始序号
        preview_mode: 是否为预览模式（不实际重命名）
    
    Returns:
        list: 重命名结果列表，包含原路径和新路径
    """
    if not file_paths:
        raise ValueError("未选择任何文件。")
    
    results = []
    current_date = datetime.now().strftime("%Y%m%d")
    
    # 按文件名排序
    sorted_files = sorted(file_paths)
    
    for i, file_path in enumerate(sorted_files):
        if not os.path.exists(file_path):
            results.append({"original": file_path, "new": file_path, "status": "文件不存在", "success": False})
            continue
        
        dir_path = os.path.dirname(file_path)
        original_name = os.path.splitext(os.path.basename(file_path))[0]
        extension = os.path.splitext(file_path)[1]
        
        # 替换模式中的占位符
        new_name = rename_pattern.replace("{n}", str(start_number + i))
        new_name = new_name.replace("{name}", original_name)
        new_name = new_name.replace("{date}", current_date)
        
        new_path = os.path.join(dir_path, new_name + extension)
        
        # 检查目标文件是否已存在
        if os.path.exists(new_path) and new_path != file_path:
            results.append({"original": file_path, "new": new_path, "status": "目标文件已存在", "success": False})
            continue
        
        # 如果不是预览模式，执行重命名
        if not preview_mode:
            try:
                os.rename(file_path, new_path)
                results.append({"original": file_path, "new": new_path, "status": "成功", "success": True})
            except Exception as e:
                results.append({"original": file_path, "new": new_path, "status": f"失败: {str(e)}", "success": False})
        else:
            results.append({"original": file_path, "new": new_path, "status": "预览", "success": True})
    
    return results

def batch_change_case(file_paths, case_type="lower"):
    """
    批量修改文件名大小写
    
    Args:
        file_paths: 文件路径列表
        case_type: "lower"转小写, "upper"转大写, "title"标题格式
    
    Returns:
        list: 重命名结果列表
    """
    if not file_paths:
        raise ValueError("未选择任何文件。")
    
    results = []
    
    for file_path in file_paths:
        if not os.path.exists(file_path):
            results.append({"original": file_path, "new": file_path, "status": "文件不存在", "success": False})
            continue
        
        dir_path = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        extension = os.path.splitext(filename)[1]
        name_only = os.path.splitext(filename)[0]
        
        if case_type == "lower":
            new_name = name_only.lower()
        elif case_type == "upper":
            new_name = name_only.upper()
        elif case_type == "title":
            new_name = name_only.title()
        else:
            results.append({"original": file_path, "new": file_path, "status": "无效的大小写类型", "success": False})
            continue
        
        new_path = os.path.join(dir_path, new_name + extension)
        
        if os.path.exists(new_path) and new_path != file_path:
            results.append({"original": file_path, "new": new_path, "status": "目标文件已存在", "success": False})
            continue
        
        try:
            os.rename(file_path, new_path)
            results.append({"original": file_path, "new": new_path, "status": "成功", "success": True})
        except Exception as e:
            results.append({"original": file_path, "new": new_path, "status": f"失败: {str(e)}", "success": False})
    
    return results

def batch_replace_text(file_paths, old_text, new_text, use_regex=False):
    """
    批量替换文件名中的文本
    
    Args:
        file_paths: 文件路径列表
        old_text: 要替换的文本
        new_text: 新文本
        use_regex: 是否使用正则表达式
    
    Returns:
        list: 重命名结果列表
    """
    if not file_paths:
        raise ValueError("未选择任何文件。")
    
    if not old_text:
        raise ValueError("要替换的文本不能为空。")
    
    results = []
    
    for file_path in file_paths:
        if not os.path.exists(file_path):
            results.append({"original": file_path, "new": file_path, "status": "文件不存在", "success": False})
            continue
        
        dir_path = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        extension = os.path.splitext(filename)[1]
        name_only = os.path.splitext(filename)[0]
        
        # 执行替换
        if use_regex:
            try:
                new_name = re.sub(old_text, new_text, name_only)
            except re.error as e:
                results.append({"original": file_path, "new": file_path, "status": f"正则表达式错误: {str(e)}", "success": False})
                continue
        else:
            new_name = name_only.replace(old_text, new_text)
        
        new_path = os.path.join(dir_path, new_name + extension)
        
        # 如果文件名没有变化，跳过
        if new_path == file_path:
            results.append({"original": file_path, "new": new_path, "status": "无变化", "success": True})
            continue
        
        if os.path.exists(new_path):
            results.append({"original": file_path, "new": new_path, "status": "目标文件已存在", "success": False})
            continue
        
        try:
            os.rename(file_path, new_path)
            results.append({"original": file_path, "new": new_path, "status": "成功", "success": True})
        except Exception as e:
            results.append({"original": file_path, "new": new_path, "status": f"失败: {str(e)}", "success": False})
    
    return results

def batch_add_prefix_suffix(file_paths, prefix="", suffix="", position="both"):
    """
    批量添加前缀或后缀
    
    Args:
        file_paths: 文件路径列表
        prefix: 前缀
        suffix: 后缀
        position: "prefix"只加前缀, "suffix"只加后缀, "both"前后都加
    
    Returns:
        list: 重命名结果列表
    """
    if not file_paths:
        raise ValueError("未选择任何文件。")
    
    if not prefix and not suffix:
        raise ValueError("前缀和后缀不能同时为空。")
    
    results = []
    
    for file_path in file_paths:
        if not os.path.exists(file_path):
            results.append({"original": file_path, "new": file_path, "status": "文件不存在", "success": False})
            continue
        
        dir_path = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        extension = os.path.splitext(filename)[1]
        name_only = os.path.splitext(filename)[0]
        
        # 构建新文件名
        if position == "prefix":
            new_name = prefix + name_only
        elif position == "suffix":
            new_name = name_only + suffix
        elif position == "both":
            new_name = prefix + name_only + suffix
        else:
            results.append({"original": file_path, "new": file_path, "status": "无效的位置参数", "success": False})
            continue
        
        new_path = os.path.join(dir_path, new_name + extension)
        
        if os.path.exists(new_path) and new_path != file_path:
            results.append({"original": file_path, "new": new_path, "status": "目标文件已存在", "success": False})
            continue
        
        try:
            os.rename(file_path, new_path)
            results.append({"original": file_path, "new": new_path, "status": "成功", "success": True})
        except Exception as e:
            results.append({"original": file_path, "new": new_path, "status": f"失败: {str(e)}", "success": False})
    
    return results
import os
import re

# --- 配置 ---
tex_filename = "image_compilation.tex" # 你想生成的 .tex 文件名
image_directory = "." # "." 表示当前目录

# --- 1. LaTeX 文档头部 ---
# 我们使用 ctex 宏包并指定 [LUA] 选项，
# 这样它就能完美处理中文文件名和中文图表说明
preamble = r"""
\documentclass[a4paper, 11pt]{article}

% 核心：使用 ctex 和 LUA 选项，必须用 LuaLaTeX 编译
\usepackage[LUA]{ctex}

% 设置页面边距
\usepackage[a4paper, margin=2.5cm]{geometry}

% 插入图片的核心宏包
\usepackage{graphicx}

% 更好的图表说明格式
\usepackage{caption}
\captionsetup{labelsep=space, justification=centering, font=small}

\begin{document}

% 自动在开头生成一个所有图片的目录，方便索引
\listoffigures
\newpage

"""

# --- 2. LaTeX 文档尾部 ---
postamble = r"""
\end{document}
"""

# --- 3. 核心：生成 .tex 文件 ---
try:
    # 必须指定 encoding="utf-8" 来正确读写中文文件名
    with open(tex_filename, "w", encoding="utf-8") as f:
        f.write(preamble)
        
        print(f"正在生成 {tex_filename}...")
        
        # 获取当前目录下所有的 .png 文件
        files = [file for file in os.listdir(image_directory) if file.lower().endswith(".png")]
        
        # 推荐按文件名排序，保证顺序
        files.sort() 
        
        figure_counter = 0
        for filename in files:
            # 1. 创建图表说明 (caption)
            # 去掉 .png 后缀
            caption_text = os.path.splitext(filename)[0]
            
            # 在 LaTeX 中，_ $ & % # 是特殊字符，必须转义
            # 这里我们主要处理最常见的下划线 '_'
            caption_text_latex = caption_text.replace("_", r"\_")
            caption_text_latex = caption_text_latex.replace("&", r"\&")
            caption_text_latex = caption_text_latex.replace("%", r"\%")

            # 2. 创建图表标签 (label)，用于交叉引用
            # 标签不能有中文或特殊字符，我们简单用数字
            figure_counter += 1
            label_text = f"fig:image-{figure_counter}"
            
            # 3. 写入每个图片的 LaTeX 代码
            figure_code = fr"""
% --- 图片 {figure_counter}: {filename} ---
\begin{figure}[htbp!]
    \centering
    
    % 使用 [width=0.95\textwidth, keepaspectratio]
    % 确保图片宽度最大为页面95%，并保持长宽比，防止溢出
    \includegraphics[width=0.95\textwidth, keepaspectratio]{{{filename}}}
    
    % 自动使用文件名作为图表说明
    \caption{{{caption_text_latex}}}
    
    % 自动生成标签
    \label{{{label_text}}}
\end{figure}

% 每个图片占一页或几页，然后强制换页，使参考文档更清晰
\clearpage 
"""
            f.write(figure_code)
            print(f"  [+] 已添加: {filename}")

        f.write(postamble)
        print("\n" + "="*30)
        print(f"成功！总共添加了 {figure_counter} 张图片。")
        print(f"文件已保存为: {tex_filename}")
        print(f"下一步：请在 TeXstudio 中打开 {tex_filename} 并使用 LuaLaTeX 编译。")
        print("="*30)

except Exception as e:
    print(f"发生错误: {e}")
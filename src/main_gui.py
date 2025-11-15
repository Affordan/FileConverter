import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time  # 导入 time 库，用于限制预览帧率

# 导入 PIL (Pillow) 和 ImageTk (用于在 Tkinter 中显示图像)
try:
    from PIL import Image, ImageTk, ImageFont
except ImportError:
    print("错误：未找到 Pillow 库。请运行 'pip install Pillow'")
    exit(1)

# 导入 cv2 (OpenCV)
try:
    import cv2
except ImportError:
    print("错误：未找到 OpenCV 库。请运行 'pip install opencv-python'")
    exit(1)

# 导入我们的功能模块
try:
    from modules import pptx_module, word_module, image_module, video_fingerprint, video_fingerprint_enhanced, pdf_tools, audio_module, batch_rename, text_module, creative_tools, image_effects, file_analyzer
    from utils.com_interface import OfficeApp
    from gui_callbacks import setup_callbacks
except ImportError:
    print("错误：无法导入 'modules'、'utils' 或 'gui_callbacks'。")
    print("请确保 main_gui.py 位于 'src' 文件夹中，并且 'src' 包含 'modules'、'utils' 和 'gui_callbacks' 文件。")
    exit(1)


class ConvertToolsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ConvertTools v1.0")
        self.geometry("800x600")
        self.minsize(700, 500) 

        # 用于防止图像被垃圾回收
        self._preview_photo = None 
        # 用于限制预览更新频率
        self._last_preview_update = 0 
        
        # 设置回调函数（必须在创建标签页之前）
        setup_callbacks(self)
        self.create_widgets()

    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self, padding="5")
        main_frame.pack(fill='both', expand=True)
        
        # 创建标签页
        self.notebook = ttk.Notebook(main_frame)
        
        # 1. Office 转换标签页
        self.office_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.office_tab, text='Office 转 PDF')
        self.create_office_tab()
        
        # 2. 图像转换标签页
        self.image_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.image_tab, text='图像转 PDF')
        self.create_image_tab()
        
        # 3. 电影指纹标签页
        self.video_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.video_tab, text='电影指纹')
        self.create_video_tab()
        
        # 4. PDF工具标签页
        self.pdf_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.pdf_tab, text='PDF工具')
        self.create_pdf_tab()
        
        # 5. 音频转换标签页
        self.audio_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.audio_tab, text='音频转换')
        self.create_audio_tab()
        
        # 6. 批量重命名标签页
        self.rename_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.rename_tab, text='批量重命名')
        self.create_rename_tab()
        
        # 7. 文本处理标签页
        self.text_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.text_tab, text='文本处理')
        self.create_text_tab()
        
        # 8. 增强视频指纹标签页
        self.enhanced_video_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.enhanced_video_tab, text='视频指纹+')
        self.create_enhanced_video_tab()
        
        # 9. 创意工具标签页
        self.creative_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.creative_tab, text='创意工具')
        self.create_creative_tab()
        
        # 10. 图像效果标签页
        self.effects_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.effects_tab, text='图像效果')
        self.create_effects_tab()
        
        # 11. 文件分析标签页
        self.analyzer_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.analyzer_tab, text='文件分析')
        self.create_analyzer_tab()
        
        self.notebook.pack(expand=True, fill='both', padx=5, pady=5)
        
    # --- 1. Office 标签页 ---
    def create_office_tab(self):
        frame = self.office_tab
        
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill='x')
        ttk.Label(top_frame, text="支持 .docx, .doc, .pptx, .ppt 批量转换为 PDF。").pack(pady=5, anchor='w')

        # 文件列表框和滚动条
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill='both', expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.office_files_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, height=15, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.office_files_listbox.yview)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.office_files_listbox.pack(side=tk.LEFT, fill='both', expand=True)

        # 按钮区域
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="添加文件", command=self.add_office_files).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="清空列表", command=lambda: self.office_files_listbox.delete(0, tk.END)).pack(side='left', padx=5)
        
        self.office_convert_btn = ttk.Button(btn_frame, text="开始转换", command=self.start_office_conversion)
        self.office_convert_btn.pack(side='right', padx=5)
        
        # 状态栏
        status_frame = ttk.Frame(frame)
        status_frame.pack(fill='x', pady=(10, 0))
        self.office_progress = ttk.Progressbar(status_frame, orient='horizontal', mode='determinate')
        self.office_progress.pack(fill='x')
        self.office_status = ttk.Label(status_frame, text="就绪...")
        self.office_status.pack(anchor='w', pady=(5, 0))

    def add_office_files(self):
        files = filedialog.askopenfilenames(
            title="选择 Office 文件",
            filetypes=[("Office 文件", ".docx .doc .pptx .ppt"), ("所有文件", "*.*")]
        )
        for f in files:
            self.office_files_listbox.insert(tk.END, os.path.normpath(f))

    def start_office_conversion(self):
        files_to_convert = self.office_files_listbox.get(0, tk.END)
        if not files_to_convert:
            messagebox.showwarning("提示", "请先添加文件。")
            return

        output_dir = filedialog.askdirectory(title="选择 PDF 输出文件夹")
        if not output_dir:
            return
        
        self.office_convert_btn.config(state="disabled")
        self.office_status.config(text="正在启动 Office...")
            
        threading.Thread(
            target=self.run_office_conversion, 
            args=(files_to_convert, output_dir),
            daemon=True
        ).start()

    def run_office_conversion(self, files, output_dir):
        word_app_instance = None
        ppt_app_instance = None
        word_app = None
        ppt_app = None
        
        try:
            need_word = any(f.lower().endswith(('.doc', '.docx')) for f in files)
            need_ppt = any(f.lower().endswith(('.ppt', '.pptx')) for f in files)

            if need_word:
                self.office_status.config(text="正在启动 Word...")
                word_app_instance = OfficeApp("Word.Application")
                word_app = word_app_instance.get_app()
            if need_ppt:
                self.office_status.config(text="正在启动 PowerPoint...")
                ppt_app_instance = OfficeApp("Powerpoint.Application")
                ppt_app = ppt_app_instance.get_app()

            total = len(files)
            self.office_progress['maximum'] = total
            success_count = 0
            
            for i, in_path in enumerate(files):
                filename = os.path.basename(in_path)
                base_name = os.path.splitext(filename)[0]
                out_path = os.path.join(output_dir, f"{base_name}.pdf")
                
                self.office_status.config(text=f"[{i+1}/{total}] 正在转换: {filename}...")
                
                try:
                    ext = os.path.splitext(filename)[1].lower()
                    if ext in ['.docx', '.doc']:
                        if not word_app: raise Exception("Word 未启动或启动失败")
                        word_module.convert_doc_to_pdf(word_app, in_path, out_path)
                    elif ext in ['.pptx', '.ppt']:
                        if not ppt_app: raise Exception("PowerPoint 未启动或启动失败")
                        pptx_module.convert_ppt_to_pdf(ppt_app, in_path, out_path)
                    
                    self.office_progress['value'] = i + 1
                    success_count += 1
                except Exception as e:
                    print(f"文件 {filename} 转换失败: {e}")
                    self.office_status.config(text=f"文件 {filename} 失败，已跳过...")
            
            self.office_status.config(text=f"批量任务完成！成功 {success_count}/{total} 个。")
            messagebox.showinfo("完成", f"批量任务完成！成功 {success_count}/{total} 个。")

        except Exception as e:
            self.office_status.config(text=f"严重错误: {e}")
            messagebox.showerror("转换失败", f"无法启动 Office 或发生严重错误: {e}")
        finally:
            self.office_status.config(text="正在关闭 Office...")
            if word_app_instance:
                word_app_instance.quit()
            if ppt_app_instance:
                ppt_app_instance.quit()
            
            self.office_progress['value'] = 0
            self.office_convert_btn.config(state="normal")
            self.office_status.config(text="就绪...")

    # --- 2. 图像 标签页 ---
    def create_image_tab(self):
        frame = self.image_tab
        ttk.Label(frame, text="添加图像文件，使用按钮调整顺序 (最终 PDF 页面顺序)。").pack(pady=5, anchor='w')
        
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill='both', expand=True)

        list_frame = ttk.Frame(content_frame)
        list_frame.pack(fill='both', expand=True, side='left', pady=5)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.image_listbox = tk.Listbox(list_frame, selectmode=tk.SINGLE, height=15, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.image_listbox.yview)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.image_listbox.pack(side=tk.LEFT, fill='both', expand=True)
        
        btn_frame = ttk.Frame(content_frame)
        btn_frame.pack(side='left', fill='y', padx=(10, 0), pady=5)
        
        ttk.Button(btn_frame, text="添加图像", command=self.add_images).pack(pady=2, fill='x')
        ttk.Button(btn_frame, text="移除选中", command=self.remove_image).pack(pady=2, fill='x')
        ttk.Separator(btn_frame, orient='horizontal').pack(pady=10, fill='x')
        ttk.Button(btn_frame, text="上移", command=lambda: self.move_image(-1)).pack(pady=2, fill='x')
        ttk.Button(btn_frame, text="下移", command=lambda: self.move_image(1)).pack(pady=2, fill='x')
        ttk.Separator(btn_frame, orient='horizontal').pack(pady=10, fill='x')
        ttk.Button(btn_frame, text="清空列表", command=lambda: self.image_listbox.delete(0, tk.END)).pack(pady=2, fill='x')
        
        self.image_convert_btn = ttk.Button(frame, text="合并为 PDF...", command=self.start_image_conversion)
        self.image_convert_btn.pack(pady=(10, 0), anchor='e')

    def add_images(self):
        files = filedialog.askopenfilenames(
            title="选择图像文件",
            filetypes=[("图像文件", ".jpg .jpeg .png .bmp .tiff"), ("所有文件", "*.*")]
        )
        for f in files:
            self.image_listbox.insert(tk.END, os.path.normpath(f))
            
    def remove_image(self):
        try:
            self.image_listbox.delete(self.image_listbox.curselection())
        except tk.TclError:
            pass
            
    def move_image(self, direction):
        try:
            idx_tuple = self.image_listbox.curselection()
            if not idx_tuple: return
            idx = idx_tuple[0]
            
            if (direction == -1 and idx == 0) or \
               (direction == 1 and idx == self.image_listbox.size() - 1):
                return
            
            item = self.image_listbox.get(idx)
            self.image_listbox.delete(idx)
            self.image_listbox.insert(idx + direction, item)
            
            self.image_listbox.selection_clear(0, tk.END)
            self.image_listbox.selection_set(idx + direction)
            self.image_listbox.activate(idx + direction)
            
        except (tk.TclError, IndexError):
            pass

    def start_image_conversion(self):
        image_paths = self.image_listbox.get(0, tk.END)
        if not image_paths:
            messagebox.showwarning("提示", "请先添加图像。")
            return
            
        output_path = filedialog.asksaveasfilename(
            title="保存为 PDF",
            defaultextension=".pdf",
            filetypes=[("PDF 文件", "*.pdf")]
        )
        if not output_path:
            return
            
        self.image_convert_btn.config(state="disabled")
        try:
            image_module.convert_images_to_pdf(image_paths, output_path)
            messagebox.showinfo("成功", f"PDF 已成功保存至: {output_path}")
        except Exception as e:
            messagebox.showerror("失败", f"图像转换失败: {e}")
        finally:
            self.image_convert_btn.config(state="normal")

    # --- 3. 电影指纹 标签页 (已修改) ---
    def create_video_tab(self):
        frame = self.video_tab
        
        # 将主框架分为顶部（设置）和底部（预览+状态）
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill='x', side='top')
        
        bottom_frame = ttk.Frame(frame)
        bottom_frame.pack(fill='both', expand=True, side='bottom', pady=(10, 0))

        # --- 顶部设置 ---
        in_frame = ttk.Frame(top_frame)
        in_frame.pack(fill='x', pady=(10, 5))
        ttk.Label(in_frame, text="视频文件:", width=10).pack(side='left', anchor='w')
        self.video_in_entry = ttk.Entry(in_frame)
        self.video_in_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(in_frame, text="选择...", command=self.select_video_in).pack(side='left')
        
        out_frame = ttk.Frame(top_frame)
        out_frame.pack(fill='x', pady=5)
        ttk.Label(out_frame, text="输出图像:", width=10).pack(side='left', anchor='w')
        self.video_out_entry = ttk.Entry(out_frame)
        self.video_out_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(out_frame, text="保存为...", command=self.select_video_out).pack(side='left')
        
        sample_frame = ttk.Frame(top_frame)
        sample_frame.pack(fill='x', pady=5)
        ttk.Label(sample_frame, text="采样率 (Hz):", width=10).pack(side='left', anchor='w')
        self.video_sample_rate = ttk.Entry(sample_frame, width=10)
        self.video_sample_rate.insert(0, "1.0")
        self.video_sample_rate.pack(side='left', padx=5)
        ttk.Label(sample_frame, text="(例如 1.0)").pack(side='left', anchor='w')

        self.video_convert_btn = ttk.Button(top_frame, text="开始生成指纹", command=self.start_video_task)
        self.video_convert_btn.pack(pady=10)
        
        # --- 底部 预览 + 状态 ---
        
        # 【布局修正】1. 状态栏 (Pack this to the bottom FIRST)
        status_frame = ttk.Frame(bottom_frame)
        status_frame.pack(fill='x', pady=(10, 0), side='bottom')
        self.video_progress = ttk.Progressbar(status_frame, orient='horizontal', mode='determinate')
        self.video_progress.pack(fill='x')
        self.video_status = ttk.Label(status_frame, text="就绪...")
        self.video_status.pack(anchor='w', pady=(5, 0))

        # 【布局修正】2. 视频预览标签 (Pack this second to fill remaining space)
        # 使用一个 Label 作为预览窗口，设置一个黑色背景
        self.video_preview_label = tk.Label(bottom_frame, bg="black", text="实时预览", fg="grey")
        # 我们希望它填充空白区域
        self.video_preview_label.pack(fill='both', expand=True)

    def select_video_in(self):
        f = filedialog.askopenfilename(
            title="选择视频文件", 
            filetypes=[("视频文件", ".mp4 .mkv .avi .mov .webm"), ("所有文件", "*.*")]
        )
        if f:
            self.video_in_entry.delete(0, tk.END)
            self.video_in_entry.insert(0, os.path.normpath(f))
            
    def select_video_out(self):
        f = filedialog.asksaveasfilename(
            title="保存指纹图像", 
            filetypes=[("PNG 图像", "*.png"), ("JPG 图像", "*.jpg")], 
            defaultextension=".png"
        )
        if f:
            self.video_out_entry.delete(0, tk.END)
            self.video_out_entry.insert(0, os.path.normpath(f))
            
    def start_video_task(self):
        in_path = self.video_in_entry.get()
        out_path = self.video_out_entry.get()
        try:
            rate = float(self.video_sample_rate.get())
            if rate <= 0: raise ValueError("采样率必须大于 0")
        except ValueError as e:
            messagebox.showerror("错误", f"采样率无效: {e}。请输入一个正数 (如 1.0)。")
            return
            
        if not in_path or not out_path:
            messagebox.showwarning("提示", "请选择输入视频文件和输出图像路径。")
            return
            
        if not os.path.exists(in_path):
            messagebox.showerror("错误", f"输入文件不存在: {in_path}")
            return
            
        self.video_convert_btn.config(state="disabled", text="正在生成...")
        self.video_progress['value'] = 0
        
        # 重置预览窗口和状态
        self.video_status.config(text="正在启动...") # <-- 新增
        self.video_preview_label.config(image="", text="正在启动...")
        self._preview_photo = None # 清除旧照片
        
        threading.Thread(
            target=self.run_video_conversion, 
            args=(in_path, out_path, rate),
            daemon=True
        ).start()

    def run_video_conversion(self, in_path, out_path, rate):
        try:
            video_fingerprint.generate_fingerprint(
                in_path, 
                out_path, 
                rate,
                progress_callback=self.update_video_progress
            )
            self.video_status.config(text="生成成功！")
            messagebox.showinfo("成功", f"电影指纹已保存: {out_path}")
        except Exception as e:
            print(f"电影指纹生成失败: {e}")
            self.video_status.config(text=f"生成失败: {e}")
            messagebox.showerror("失败", f"生成失败: {e}")
        finally:
            self.video_convert_btn.config(state="normal", text="开始生成指纹")
            self.video_progress['value'] = 0
            # 任务结束，清空预览
            self.video_preview_label.config(image="", text="实时预览")
            self._preview_photo = None
            if "e" not in locals(): # 如果没有发生异常
                self.video_status.config(text="就绪...") # 重置状态

    # (新增) 真正的 GUI 更新函数 (运行在主线程)
    def _update_preview_image_on_main_thread(self, frame):
        """在主线程中安全地更新预览图像"""
        try:
            # 1. BGR (OpenCV) -> RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 2. 转为 PIL Image
            img = Image.fromarray(frame_rgb)
            
            # 3. 缩放图像以适应预览窗口
            preview_width = self.video_preview_label.winfo_width()
            preview_height = self.video_preview_label.winfo_height()
            
            if preview_width < 50 or preview_height < 50: 
                # 窗口可能被最小化或刚初始化，给一个默认值
                preview_width = 480
                preview_height = 270

            # 按比例缩放 (letterbox)
            img.thumbnail((preview_width, preview_height), Image.Resampling.LANCZOS) # <-- 【LANCZOS 修正】
            
            # 4. 转为 Tkinter PhotoImage
            self._preview_photo = ImageTk.PhotoImage(image=img)
            
            # 5. 更新 Label
            self.video_preview_label.config(image=self._preview_photo, text="")
        except Exception as e:
            print(f"更新预览失败: {e}") # 避免预览失败导致主程序崩溃

    # 进度条回调 (运行在工作线程)
    def update_video_progress(self, current, total, frame=None):
        """
        这个回调在工作线程中被调用，
        它负责更新进度条(线程安全)并调度预览(线程安全)
        """
        if total > 0:
            percent = (current / total) * 100
            self.video_progress['value'] = percent
            
            # 增加百分比显示
            status_text = f"处理中: {current} / {total} 采样... ({percent:.1f}%)"
            self.video_status.config(text=status_text)
        else:
            self.video_status.config(text=f"正在处理第 {current} 个采样...")

        # 处理实时预览，限制更新频率为 10 FPS
        if frame is not None:
            now = time.time()
            # 每 0.1 秒 (10 FPS) 才调度一次 GUI 更新
            if (now - self._last_preview_update) > 0.1:
                self._last_preview_update = now
                # 'after' 会在主线程中调用 _update_preview_image_on_main_thread
                self.after(0, self._update_preview_image_on_main_thread, frame)

    # --- 4. PDF工具标签页 ---
    def create_pdf_tab(self):
        frame = self.pdf_tab
        
        # 创建子标签页
        pdf_notebook = ttk.Notebook(frame)
        
        # PDF合并子标签页
        merge_frame = ttk.Frame(pdf_notebook, padding="10")
        pdf_notebook.add(merge_frame, text='PDF合并')
        
        ttk.Label(merge_frame, text="选择要合并的PDF文件:").pack(anchor='w', pady=5)
        
        list_frame = ttk.Frame(merge_frame)
        list_frame.pack(fill='both', expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.pdf_merge_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, height=10, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.pdf_merge_listbox.yview)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.pdf_merge_listbox.pack(side=tk.LEFT, fill='both', expand=True)
        
        btn_frame = ttk.Frame(merge_frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="添加PDF", command=self.add_pdf_merge_files).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="清空列表", command=lambda: self.pdf_merge_listbox.delete(0, tk.END)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="上移", command=lambda: self.move_pdf_item(-1)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="下移", command=lambda: self.move_pdf_item(1)).pack(side='left', padx=5)
        
        ttk.Button(btn_frame, text="选择输出路径", command=self.select_pdf_merge_output).pack(side='right', padx=5)
        
        self.pdf_merge_btn = ttk.Button(btn_frame, text="开始合并", command=self.start_pdf_merge)
        self.pdf_merge_btn.pack(side='right', padx=5)
        
        self.pdf_merge_status = ttk.Label(merge_frame, text="就绪...")
        self.pdf_merge_status.pack(anchor='w', pady=(10, 0))
        
        # PDF分割子标签页
        split_frame = ttk.Frame(pdf_notebook, padding="10")
        pdf_notebook.add(split_frame, text='PDF分割')
        
        ttk.Label(split_frame, text="选择要分割的PDF文件:").pack(anchor='w', pady=5)
        
        input_frame = ttk.Frame(split_frame)
        input_frame.pack(fill='x', pady=5)
        ttk.Label(input_frame, text="输入文件:").pack(side='left')
        self.pdf_split_entry = ttk.Entry(input_frame)
        self.pdf_split_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(input_frame, text="选择...", command=self.select_pdf_split_input).pack(side='left')
        
        output_frame = ttk.Frame(split_frame)
        output_frame.pack(fill='x', pady=5)
        ttk.Label(output_frame, text="输出目录:").pack(side='left')
        self.pdf_split_output_entry = ttk.Entry(output_frame)
        self.pdf_split_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(output_frame, text="选择...", command=self.select_pdf_split_output).pack(side='left')
        
        split_options_frame = ttk.Frame(split_frame)
        split_options_frame.pack(fill='x', pady=5)
        ttk.Label(split_options_frame, text="分割方式:").pack(side='left')
        self.pdf_split_type = ttk.Combobox(split_options_frame, values=["按页数分割", "按章节分割"], state="readonly", width=15)
        self.pdf_split_type.set("按页数分割")
        self.pdf_split_type.pack(side='left', padx=5)
        
        ttk.Label(split_options_frame, text="分割值:").pack(side='left', padx=(10, 0))
        self.pdf_split_value = ttk.Entry(split_options_frame, width=10)
        self.pdf_split_value.insert(0, "10")
        self.pdf_split_value.pack(side='left', padx=5)
        
        self.pdf_split_btn = ttk.Button(split_frame, text="开始分割", command=self.start_pdf_split)
        self.pdf_split_btn.pack(pady=10)
        
        self.pdf_split_status = ttk.Label(split_frame, text="就绪...")
        self.pdf_split_status.pack(anchor='w', pady=(10, 0))
        
        # PDF加密解密子标签页
        crypto_frame = ttk.Frame(pdf_notebook, padding="10")
        pdf_notebook.add(crypto_frame, text='PDF加密/解密')
        
        ttk.Label(crypto_frame, text="选择PDF文件:").pack(anchor='w', pady=5)
        
        crypto_input_frame = ttk.Frame(crypto_frame)
        crypto_input_frame.pack(fill='x', pady=5)
        ttk.Label(crypto_input_frame, text="输入文件:").pack(side='left')
        self.pdf_crypto_input_entry = ttk.Entry(crypto_input_frame)
        self.pdf_crypto_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(crypto_input_frame, text="选择...", command=self.select_pdf_crypto_input).pack(side='left')
        
        crypto_output_frame = ttk.Frame(crypto_frame)
        crypto_output_frame.pack(fill='x', pady=5)
        ttk.Label(crypto_output_frame, text="输出文件:").pack(side='left')
        self.pdf_crypto_output_entry = ttk.Entry(crypto_output_frame)
        self.pdf_crypto_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(crypto_output_frame, text="保存为...", command=self.select_pdf_crypto_output).pack(side='left')
        
        crypto_password_frame = ttk.Frame(crypto_frame)
        crypto_password_frame.pack(fill='x', pady=5)
        ttk.Label(crypto_password_frame, text="密码:").pack(side='left')
        self.pdf_crypto_password_entry = ttk.Entry(crypto_password_frame, show="*")
        self.pdf_crypto_password_entry.pack(side='left', fill='x', expand=True, padx=5)
        
        crypto_btn_frame = ttk.Frame(crypto_frame)
        crypto_btn_frame.pack(fill='x', pady=10)
        self.pdf_encrypt_btn = ttk.Button(crypto_btn_frame, text="加密PDF", command=self.start_pdf_encrypt)
        self.pdf_encrypt_btn.pack(side='left', padx=5)
        self.pdf_decrypt_btn = ttk.Button(crypto_btn_frame, text="解密PDF", command=self.start_pdf_decrypt)
        self.pdf_decrypt_btn.pack(side='left', padx=5)
        
        self.pdf_crypto_status = ttk.Label(crypto_frame, text="就绪...")
        self.pdf_crypto_status.pack(anchor='w', pady=(10, 0))
        
        pdf_notebook.pack(expand=True, fill='both')

    # --- 5. 音频转换标签页 ---
    def create_audio_tab(self):
        frame = self.audio_tab
        
        # 创建子标签页
        audio_notebook = ttk.Notebook(frame)
        
        # 音频格式转换子标签页
        convert_frame = ttk.Frame(audio_notebook, padding="10")
        audio_notebook.add(convert_frame, text='格式转换')
        
        ttk.Label(convert_frame, text="选择音频文件:").pack(anchor='w', pady=5)
        
        audio_convert_input_frame = ttk.Frame(convert_frame)
        audio_convert_input_frame.pack(fill='x', pady=5)
        ttk.Label(audio_convert_input_frame, text="输入文件:").pack(side='left')
        self.audio_convert_input_entry = ttk.Entry(audio_convert_input_frame)
        self.audio_convert_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(audio_convert_input_frame, text="选择...", command=self.select_audio_convert_input).pack(side='left')
        
        audio_convert_output_frame = ttk.Frame(convert_frame)
        audio_convert_output_frame.pack(fill='x', pady=5)
        ttk.Label(audio_convert_output_frame, text="输出文件:").pack(side='left')
        self.audio_convert_output_entry = ttk.Entry(audio_convert_output_frame)
        self.audio_convert_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(audio_convert_output_frame, text="保存为...", command=self.select_audio_convert_output).pack(side='left')
        
        audio_convert_options_frame = ttk.Frame(convert_frame)
        audio_convert_options_frame.pack(fill='x', pady=5)
        ttk.Label(audio_convert_options_frame, text="输出格式:").pack(side='left')
        self.audio_convert_format = ttk.Combobox(audio_convert_options_frame, values=["mp3", "wav", "flac", "aac", "ogg"], state="readonly", width=15)
        self.audio_convert_format.set("mp3")
        self.audio_convert_format.pack(side='left', padx=5)
        
        ttk.Label(audio_convert_options_frame, text="比特率:").pack(side='left', padx=(10, 0))
        self.audio_convert_bitrate = ttk.Combobox(audio_convert_options_frame, values=["128k", "192k", "256k", "320k"], state="readonly", width=10)
        self.audio_convert_bitrate.set("192k")
        self.audio_convert_bitrate.pack(side='left', padx=5)
        
        self.audio_convert_btn = ttk.Button(convert_frame, text="开始转换", command=self.start_audio_convert)
        self.audio_convert_btn.pack(pady=10)
        
        self.audio_convert_status = ttk.Label(convert_frame, text="就绪...")
        self.audio_convert_status.pack(anchor='w', pady=(10, 0))
        
        # 音频提取子标签页
        extract_frame = ttk.Frame(audio_notebook, padding="10")
        audio_notebook.add(extract_frame, text='从视频提取音频')
        
        ttk.Label(extract_frame, text="选择视频文件:").pack(anchor='w', pady=5)
        
        audio_extract_input_frame = ttk.Frame(extract_frame)
        audio_extract_input_frame.pack(fill='x', pady=5)
        ttk.Label(audio_extract_input_frame, text="视频文件:").pack(side='left')
        self.audio_extract_input_entry = ttk.Entry(audio_extract_input_frame)
        self.audio_extract_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(audio_extract_input_frame, text="选择...", command=self.select_audio_extract_input).pack(side='left')
        
        audio_extract_output_frame = ttk.Frame(extract_frame)
        audio_extract_output_frame.pack(fill='x', pady=5)
        ttk.Label(audio_extract_output_frame, text="输出音频:").pack(side='left')
        self.audio_extract_output_entry = ttk.Entry(audio_extract_output_frame)
        self.audio_extract_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(audio_extract_output_frame, text="保存为...", command=self.select_audio_extract_output).pack(side='left')
        
        audio_extract_options_frame = ttk.Frame(extract_frame)
        audio_extract_options_frame.pack(fill='x', pady=5)
        ttk.Label(audio_extract_options_frame, text="输出格式:").pack(side='left')
        self.audio_extract_format = ttk.Combobox(audio_extract_options_frame, values=["mp3", "wav", "aac"], state="readonly", width=15)
        self.audio_extract_format.set("mp3")
        self.audio_extract_format.pack(side='left', padx=5)
        
        self.audio_extract_btn = ttk.Button(extract_frame, text="开始提取", command=self.start_audio_extract)
        self.audio_extract_btn.pack(pady=10)
        
        self.audio_extract_status = ttk.Label(extract_frame, text="就绪...")
        self.audio_extract_status.pack(anchor='w', pady=(10, 0))
        
        audio_notebook.pack(expand=True, fill='both')

    # --- 6. 批量重命名标签页 ---
    def create_rename_tab(self):
        frame = self.rename_tab
        
        ttk.Label(frame, text="选择要重命名的文件:").pack(anchor='w', pady=5)
        
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill='both', expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.rename_files_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, height=10, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.rename_files_listbox.yview)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.rename_files_listbox.pack(side=tk.LEFT, fill='both', expand=True)
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="添加文件", command=self.add_rename_files).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="清空列表", command=lambda: self.rename_files_listbox.delete(0, tk.END)).pack(side='left', padx=5)
        
        # 重命名选项
        options_frame = ttk.LabelFrame(frame, text="重命名选项", padding="10")
        options_frame.pack(fill='x', pady=10)
        
        pattern_frame = ttk.Frame(options_frame)
        pattern_frame.pack(fill='x', pady=5)
        ttk.Label(pattern_frame, text="命名模式:").pack(side='left')
        self.rename_pattern_entry = ttk.Entry(pattern_frame)
        self.rename_pattern_entry.pack(side='left', fill='x', expand=True, padx=5)
        self.rename_pattern_entry.insert(0, "文件_{n}")
        ttk.Label(pattern_frame, text="(使用{n}为序号,{name}为原名,{date}为日期)").pack(side='left', padx=5)
        
        start_num_frame = ttk.Frame(options_frame)
        start_num_frame.pack(fill='x', pady=5)
        ttk.Label(start_num_frame, text="起始序号:").pack(side='left')
        self.rename_start_num = ttk.Entry(start_num_frame, width=10)
        self.rename_start_num.insert(0, "1")
        self.rename_start_num.pack(side='left', padx=5)
        
        # 操作按钮
        action_frame = ttk.Frame(frame)
        action_frame.pack(fill='x', pady=10)
        ttk.Button(action_frame, text="预览重命名", command=self.preview_rename).pack(side='left', padx=5)
        self.rename_btn = ttk.Button(action_frame, text="执行重命名", command=self.start_batch_rename)
        self.rename_btn.pack(side='left', padx=5)
        
        self.rename_status = ttk.Label(frame, text="就绪...")
        self.rename_status.pack(anchor='w', pady=(10, 0))

    # --- 7. 文本处理标签页 ---
    def create_text_tab(self):
        frame = self.text_tab
        
        # 创建子标签页
        text_notebook = ttk.Notebook(frame)
        
        # 编码转换子标签页
        encoding_frame = ttk.Frame(text_notebook, padding="10")
        text_notebook.add(encoding_frame, text='编码转换')
        
        ttk.Label(encoding_frame, text="选择文本文件:").pack(anchor='w', pady=5)
        
        text_encoding_input_frame = ttk.Frame(encoding_frame)
        text_encoding_input_frame.pack(fill='x', pady=5)
        ttk.Label(text_encoding_input_frame, text="输入文件:").pack(side='left')
        self.text_encoding_input_entry = ttk.Entry(text_encoding_input_frame)
        self.text_encoding_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(text_encoding_input_frame, text="选择...", command=self.select_text_encoding_input).pack(side='left')
        
        text_encoding_output_frame = ttk.Frame(encoding_frame)
        text_encoding_output_frame.pack(fill='x', pady=5)
        ttk.Label(text_encoding_output_frame, text="输出文件:").pack(side='left')
        self.text_encoding_output_entry = ttk.Entry(text_encoding_output_frame)
        self.text_encoding_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(text_encoding_output_frame, text="保存为...", command=self.select_text_encoding_output).pack(side='left')
        
        text_encoding_options_frame = ttk.Frame(encoding_frame)
        text_encoding_options_frame.pack(fill='x', pady=5)
        ttk.Label(text_encoding_options_frame, text="目标编码:").pack(side='left')
        self.text_encoding_target = ttk.Combobox(text_encoding_options_frame, values=["utf-8", "gbk", "gb2312", "big5"], state="readonly", width=15)
        self.text_encoding_target.set("utf-8")
        self.text_encoding_target.pack(side='left', padx=5)
        
        self.text_encoding_btn = ttk.Button(encoding_frame, text="开始转换", command=self.start_text_encoding)
        self.text_encoding_btn.pack(pady=10)
        
        self.text_encoding_status = ttk.Label(encoding_frame, text="就绪...")
        self.text_encoding_status.pack(anchor='w', pady=(10, 0))
        
        # 文本合并子标签页
        merge_frame = ttk.Frame(text_notebook, padding="10")
        text_notebook.add(merge_frame, text='文本合并')
        
        ttk.Label(merge_frame, text="选择要合并的文本文件:").pack(anchor='w', pady=5)
        
        text_merge_list_frame = ttk.Frame(merge_frame)
        text_merge_list_frame.pack(fill='both', expand=True, pady=5)
        
        text_merge_scrollbar = ttk.Scrollbar(text_merge_list_frame, orient=tk.VERTICAL)
        self.text_merge_listbox = tk.Listbox(text_merge_list_frame, selectmode=tk.EXTENDED, height=10, yscrollcommand=text_merge_scrollbar.set)
        text_merge_scrollbar.config(command=self.text_merge_listbox.yview)
        
        text_merge_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_merge_listbox.pack(side=tk.LEFT, fill='both', expand=True)
        
        text_merge_btn_frame = ttk.Frame(merge_frame)
        text_merge_btn_frame.pack(fill='x', pady=5)
        ttk.Button(text_merge_btn_frame, text="添加文件", command=self.add_text_merge_files).pack(side='left', padx=(0, 5))
        ttk.Button(text_merge_btn_frame, text="清空列表", command=lambda: self.text_merge_listbox.delete(0, tk.END)).pack(side='left', padx=5)
        
        text_merge_output_frame = ttk.Frame(merge_frame)
        text_merge_output_frame.pack(fill='x', pady=5)
        ttk.Label(text_merge_output_frame, text="输出文件:").pack(side='left')
        self.text_merge_output_entry = ttk.Entry(text_merge_output_frame)
        self.text_merge_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(text_merge_output_frame, text="保存为...", command=self.select_text_merge_output).pack(side='left')
        
        self.text_merge_btn = ttk.Button(merge_frame, text="开始合并", command=self.start_text_merge)
        self.text_merge_btn.pack(pady=10)
        
        self.text_merge_status = ttk.Label(merge_frame, text="就绪...")
        self.text_merge_status.pack(anchor='w', pady=(10, 0))
        
        text_notebook.pack(expand=True, fill='both')

    # --- 8. 增强视频指纹标签页 ---
    def create_enhanced_video_tab(self):
        frame = self.enhanced_video_tab
        
        ttk.Label(frame, text="增强版视频指纹生成器 - 支持多种指纹类型").pack(pady=5, anchor='w')
        
        # 输入输出设置
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill='x', pady=5)
        
        in_frame = ttk.Frame(top_frame)
        in_frame.pack(fill='x', pady=5)
        ttk.Label(in_frame, text="视频文件:", width=10).pack(side='left', anchor='w')
        self.enhanced_video_in_entry = ttk.Entry(in_frame)
        self.enhanced_video_in_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(in_frame, text="选择...", command=self.select_enhanced_video_in).pack(side='left')
        
        out_frame = ttk.Frame(top_frame)
        out_frame.pack(fill='x', pady=5)
        ttk.Label(out_frame, text="输出图像:", width=10).pack(side='left', anchor='w')
        self.enhanced_video_out_entry = ttk.Entry(out_frame)
        self.enhanced_video_out_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(out_frame, text="保存为...", command=self.select_enhanced_video_out).pack(side='left')
        
        # 指纹类型选择
        type_frame = ttk.Frame(top_frame)
        type_frame.pack(fill='x', pady=5)
        ttk.Label(type_frame, text="指纹类型:", width=10).pack(side='left', anchor='w')
        self.enhanced_video_type = ttk.Combobox(type_frame, values=[
            "时间轴指纹", "网格缩略图", "波形可视化", "颜色直方图", "运动模糊效果"
        ], state="readonly", width=20)
        self.enhanced_video_type.set("时间轴指纹")
        self.enhanced_video_type.pack(side='left', padx=5)
        
        # 采样率设置
        sample_frame = ttk.Frame(top_frame)
        sample_frame.pack(fill='x', pady=5)
        ttk.Label(sample_frame, text="采样率:", width=10).pack(side='left', anchor='w')
        self.enhanced_video_sample_rate = ttk.Entry(sample_frame, width=10)
        self.enhanced_video_sample_rate.insert(0, "1.0")
        self.enhanced_video_sample_rate.pack(side='left', padx=5)
        ttk.Label(sample_frame, text="(Hz)").pack(side='left', anchor='w')
        
        # 网格大小设置（仅网格缩略图类型）
        grid_frame = ttk.Frame(top_frame)
        grid_frame.pack(fill='x', pady=5)
        ttk.Label(grid_frame, text="网格大小:", width=10).pack(side='left', anchor='w')
        self.enhanced_video_grid_cols = ttk.Entry(grid_frame, width=5)
        self.enhanced_video_grid_cols.insert(0, "5")
        self.enhanced_video_grid_cols.pack(side='left', padx=2)
        ttk.Label(grid_frame, text="x").pack(side='left')
        self.enhanced_video_grid_rows = ttk.Entry(grid_frame, width=5)
        self.enhanced_video_grid_rows.insert(0, "5")
        self.enhanced_video_grid_rows.pack(side='left', padx=2)
        
        # 开始按钮
        self.enhanced_video_btn = ttk.Button(top_frame, text="生成指纹", command=self.start_enhanced_video_task)
        self.enhanced_video_btn.pack(pady=10)
        
        # 底部状态和预览
        bottom_frame = ttk.Frame(frame)
        bottom_frame.pack(fill='both', expand=True)
        
        # 状态栏
        status_frame = ttk.Frame(bottom_frame)
        status_frame.pack(fill='x', pady=(10, 0), side='bottom')
        self.enhanced_video_progress = ttk.Progressbar(status_frame, orient='horizontal', mode='determinate')
        self.enhanced_video_progress.pack(fill='x')
        self.enhanced_video_status = ttk.Label(status_frame, text="就绪...")
        self.enhanced_video_status.pack(anchor='w', pady=(5, 0))
        
        # 预览区域
        self.enhanced_video_preview_label = tk.Label(bottom_frame, bg="black", text="预览区域", fg="grey")
        self.enhanced_video_preview_label.pack(fill='both', expand=True)
    
    # --- 9. 创意工具标签页 ---
    def create_creative_tab(self):
        frame = self.creative_tab
        
        # 创建子标签页
        creative_notebook = ttk.Notebook(frame)
        
        # ASCII艺术子标签页
        ascii_frame = ttk.Frame(creative_notebook, padding="10")
        creative_notebook.add(ascii_frame, text='ASCII艺术')
        
        ttk.Label(ascii_frame, text="将图像转换为ASCII艺术文本").pack(anchor='w', pady=5)
        
        ascii_input_frame = ttk.Frame(ascii_frame)
        ascii_input_frame.pack(fill='x', pady=5)
        ttk.Label(ascii_input_frame, text="图像文件:").pack(side='left')
        self.ascii_input_entry = ttk.Entry(ascii_input_frame)
        self.ascii_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(ascii_input_frame, text="选择...", command=self.select_ascii_input).pack(side='left')
        
        ascii_output_frame = ttk.Frame(ascii_frame)
        ascii_output_frame.pack(fill='x', pady=5)
        ttk.Label(ascii_output_frame, text="输出文件:").pack(side='left')
        self.ascii_output_entry = ttk.Entry(ascii_output_frame)
        self.ascii_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(ascii_output_frame, text="保存为...", command=self.select_ascii_output).pack(side='left')
        
        ascii_options_frame = ttk.Frame(ascii_frame)
        ascii_options_frame.pack(fill='x', pady=5)
        ttk.Label(ascii_options_frame, text="宽度:").pack(side='left')
        self.ascii_width = ttk.Entry(ascii_options_frame, width=10)
        self.ascii_width.insert(0, "100")
        self.ascii_width.pack(side='left', padx=5)
        
        self.ascii_btn = ttk.Button(ascii_frame, text="生成ASCII艺术", command=self.start_ascii_art)
        self.ascii_btn.pack(pady=10)
        
        self.ascii_status = ttk.Label(ascii_frame, text="就绪...")
        self.ascii_status.pack(anchor='w', pady=(10, 0))
        
        # 照片马赛克子标签页
        mosaic_frame = ttk.Frame(creative_notebook, padding="10")
        creative_notebook.add(mosaic_frame, text='照片马赛克')
        
        ttk.Label(mosaic_frame, text="创建照片马赛克效果").pack(anchor='w', pady=5)
        
        list_frame = ttk.Frame(mosaic_frame)
        list_frame.pack(fill='both', expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.mosaic_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, height=10, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.mosaic_listbox.yview)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.mosaic_listbox.pack(side=tk.LEFT, fill='both', expand=True)
        
        mosaic_btn_frame = ttk.Frame(mosaic_frame)
        mosaic_btn_frame.pack(fill='x', pady=5)
        ttk.Button(mosaic_btn_frame, text="添加图像", command=self.add_mosaic_images).pack(side='left', padx=(0, 5))
        ttk.Button(mosaic_btn_frame, text="清空列表", command=lambda: self.mosaic_listbox.delete(0, tk.END)).pack(side='left', padx=5)
        
        mosaic_output_frame = ttk.Frame(mosaic_frame)
        mosaic_output_frame.pack(fill='x', pady=5)
        ttk.Label(mosaic_output_frame, text="输出文件:").pack(side='left')
        self.mosaic_output_entry = ttk.Entry(mosaic_output_frame)
        self.mosaic_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(mosaic_output_frame, text="保存为...", command=self.select_mosaic_output).pack(side='left')
        
        mosaic_options_frame = ttk.Frame(mosaic_frame)
        mosaic_options_frame.pack(fill='x', pady=5)
        ttk.Label(mosaic_options_frame, text="网格:").pack(side='left')
        self.mosaic_cols = ttk.Entry(mosaic_options_frame, width=5)
        self.mosaic_cols.insert(0, "5")
        self.mosaic_cols.pack(side='left', padx=2)
        ttk.Label(mosaic_options_frame, text="x").pack(side='left')
        self.mosaic_rows = ttk.Entry(mosaic_options_frame, width=5)
        self.mosaic_rows.insert(0, "5")
        self.mosaic_rows.pack(side='left', padx=2)
        
        self.mosaic_btn = ttk.Button(mosaic_frame, text="创建马赛克", command=self.start_mosaic)
        self.mosaic_btn.pack(pady=10)
        
        self.mosaic_status = ttk.Label(mosaic_frame, text="就绪...")
        self.mosaic_status.pack(anchor='w', pady=(10, 0))
        
        # 涂色书页面子标签页
        coloring_frame = ttk.Frame(creative_notebook, padding="10")
        creative_notebook.add(coloring_frame, text='涂色书')
        
        ttk.Label(coloring_frame, text="创建涂色书页面（线条画）").pack(anchor='w', pady=5)
        
        coloring_input_frame = ttk.Frame(coloring_frame)
        coloring_input_frame.pack(fill='x', pady=5)
        ttk.Label(coloring_input_frame, text="图像文件:").pack(side='left')
        self.coloring_input_entry = ttk.Entry(coloring_input_frame)
        self.coloring_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(coloring_input_frame, text="选择...", command=self.select_coloring_input).pack(side='left')
        
        coloring_output_frame = ttk.Frame(coloring_frame)
        coloring_output_frame.pack(fill='x', pady=5)
        ttk.Label(coloring_output_frame, text="输出文件:").pack(side='left')
        self.coloring_output_entry = ttk.Entry(coloring_output_frame)
        self.coloring_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(coloring_output_frame, text="保存为...", command=self.select_coloring_output).pack(side='left')
        
        coloring_options_frame = ttk.Frame(coloring_frame)
        coloring_options_frame.pack(fill='x', pady=5)
        ttk.Label(coloring_options_frame, text="边缘阈值:").pack(side='left')
        self.coloring_threshold = ttk.Entry(coloring_options_frame, width=10)
        self.coloring_threshold.insert(0, "30")
        self.coloring_threshold.pack(side='left', padx=5)
        
        self.coloring_btn = ttk.Button(coloring_frame, text="创建涂色页", command=self.start_coloring_page)
        self.coloring_btn.pack(pady=10)
        
        self.coloring_status = ttk.Label(coloring_frame, text="就绪...")
        self.coloring_status.pack(anchor='w', pady=(10, 0))
        
        creative_notebook.pack(expand=True, fill='both')
    
    # --- 10. 图像效果标签页 ---
    def create_effects_tab(self):
        frame = self.effects_tab
        
        ttk.Label(frame, text="图像特效处理工具").pack(pady=5, anchor='w')
        
        # 输入输出设置
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill='x', pady=5)
        
        in_frame = ttk.Frame(top_frame)
        in_frame.pack(fill='x', pady=5)
        ttk.Label(in_frame, text="图像文件:", width=10).pack(side='left', anchor='w')
        self.effects_input_entry = ttk.Entry(in_frame)
        self.effects_input_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(in_frame, text="选择...", command=self.select_effects_input).pack(side='left')
        
        out_frame = ttk.Frame(top_frame)
        out_frame.pack(fill='x', pady=5)
        ttk.Label(out_frame, text="输出文件:", width=10).pack(side='left', anchor='w')
        self.effects_output_entry = ttk.Entry(out_frame)
        self.effects_output_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(out_frame, text="保存为...", command=self.select_effects_output).pack(side='left')
        
        # 效果选择
        effect_frame = ttk.Frame(top_frame)
        effect_frame.pack(fill='x', pady=5)
        ttk.Label(effect_frame, text="效果类型:", width=10).pack(side='left', anchor='w')
        self.effects_type = ttk.Combobox(effect_frame, values=[
            "复古效果", "卡通效果", "铅笔素描", "油画效果", "HDR效果", "霓虹效果", "像素艺术", "深度图"
        ], state="readonly", width=20)
        self.effects_type.set("复古效果")
        self.effects_type.pack(side='left', padx=5)
        
        # 效果参数
        param_frame = ttk.Frame(top_frame)
        param_frame.pack(fill='x', pady=5)
        ttk.Label(param_frame, text="强度/参数:", width=10).pack(side='left', anchor='w')
        self.effects_param = ttk.Entry(param_frame, width=10)
        self.effects_param.insert(0, "0.7")
        self.effects_param.pack(side='left', padx=5)
        
        # 开始按钮
        self.effects_btn = ttk.Button(top_frame, text="应用效果", command=self.start_image_effect)
        self.effects_btn.pack(pady=10)
        
        # 状态栏
        self.effects_status = ttk.Label(frame, text="就绪...")
        self.effects_status.pack(anchor='w', pady=(10, 0))
    
    # --- 11. 文件分析标签页 ---
    def create_analyzer_tab(self):
        frame = self.analyzer_tab
        
        ttk.Label(frame, text="文件信息分析工具").pack(pady=5, anchor='w')
        
        # 文件选择
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill='both', expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.analyzer_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, height=10, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.analyzer_listbox.yview)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.analyzer_listbox.pack(side=tk.LEFT, fill='both', expand=True)
        
        # 按钮区域
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="添加文件", command=self.add_analyzer_files).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="清空列表", command=lambda: self.analyzer_listbox.delete(0, tk.END)).pack(side='left', padx=5)
        
        # 分析选项
        options_frame = ttk.LabelFrame(frame, text="分析选项", padding="10")
        options_frame.pack(fill='x', pady=10)
        
        self.analyzer_show_details = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="显示详细信息", variable=self.analyzer_show_details).pack(anchor='w')
        
        self.analyzer_generate_report = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="生成分析报告", variable=self.analyzer_generate_report).pack(anchor='w')
        
        report_frame = ttk.Frame(options_frame)
        report_frame.pack(fill='x', pady=5)
        ttk.Label(report_frame, text="报告文件:").pack(side='left')
        self.analyzer_report_entry = ttk.Entry(report_frame)
        self.analyzer_report_entry.pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(report_frame, text="选择...", command=self.select_analyzer_report).pack(side='left')
        
        # 分析按钮
        self.analyzer_btn = ttk.Button(frame, text="开始分析", command=self.start_file_analysis)
        self.analyzer_btn.pack(pady=10)
        
        # 状态栏
        self.analyzer_status = ttk.Label(frame, text="就绪...")
        self.analyzer_status.pack(anchor='w', pady=(10, 0))


if __name__ == "__main__":
    # 在主程序入口导入 cv2
    try:
        import cv2
    except ImportError:
        print("错误：未找到 OpenCV 库。请运行 'pip install opencv-python'")
        exit(1)
        
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass 
        
    app = ConvertToolsApp()
    app.mainloop()
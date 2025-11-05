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

# 导入 cv2 - 移到 main 块中，确保在 Pillow 之后
# import cv2 

# 导入我们的功能模块
try:
    from modules import pptx_module, word_module, image_module, video_fingerprint
    from utils.com_interface import OfficeApp
except ImportError:
    print("错误：无法导入 'modules' 或 'utils'。")
    print("请确保 main_gui.py 位于 'src' 文件夹中，并且 'src' 包含 'modules' 和 'utils' 子文件夹。")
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
        self.video_preview_label.config(image=None, text="正在启动...")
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
            self.video_preview_label.config(image=None, text="实时预览")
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
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import traceback

class GUICallbacks:
    def __init__(self, app):
        self.app = app
    
    # PDF工具回调函数
    def add_pdf_merge_files(self):
        files = filedialog.askopenfilenames(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        for f in files:
            self.app.pdf_merge_listbox.insert(tk.END, os.path.normpath(f))
    
    def move_pdf_item(self, direction):
        selection = self.app.pdf_merge_listbox.curselection()
        if not selection:
            return
        
        sel_index = selection[0]
        new_index = sel_index + direction
        
        if 0 <= new_index < self.app.pdf_merge_listbox.size():
            item = self.app.pdf_merge_listbox.get(sel_index)
            self.app.pdf_merge_listbox.delete(sel_index)
            self.app.pdf_merge_listbox.insert(new_index, item)
            self.app.pdf_merge_listbox.selection_set(new_index)
    
    def select_pdf_merge_output(self):
        f = filedialog.asksaveasfilename(
            title="保存合并后的PDF",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")],
            defaultextension=".pdf"
        )
        if f:
            self.app.pdf_merge_status.config(text=f"输出路径: {os.path.normpath(f)}")
            self.app.pdf_merge_output_path = f
    
    def start_pdf_merge(self):
        files_to_merge = list(self.app.pdf_merge_listbox.get(0, tk.END))
        if not files_to_merge:
            messagebox.showwarning("提示", "请先添加PDF文件。")
            return
        
        if not hasattr(self.app, 'pdf_merge_output_path'):
            messagebox.showwarning("提示", "请选择输出路径。")
            return
        
        self.app.pdf_merge_btn.config(state="disabled")
        self.app.pdf_merge_status.config(text="正在合并PDF...")
        
        threading.Thread(
            target=self.run_pdf_merge,
            args=(files_to_merge, self.app.pdf_merge_output_path),
            daemon=True
        ).start()
    
    def run_pdf_merge(self, files, output_path):
        try:
            from modules import pdf_tools
            pdf_tools.merge_pdfs(files, output_path)
            self.app.pdf_merge_status.config(text="合并完成！")
            messagebox.showinfo("成功", f"PDF合并完成: {output_path}")
        except Exception as e:
            self.app.pdf_merge_status.config(text=f"合并失败: {e}")
            messagebox.showerror("错误", f"PDF合并失败: {e}")
        finally:
            self.app.pdf_merge_btn.config(state="normal")
    
    def select_pdf_split_input(self):
        f = filedialog.askopenfilename(
            title="选择要分割的PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if f:
            self.app.pdf_split_entry.delete(0, tk.END)
            self.app.pdf_split_entry.insert(0, os.path.normpath(f))
    
    def select_pdf_split_output(self):
        f = filedialog.askdirectory(title="选择输出目录")
        if f:
            self.app.pdf_split_output_entry.delete(0, tk.END)
            self.app.pdf_split_output_entry.insert(0, os.path.normpath(f))
    
    def start_pdf_split(self):
        input_path = self.app.pdf_split_entry.get()
        output_dir = self.app.pdf_split_output_entry.get()
        
        if not input_path or not output_dir:
            messagebox.showwarning("提示", "请选择输入文件和输出目录。")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", f"输入文件不存在: {input_path}")
            return
        
        try:
            split_value = int(self.app.pdf_split_value.get())
            if split_value <= 0:
                raise ValueError("分割值必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"分割值无效: {e}")
            return
        
        split_type = "page" if self.app.pdf_split_type.get() == "按页数分割" else "chapter"
        
        self.app.pdf_split_btn.config(state="disabled")
        self.app.pdf_split_status.config(text="正在分割PDF...")
        
        threading.Thread(
            target=self.run_pdf_split,
            args=(input_path, output_dir, split_type, split_value),
            daemon=True
        ).start()
    
    def run_pdf_split(self, input_path, output_dir, split_type, split_value):
        try:
            from modules import pdf_tools
            pdf_tools.split_pdf(input_path, output_dir, split_type, split_value)
            self.app.pdf_split_status.config(text="分割完成！")
            messagebox.showinfo("成功", f"PDF分割完成，输出到: {output_dir}")
        except Exception as e:
            self.app.pdf_split_status.config(text=f"分割失败: {e}")
            messagebox.showerror("错误", f"PDF分割失败: {e}")
        finally:
            self.app.pdf_split_btn.config(state="normal")
    
    def select_pdf_crypto_input(self):
        f = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if f:
            self.app.pdf_crypto_input_entry.delete(0, tk.END)
            self.app.pdf_crypto_input_entry.insert(0, os.path.normpath(f))
    
    def select_pdf_crypto_output(self):
        f = filedialog.asksaveasfilename(
            title="保存PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")],
            defaultextension=".pdf"
        )
        if f:
            self.app.pdf_crypto_output_entry.delete(0, tk.END)
            self.app.pdf_crypto_output_entry.insert(0, os.path.normpath(f))
    
    def start_pdf_encrypt(self):
        input_path = self.app.pdf_crypto_input_entry.get()
        output_path = self.app.pdf_crypto_output_entry.get()
        password = self.app.pdf_crypto_password_entry.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件。")
            return
        
        if not password:
            messagebox.showwarning("提示", "请输入密码。")
            return
        
        self.app.pdf_encrypt_btn.config(state="disabled")
        self.app.pdf_decrypt_btn.config(state="disabled")
        self.app.pdf_crypto_status.config(text="正在加密PDF...")
        
        threading.Thread(
            target=self.run_pdf_encrypt,
            args=(input_path, output_path, password),
            daemon=True
        ).start()
    
    def run_pdf_encrypt(self, input_path, output_path, password):
        try:
            from modules import pdf_tools
            pdf_tools.encrypt_pdf(input_path, output_path, password)
            self.app.pdf_crypto_status.config(text="加密完成！")
            messagebox.showinfo("成功", f"PDF加密完成: {output_path}")
        except Exception as e:
            self.app.pdf_crypto_status.config(text=f"加密失败: {e}")
            messagebox.showerror("错误", f"PDF加密失败: {e}")
        finally:
            self.app.pdf_encrypt_btn.config(state="normal")
            self.app.pdf_decrypt_btn.config(state="normal")
    
    def start_pdf_decrypt(self):
        input_path = self.app.pdf_crypto_input_entry.get()
        output_path = self.app.pdf_crypto_output_entry.get()
        password = self.app.pdf_crypto_password_entry.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件。")
            return
        
        if not password:
            messagebox.showwarning("提示", "请输入密码。")
            return
        
        self.app.pdf_encrypt_btn.config(state="disabled")
        self.app.pdf_decrypt_btn.config(state="disabled")
        self.app.pdf_crypto_status.config(text="正在解密PDF...")
        
        threading.Thread(
            target=self.run_pdf_decrypt,
            args=(input_path, output_path, password),
            daemon=True
        ).start()
    
    def run_pdf_decrypt(self, input_path, output_path, password):
        try:
            from modules import pdf_tools
            pdf_tools.decrypt_pdf(input_path, output_path, password)
            self.app.pdf_crypto_status.config(text="解密完成！")
            messagebox.showinfo("成功", f"PDF解密完成: {output_path}")
        except Exception as e:
            self.app.pdf_crypto_status.config(text=f"解密失败: {e}")
            messagebox.showerror("错误", f"PDF解密失败: {e}")
        finally:
            self.app.pdf_encrypt_btn.config(state="normal")
            self.app.pdf_decrypt_btn.config(state="normal")
    
    # 音频转换回调函数
    def select_audio_convert_input(self):
        f = filedialog.askopenfilename(
            title="选择音频文件",
            filetypes=[("音频文件", "*.mp3 *.wav *.flac *.aac *.ogg"), ("所有文件", "*.*")]
        )
        if f:
            self.app.audio_convert_input_entry.delete(0, tk.END)
            self.app.audio_convert_input_entry.insert(0, os.path.normpath(f))
    
    def select_audio_convert_output(self):
        f = filedialog.asksaveasfilename(
            title="保存音频文件",
            filetypes=[("音频文件", "*.mp3 *.wav *.flac *.aac *.ogg"), ("所有文件", "*.*")],
            defaultextension=".mp3"
        )
        if f:
            self.app.audio_convert_output_entry.delete(0, tk.END)
            self.app.audio_convert_output_entry.insert(0, os.path.normpath(f))
    
    def start_audio_convert(self):
        input_path = self.app.audio_convert_input_entry.get()
        output_path = self.app.audio_convert_output_entry.get()
        output_format = self.app.audio_convert_format.get()
        bitrate = self.app.audio_convert_bitrate.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件。")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", f"输入文件不存在: {input_path}")
            return
        
        self.app.audio_convert_btn.config(state="disabled")
        self.app.audio_convert_status.config(text="正在转换音频...")
        
        threading.Thread(
            target=self.run_audio_convert,
            args=(input_path, output_path, output_format, bitrate),
            daemon=True
        ).start()
    
    def run_audio_convert(self, input_path, output_path, output_format, bitrate):
        try:
            from modules import audio_module
            audio_module.convert_audio(input_path, output_path, output_format, bitrate)
            self.app.audio_convert_status.config(text="转换完成！")
            messagebox.showinfo("成功", f"音频转换完成: {output_path}")
        except Exception as e:
            self.app.audio_convert_status.config(text=f"转换失败: {e}")
            messagebox.showerror("错误", f"音频转换失败: {e}")
        finally:
            self.app.audio_convert_btn.config(state="normal")
    
    def select_audio_extract_input(self):
        f = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.mkv *.avi *.mov *.webm"), ("所有文件", "*.*")]
        )
        if f:
            self.app.audio_extract_input_entry.delete(0, tk.END)
            self.app.audio_extract_input_entry.insert(0, os.path.normpath(f))
    
    def select_audio_extract_output(self):
        f = filedialog.asksaveasfilename(
            title="保存音频文件",
            filetypes=[("音频文件", "*.mp3 *.wav *.aac"), ("所有文件", "*.*")],
            defaultextension=".mp3"
        )
        if f:
            self.app.audio_extract_output_entry.delete(0, tk.END)
            self.app.audio_extract_output_entry.insert(0, os.path.normpath(f))
    
    def start_audio_extract(self):
        input_path = self.app.audio_extract_input_entry.get()
        output_path = self.app.audio_extract_output_entry.get()
        output_format = self.app.audio_extract_format.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件。")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", f"输入文件不存在: {input_path}")
            return
        
        self.app.audio_extract_btn.config(state="disabled")
        self.app.audio_extract_status.config(text="正在提取音频...")
        
        threading.Thread(
            target=self.run_audio_extract,
            args=(input_path, output_path, output_format),
            daemon=True
        ).start()
    
    def run_audio_extract(self, input_path, output_path, output_format):
        try:
            from modules import audio_module
            audio_module.extract_audio_from_video(input_path, output_path, output_format)
            self.app.audio_extract_status.config(text="提取完成！")
            messagebox.showinfo("成功", f"音频提取完成: {output_path}")
        except Exception as e:
            self.app.audio_extract_status.config(text=f"提取失败: {e}")
            messagebox.showerror("错误", f"音频提取失败: {e}")
        finally:
            self.app.audio_extract_btn.config(state="normal")
    
    # 批量重命名回调函数
    def add_rename_files(self):
        files = filedialog.askopenfilenames(
            title="选择要重命名的文件",
            filetypes=[("所有文件", "*.*")]
        )
        for f in files:
            self.app.rename_files_listbox.insert(tk.END, os.path.normpath(f))
    
    def preview_rename(self):
        files_to_rename = list(self.app.rename_files_listbox.get(0, tk.END))
        if not files_to_rename:
            messagebox.showwarning("提示", "请先添加文件。")
            return
        
        try:
            start_num = int(self.app.rename_start_num.get())
            pattern = self.app.rename_pattern_entry.get()
            
            from modules import batch_rename
            results = batch_rename.batch_rename_files(files_to_rename, pattern, start_num, preview_mode=True)
            
            # 显示预览结果
            preview_window = tk.Toplevel(self.app)
            preview_window.title("重命名预览")
            preview_window.geometry("800x400")
            
            text_widget = tk.Text(preview_window, wrap=tk.NONE)
            scrollbar_y = ttk.Scrollbar(preview_window, orient=tk.VERTICAL, command=text_widget.yview)
            scrollbar_x = ttk.Scrollbar(preview_window, orient=tk.HORIZONTAL, command=text_widget.xview)
            text_widget.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
            scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
            
            for result in results:
                text_widget.insert(tk.END, f"原文件: {result['original']}\n")
                text_widget.insert(tk.END, f"新文件: {result['new']}\n")
                text_widget.insert(tk.END, f"状态: {result['status']}\n")
                text_widget.insert(tk.END, "-" * 50 + "\n")
            
            text_widget.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("错误", f"预览失败: {e}")
    
    def start_batch_rename(self):
        files_to_rename = list(self.app.rename_files_listbox.get(0, tk.END))
        if not files_to_rename:
            messagebox.showwarning("提示", "请先添加文件。")
            return
        
        try:
            start_num = int(self.app.rename_start_num.get())
            pattern = self.app.rename_pattern_entry.get()
            
            result = messagebox.askyesno("确认", "确定要执行批量重命名吗？此操作不可撤销。")
            if not result:
                return
            
            self.app.rename_btn.config(state="disabled")
            self.app.rename_status.config(text="正在重命名...")
            
            threading.Thread(
                target=self.run_batch_rename,
                args=(files_to_rename, pattern, start_num),
                daemon=True
            ).start()
            
        except Exception as e:
            messagebox.showerror("错误", f"重命名失败: {e}")
    
    def run_batch_rename(self, files, pattern, start_num):
        try:
            from modules import batch_rename
            results = batch_rename.batch_rename_files(files, pattern, start_num, preview_mode=False)
            
            success_count = sum(1 for r in results if r['success'])
            total_count = len(results)
            
            self.app.rename_status.config(text=f"重命名完成！成功 {success_count}/{total_count} 个。")
            messagebox.showinfo("完成", f"批量重命名完成！成功 {success_count}/{total_count} 个。")
            
        except Exception as e:
            self.app.rename_status.config(text=f"重命名失败: {e}")
            messagebox.showerror("错误", f"批量重命名失败: {e}")
        finally:
            self.app.rename_btn.config(state="normal")
    
    # 文本处理回调函数
    def select_text_encoding_input(self):
        f = filedialog.askopenfilename(
            title="选择文本文件",
            filetypes=[("文本文件", "*.txt *.csv *.json *.xml *.html"), ("所有文件", "*.*")]
        )
        if f:
            self.app.text_encoding_input_entry.delete(0, tk.END)
            self.app.text_encoding_input_entry.insert(0, os.path.normpath(f))
    
    def select_text_encoding_output(self):
        f = filedialog.asksaveasfilename(
            title="保存文本文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            defaultextension=".txt"
        )
        if f:
            self.app.text_encoding_output_entry.delete(0, tk.END)
            self.app.text_encoding_output_entry.insert(0, os.path.normpath(f))
    
    def start_text_encoding(self):
        input_path = self.app.text_encoding_input_entry.get()
        output_path = self.app.text_encoding_output_entry.get()
        target_encoding = self.app.text_encoding_target.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件。")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", f"输入文件不存在: {input_path}")
            return
        
        self.app.text_encoding_btn.config(state="disabled")
        self.app.text_encoding_status.config(text="正在转换编码...")
        
        threading.Thread(
            target=self.run_text_encoding,
            args=(input_path, output_path, target_encoding),
            daemon=True
        ).start()
    
    def run_text_encoding(self, input_path, output_path, target_encoding):
        try:
            from modules import text_module
            text_module.convert_text_encoding(input_path, output_path, target_encoding)
            self.app.text_encoding_status.config(text="转换完成！")
            messagebox.showinfo("成功", f"编码转换完成: {output_path}")
        except Exception as e:
            self.app.text_encoding_status.config(text=f"转换失败: {e}")
            messagebox.showerror("错误", f"编码转换失败: {e}")
        finally:
            self.app.text_encoding_btn.config(state="normal")
    
    def add_text_merge_files(self):
        files = filedialog.askopenfilenames(
            title="选择要合并的文本文件",
            filetypes=[("文本文件", "*.txt *.csv *.json *.xml *.html"), ("所有文件", "*.*")]
        )
        for f in files:
            self.app.text_merge_listbox.insert(tk.END, os.path.normpath(f))
    
    def select_text_merge_output(self):
        f = filedialog.asksaveasfilename(
            title="保存合并后的文本文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            defaultextension=".txt"
        )
        if f:
            self.app.text_merge_output_entry.delete(0, tk.END)
            self.app.text_merge_output_entry.insert(0, os.path.normpath(f))
    
    def start_text_merge(self):
        files_to_merge = list(self.app.text_merge_listbox.get(0, tk.END))
        if not files_to_merge:
            messagebox.showwarning("提示", "请先添加文本文件。")
            return
        
        output_path = self.app.text_merge_output_entry.get()
        if not output_path:
            messagebox.showwarning("提示", "请选择输出文件。")
            return
        
        self.app.text_merge_btn.config(state="disabled")
        self.app.text_merge_status.config(text="正在合并文本...")
        
        threading.Thread(
            target=self.run_text_merge,
            args=(files_to_merge, output_path),
            daemon=True
        ).start()
    
    def run_text_merge(self, files, output_path):
        try:
            from modules import text_module
            text_module.merge_text_files(files, output_path)
            self.app.text_merge_status.config(text="合并完成！")
            messagebox.showinfo("成功", f"文本合并完成: {output_path}")
        except Exception as e:
            self.app.text_merge_status.config(text=f"合并失败: {e}")
            messagebox.showerror("错误", f"文本合并失败: {e}")
        finally:
            self.app.text_merge_btn.config(state="normal")
    
    # 增强视频指纹回调函数
    def select_enhanced_video_in(self):
        f = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.mkv *.avi *.mov *.webm"), ("所有文件", "*.*")]
        )
        if f:
            self.app.enhanced_video_in_entry.delete(0, tk.END)
            self.app.enhanced_video_in_entry.insert(0, os.path.normpath(f))
    
    def select_enhanced_video_out(self):
        f = filedialog.asksaveasfilename(
            title="保存指纹图像",
            filetypes=[("PNG图像", "*.png"), ("JPG图像", "*.jpg")],
            defaultextension=".png"
        )
        if f:
            self.app.enhanced_video_out_entry.delete(0, tk.END)
            self.app.enhanced_video_out_entry.insert(0, os.path.normpath(f))
    
    def start_enhanced_video_task(self):
        in_path = self.app.enhanced_video_in_entry.get()
        out_path = self.app.enhanced_video_out_entry.get()
        fingerprint_type = self.app.enhanced_video_type.get()
        sample_rate = self.app.enhanced_video_sample_rate.get()
        
        type_map = {
            "时间轴指纹": "timeline",
            "网格缩略图": "grid",
            "波形可视化": "waveform",
            "颜色直方图": "color_histogram",
            "运动模糊效果": "motion_blur"
        }
        
        fingerprint_type = type_map.get(fingerprint_type, "timeline")
        
        try:
            rate = float(sample_rate)
            if rate <= 0:
                raise ValueError("采样率必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"采样率无效: {e}")
            return
        
        if not in_path or not out_path:
            messagebox.showwarning("提示", "请选择输入视频文件和输出图像路径")
            return
        
        if not os.path.exists(in_path):
            messagebox.showerror("错误", f"输入文件不存在: {in_path}")
            return
        
        self.app.enhanced_video_btn.config(state="disabled", text="正在生成...")
        self.app.enhanced_video_progress['value'] = 0
        self.app.enhanced_video_status.config(text="正在启动...")
        self.app.enhanced_video_preview_label.config(image="", text="正在启动...")
        
        # 准备参数
        kwargs = {}
        if fingerprint_type == "grid":
            try:
                cols = int(self.app.enhanced_video_grid_cols.get())
                rows = int(self.app.enhanced_video_grid_rows.get())
                kwargs['grid_size'] = (cols, rows)
            except ValueError:
                messagebox.showerror("错误", "网格大小必须是数字")
                return
        
        threading.Thread(
            target=self.run_enhanced_video_conversion,
            args=(in_path, out_path, fingerprint_type, rate),
            kwargs=kwargs,
            daemon=True
        ).start()
    
    def run_enhanced_video_conversion(self, in_path, out_path, fingerprint_type, sample_rate, **kwargs):
        try:
            from modules import video_fingerprint_enhanced
            generator = video_fingerprint_enhanced.get_fingerprint_generator()
            
            generator.generate_fingerprint(
                in_path, out_path, fingerprint_type, sample_rate,
                self.update_enhanced_video_progress, **kwargs
            )
            
            self.app.enhanced_video_status.config(text="生成成功！")
            messagebox.showinfo("成功", f"视频指纹已保存: {out_path}")
        except Exception as e:
            self.app.enhanced_video_status.config(text=f"生成失败: {e}")
            messagebox.showerror("错误", f"视频指纹生成失败: {e}")
        finally:
            self.app.enhanced_video_btn.config(state="normal", text="生成指纹")
    
    def update_enhanced_video_progress(self, current, total, frame=None):
        if total > 0:
            percent = (current / total) * 100
            self.app.enhanced_video_progress['value'] = percent
            status_text = f"处理中: {current} / {total} ({percent:.1f}%)"
            self.app.enhanced_video_status.config(text=status_text)
        
        # 处理实时预览
        if frame is not None:
            try:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                
                preview_width = self.app.enhanced_video_preview_label.winfo_width()
                preview_height = self.app.enhanced_video_preview_label.winfo_height()
                
                if preview_width < 50 or preview_height < 50:
                    preview_width = 480
                    preview_height = 270
                
                img.thumbnail((preview_width, preview_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image=img)
                self.app.enhanced_video_preview_label.config(image=photo, text="")
                self.app.enhanced_video_preview_label.image = photo
            except Exception as e:
                print(f"预览更新失败: {e}")
    
    # 创意工具回调函数
    def select_ascii_input(self):
        f = filedialog.askopenfilename(
            title="选择图像文件",
            filetypes=[("图像文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        if f:
            self.app.ascii_input_entry.delete(0, tk.END)
            self.app.ascii_input_entry.insert(0, os.path.normpath(f))
    
    def select_ascii_output(self):
        f = filedialog.asksaveasfilename(
            title="保存ASCII艺术",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            defaultextension=".txt"
        )
        if f:
            self.app.ascii_output_entry.delete(0, tk.END)
            self.app.ascii_output_entry.insert(0, os.path.normpath(f))
    
    def start_ascii_art(self):
        input_path = self.app.ascii_input_entry.get()
        output_path = self.app.ascii_output_entry.get()
        width = self.app.ascii_width.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件")
            return
        
        try:
            width = int(width)
            if width <= 0:
                raise ValueError("宽度必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"宽度无效: {e}")
            return
        
        self.app.ascii_btn.config(state="disabled")
        self.app.ascii_status.config(text="正在生成ASCII艺术...")
        
        threading.Thread(
            target=self.run_ascii_art,
            args=(input_path, output_path, width),
            daemon=True
        ).start()
    
    def run_ascii_art(self, input_path, output_path, width):
        try:
            from modules import creative_tools
            tools = creative_tools.get_creative_tools()
            tools.create_ascii_art(input_path, output_path, width)
            self.app.ascii_status.config(text="生成完成！")
            messagebox.showinfo("成功", f"ASCII艺术已保存: {output_path}")
        except Exception as e:
            self.app.ascii_status.config(text=f"生成失败: {e}")
            messagebox.showerror("错误", f"ASCII艺术生成失败: {e}")
        finally:
            self.app.ascii_btn.config(state="normal")
    
    def add_mosaic_images(self):
        files = filedialog.askopenfilenames(
            title="选择图像文件",
            filetypes=[("图像文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        for f in files:
            self.app.mosaic_listbox.insert(tk.END, os.path.normpath(f))
    
    def select_mosaic_output(self):
        f = filedialog.asksaveasfilename(
            title="保存马赛克图像",
            filetypes=[("图像文件", "*.jpg *.png"), ("所有文件", "*.*")],
            defaultextension=".jpg"
        )
        if f:
            self.app.mosaic_output_entry.delete(0, tk.END)
            self.app.mosaic_output_entry.insert(0, os.path.normpath(f))
    
    def start_mosaic(self):
        files_to_mosaic = list(self.app.mosaic_listbox.get(0, tk.END))
        if not files_to_mosaic:
            messagebox.showwarning("提示", "请先添加图像文件")
            return
        
        output_path = self.app.mosaic_output_entry.get()
        if not output_path:
            messagebox.showwarning("提示", "请选择输出文件")
            return
        
        try:
            cols = int(self.app.mosaic_cols.get())
            rows = int(self.app.mosaic_rows.get())
            if cols <= 0 or rows <= 0:
                raise ValueError("网格大小必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"网格大小无效: {e}")
            return
        
        self.app.mosaic_btn.config(state="disabled")
        self.app.mosaic_status.config(text="正在创建马赛克...")
        
        threading.Thread(
            target=self.run_mosaic,
            args=(files_to_mosaic, output_path, (cols, rows)),
            daemon=True
        ).start()
    
    def run_mosaic(self, files, output_path, grid_size):
        try:
            from modules import creative_tools
            tools = creative_tools.get_creative_tools()
            tools.create_mosaic(files, output_path, grid_size)
            self.app.mosaic_status.config(text="创建完成！")
            messagebox.showinfo("成功", f"马赛克已保存: {output_path}")
        except Exception as e:
            self.app.mosaic_status.config(text=f"创建失败: {e}")
            messagebox.showerror("错误", f"马赛克创建失败: {e}")
        finally:
            self.app.mosaic_btn.config(state="normal")
    
    def select_coloring_input(self):
        f = filedialog.askopenfilename(
            title="选择图像文件",
            filetypes=[("图像文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        if f:
            self.app.coloring_input_entry.delete(0, tk.END)
            self.app.coloring_input_entry.insert(0, os.path.normpath(f))
    
    def select_coloring_output(self):
        f = filedialog.asksaveasfilename(
            title="保存涂色页",
            filetypes=[("图像文件", "*.jpg *.png"), ("所有文件", "*.*")],
            defaultextension=".jpg"
        )
        if f:
            self.app.coloring_output_entry.delete(0, tk.END)
            self.app.coloring_output_entry.insert(0, os.path.normpath(f))
    
    def start_coloring_page(self):
        input_path = self.app.coloring_input_entry.get()
        output_path = self.app.coloring_output_entry.get()
        threshold = self.app.coloring_threshold.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件")
            return
        
        try:
            threshold = int(threshold)
            if threshold <= 0:
                raise ValueError("阈值必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"阈值无效: {e}")
            return
        
        self.app.coloring_btn.config(state="disabled")
        self.app.coloring_status.config(text="正在创建涂色页...")
        
        threading.Thread(
            target=self.run_coloring_page,
            args=(input_path, output_path, threshold),
            daemon=True
        ).start()
    
    def run_coloring_page(self, input_path, output_path, threshold):
        try:
            from modules import creative_tools
            tools = creative_tools.get_creative_tools()
            tools.create_coloring_page(input_path, output_path, threshold)
            self.app.coloring_status.config(text="创建完成！")
            messagebox.showinfo("成功", f"涂色页已保存: {output_path}")
        except Exception as e:
            self.app.coloring_status.config(text=f"创建失败: {e}")
            messagebox.showerror("错误", f"涂色页创建失败: {e}")
        finally:
            self.app.coloring_btn.config(state="normal")
    
    # 图像效果回调函数
    def select_effects_input(self):
        f = filedialog.askopenfilename(
            title="选择图像文件",
            filetypes=[("图像文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        if f:
            self.app.effects_input_entry.delete(0, tk.END)
            self.app.effects_input_entry.insert(0, os.path.normpath(f))
    
    def select_effects_output(self):
        f = filedialog.asksaveasfilename(
            title="保存效果图像",
            filetypes=[("图像文件", "*.jpg *.png"), ("所有文件", "*.*")],
            defaultextension=".jpg"
        )
        if f:
            self.app.effects_output_entry.delete(0, tk.END)
            self.app.effects_output_entry.insert(0, os.path.normpath(f))
    
    def start_image_effect(self):
        input_path = self.app.effects_input_entry.get()
        output_path = self.app.effects_output_entry.get()
        effect_type = self.app.effects_type.get()
        param = self.app.effects_param.get()
        
        if not input_path or not output_path:
            messagebox.showwarning("提示", "请选择输入文件和输出文件")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", f"输入文件不存在: {input_path}")
            return
        
        self.app.effects_btn.config(state="disabled")
        self.app.effects_status.config(text="正在应用效果...")
        
        threading.Thread(
            target=self.run_image_effect,
            args=(input_path, output_path, effect_type, param),
            daemon=True
        ).start()
    
    def run_image_effect(self, input_path, output_path, effect_type, param):
        try:
            from modules import image_effects
            effects = image_effects.get_image_effects()
            
            effect_map = {
                "复古效果": effects.apply_vintage_effect,
                "卡通效果": effects.apply_cartoon_effect,
                "铅笔素描": effects.apply_pencil_sketch,
                "油画效果": effects.apply_oil_painting_effect,
                "HDR效果": effects.apply_hdr_effect,
                "霓虹效果": effects.apply_neon_effect,
                "像素艺术": effects.apply_pixel_art_effect,
                "深度图": effects.create_depth_map
            }
            
            func = effect_map.get(effect_type)
            if not func:
                raise ValueError(f"未知的效果类型: {effect_type}")
            
            # 根据效果类型准备参数
            if effect_type in ["复古效果", "HDR效果"]:
                func(input_path, output_path, float(param))
            elif effect_type == "像素艺术":
                func(input_path, output_path, int(param))
            else:
                func(input_path, output_path)
            
            self.app.effects_status.config(text="效果应用完成！")
            messagebox.showinfo("成功", f"效果已应用并保存: {output_path}")
        except Exception as e:
            self.app.effects_status.config(text=f"效果应用失败: {e}")
            messagebox.showerror("错误", f"效果应用失败: {e}")
        finally:
            self.app.effects_btn.config(state="normal")
    
    # 文件分析回调函数
    def add_analyzer_files(self):
        files = filedialog.askopenfilenames(
            title="选择要分析的文件",
            filetypes=[("所有文件", "*.*")]
        )
        for f in files:
            self.app.analyzer_listbox.insert(tk.END, os.path.normpath(f))
    
    def select_analyzer_report(self):
        f = filedialog.asksaveasfilename(
            title="保存分析报告",
            filetypes=[("Markdown文件", "*.md"), ("文本文件", "*.txt"), ("所有文件", "*.*")],
            defaultextension=".md"
        )
        if f:
            self.app.analyzer_report_entry.delete(0, tk.END)
            self.app.analyzer_report_entry.insert(0, os.path.normpath(f))
    
    def start_file_analysis(self):
        files_to_analyze = list(self.app.analyzer_listbox.get(0, tk.END))
        if not files_to_analyze:
            messagebox.showwarning("提示", "请先添加要分析的文件")
            return
        
        self.app.analyzer_btn.config(state="disabled")
        self.app.analyzer_status.config(text="正在分析文件...")
        
        threading.Thread(
            target=self.run_file_analysis,
            args=(files_to_analyze,),
            daemon=True
        ).start()
    
    def run_file_analysis(self, files):
        try:
            from modules import file_analyzer
            analyzer = file_analyzer.get_file_analyzer()
            
            results = analyzer.batch_analyze(files)
            
            # 生成报告（如果需要）
            if self.app.analyzer_generate_report.get():
                report_path = self.app.analyzer_report_entry.get()
                if report_path:
                    analyzer.generate_report(results, report_path)
                    messagebox.showinfo("成功", f"分析完成，报告已保存: {report_path}")
                else:
                    messagebox.showwarning("提示", "请指定报告文件路径")
            
            # 显示详细信息（如果需要）
            if self.app.analyzer_show_details.get():
                self.show_analysis_details(results)
            
            self.app.analyzer_status.config(text=f"分析完成！共分析 {len(results)} 个文件")
        except Exception as e:
            self.app.analyzer_status.config(text=f"分析失败: {e}")
            messagebox.showerror("错误", f"文件分析失败: {e}")
        finally:
            self.app.analyzer_btn.config(state="normal")
    
    def show_analysis_details(self, results):
        """显示分析结果详情"""
        details_window = tk.Toplevel(self.app)
        details_window.title("文件分析结果")
        details_window.geometry("800x600")
        
        text_widget = tk.Text(details_window, wrap=tk.NONE)
        scrollbar_y = ttk.Scrollbar(details_window, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar_x = ttk.Scrollbar(details_window, orient=tk.HORIZONTAL, command=text_widget.xview)
        text_widget.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        for result in results:
            if 'basic_info' in result:
                basic = result['basic_info']
                text_widget.insert(tk.END, f"文件: {basic['name']}\n")
                text_widget.insert(tk.END, f"大小: {basic['size_human']}\n")
                text_widget.insert(tk.END, f"类型: {result.get('file_type', 'unknown')}\n")
                
                # 显示内容信息
                if 'content_info' in result and result['content_info']:
                    content = result['content_info']
                    if 'error' not in content:
                        for key, value in content.items():
                            text_widget.insert(tk.END, f"{key}: {value}\n")
                
                text_widget.insert(tk.END, "-" * 50 + "\n")
            else:
                text_widget.insert(tk.END, f"错误: {result.get('error', '未知错误')}\n")
                text_widget.insert(tk.END, "-" * 50 + "\n")
        
        text_widget.config(state=tk.DISABLED)


def setup_callbacks(app):
    """设置所有回调函数"""
    callbacks = GUICallbacks(app)
    
    # PDF工具回调
    app.add_pdf_merge_files = callbacks.add_pdf_merge_files
    app.move_pdf_item = callbacks.move_pdf_item
    app.select_pdf_merge_output = callbacks.select_pdf_merge_output
    app.start_pdf_merge = callbacks.start_pdf_merge
    app.select_pdf_split_input = callbacks.select_pdf_split_input
    app.select_pdf_split_output = callbacks.select_pdf_split_output
    app.start_pdf_split = callbacks.start_pdf_split
    app.select_pdf_crypto_input = callbacks.select_pdf_crypto_input
    app.select_pdf_crypto_output = callbacks.select_pdf_crypto_output
    app.start_pdf_encrypt = callbacks.start_pdf_encrypt
    app.start_pdf_decrypt = callbacks.start_pdf_decrypt
    
    # 音频转换回调
    app.select_audio_convert_input = callbacks.select_audio_convert_input
    app.select_audio_convert_output = callbacks.select_audio_convert_output
    app.start_audio_convert = callbacks.start_audio_convert
    app.select_audio_extract_input = callbacks.select_audio_extract_input
    app.select_audio_extract_output = callbacks.select_audio_extract_output
    app.start_audio_extract = callbacks.start_audio_extract
    
    # 批量重命名回调
    app.add_rename_files = callbacks.add_rename_files
    app.preview_rename = callbacks.preview_rename
    app.start_batch_rename = callbacks.start_batch_rename
    
    # 文本处理回调
    app.select_text_encoding_input = callbacks.select_text_encoding_input
    app.select_text_encoding_output = callbacks.select_text_encoding_output
    app.start_text_encoding = callbacks.start_text_encoding
    app.add_text_merge_files = callbacks.add_text_merge_files
    app.select_text_merge_output = callbacks.select_text_merge_output
    app.start_text_merge = callbacks.start_text_merge
    
    # 增强视频指纹回调
    app.select_enhanced_video_in = callbacks.select_enhanced_video_in
    app.select_enhanced_video_out = callbacks.select_enhanced_video_out
    app.start_enhanced_video_task = callbacks.start_enhanced_video_task
    
    # 创意工具回调
    app.select_ascii_input = callbacks.select_ascii_input
    app.select_ascii_output = callbacks.select_ascii_output
    app.start_ascii_art = callbacks.start_ascii_art
    app.add_mosaic_images = callbacks.add_mosaic_images
    app.select_mosaic_output = callbacks.select_mosaic_output
    app.start_mosaic = callbacks.start_mosaic
    app.select_coloring_input = callbacks.select_coloring_input
    app.select_coloring_output = callbacks.select_coloring_output
    app.start_coloring_page = callbacks.start_coloring_page
    
    # 图像效果回调
    app.select_effects_input = callbacks.select_effects_input
    app.select_effects_output = callbacks.select_effects_output
    app.start_image_effect = callbacks.start_image_effect
    
    # 文件分析回调
    app.add_analyzer_files = callbacks.add_analyzer_files
    app.select_analyzer_report = callbacks.select_analyzer_report
    app.start_file_analysis = callbacks.start_file_analysis
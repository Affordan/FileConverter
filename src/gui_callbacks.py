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
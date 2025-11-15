import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import concurrent.futures
import threading
from functools import lru_cache

class VideoFingerprintGenerator:
    """增强版视频指纹生成器"""
    
    def __init__(self):
        self.cache_enabled = True
        self.thread_pool = concurrent.futures.ThreadPoolExecutor(max_workers=4)
    
    def generate_fingerprint(self, video_path, output_path, fingerprint_type="timeline", 
                           sample_rate_hz=1.0, progress_callback=None, **kwargs):
        """
        生成视频指纹
        
        Args:
            video_path: 视频文件路径
            output_path: 输出图片路径
            fingerprint_type: 指纹类型
                - "timeline": 时间轴指纹（原有功能）
                - "grid": 网格缩略图
                - "waveform": 波形可视化
                - "color_histogram": 颜色直方图
                - "motion_blur": 运动模糊效果
            sample_rate_hz: 采样率
            progress_callback: 进度回调函数
            **kwargs: 其他参数
        """
        
        if fingerprint_type == "timeline":
            return self._generate_timeline_fingerprint(video_path, output_path, sample_rate_hz, progress_callback)
        elif fingerprint_type == "grid":
            return self._generate_grid_fingerprint(video_path, output_path, sample_rate_hz, progress_callback, **kwargs)
        elif fingerprint_type == "waveform":
            return self._generate_waveform_fingerprint(video_path, output_path, sample_rate_hz, progress_callback)
        elif fingerprint_type == "color_histogram":
            return self._generate_color_histogram_fingerprint(video_path, output_path, sample_rate_hz, progress_callback)
        elif fingerprint_type == "motion_blur":
            return self._generate_motion_blur_fingerprint(video_path, output_path, sample_rate_hz, progress_callback, **kwargs)
        else:
            raise ValueError(f"不支持的指纹类型: {fingerprint_type}")
    
    def _generate_timeline_fingerprint(self, video_path, output_path, sample_rate_hz, progress_callback):
        """优化版时间轴指纹生成"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        frame_interval = max(1, int(fps / sample_rate_hz))
        total_samples = total_frames // frame_interval
        
        if total_samples == 0:
            cap.release()
            raise Exception("视频太短或采样率太低，无法采样。")

        # 预分配数组以提高性能
        pixel_columns = []
        
        # 批量处理以提高速度
        batch_size = min(50, total_samples)  # 每批处理50帧
        
        for batch_start in range(0, total_samples, batch_size):
            batch_end = min(batch_start + batch_size, total_samples)
            batch_columns = []
            
            for i in range(batch_start, batch_end):
                frame_index = i * frame_interval
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
                
                ret, frame = cap.read()
                if not ret:
                    break
                
                # 提取中心像素列
                center_x = frame.shape[1] // 2
                center_column = frame[:, center_x]
                rgb_column = cv2.cvtColor(center_column.reshape(height, 1, 3), cv2.COLOR_BGR2RGB)
                batch_columns.append(rgb_column)
                
                if progress_callback:
                    progress_callback(i + 1, total_samples, frame)
            
            pixel_columns.extend(batch_columns)
        
        cap.release()
        
        if not pixel_columns:
            raise Exception("未提取到任何像素列。")

        # 使用numpy的hstack进行高效拼接
        try:
            fingerprint_array = np.hstack(pixel_columns)
        except ValueError as e:
            raise Exception(f"Numpy 拼接失败: {e}. 视频帧尺寸可能不一致。")

        fingerprint_image = Image.fromarray(fingerprint_array.astype('uint8'), 'RGB')
        fingerprint_image.save(output_path)
        print(f"时间轴指纹生成成功: {output_path}")
    
    def _generate_grid_fingerprint(self, video_path, output_path, sample_rate_hz, progress_callback, grid_size=(10, 10)):
        """生成网格缩略图指纹"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        frame_interval = max(1, int(fps / sample_rate_hz))
        total_samples = total_frames // frame_interval
        
        # 计算网格中每个缩略图的大小
        thumb_width = width // grid_size[0]
        thumb_height = height // grid_size[1]
        
        # 创建空白画布
        grid_width = thumb_width * grid_size[0]
        grid_height = thumb_height * grid_size[1]
        grid_image = Image.new('RGB', (grid_width, grid_height))
        
        samples_to_process = min(total_samples, grid_size[0] * grid_size[1])
        
        for i in range(samples_to_process):
            frame_index = i * frame_interval
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            
            ret, frame = cap.read()
            if not ret:
                break
            
            # 转换为PIL图像并调整大小
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            thumb = Image.fromarray(frame_rgb).resize((thumb_width, thumb_height), Image.Resampling.LANCZOS)
            
            # 计算在网格中的位置
            row = i // grid_size[0]
            col = i % grid_size[0]
            x = col * thumb_width
            y = row * thumb_height
            
            grid_image.paste(thumb, (x, y))
            
            if progress_callback:
                progress_callback(i + 1, samples_to_process, frame)
        
        cap.release()
        
        # 添加网格线
        draw = ImageDraw.Draw(grid_image)
        for i in range(1, grid_size[0]):
            x = i * thumb_width
            draw.line([(x, 0), (x, grid_height)], fill=(128, 128, 128), width=1)
        for i in range(1, grid_size[1]):
            y = i * thumb_height
            draw.line([(0, y), (grid_width, y)], fill=(128, 128, 128), width=1)
        
        grid_image.save(output_path)
        print(f"网格指纹生成成功: {output_path}")
    
    def _generate_waveform_fingerprint(self, video_path, output_path, sample_rate_hz, progress_callback):
        """生成波形可视化指纹"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        frame_interval = max(1, int(fps / sample_rate_hz))
        total_samples = total_frames // frame_interval
        
        # 创建波形图像
        waveform_width = total_samples * 2  # 每个样本2像素宽
        waveform_height = height // 2
        waveform_image = Image.new('RGB', (waveform_width, waveform_height), (0, 0, 0))
        draw = ImageDraw.Draw(waveform_image)
        
        brightness_values = []
        
        for i in range(total_samples):
            frame_index = i * frame_interval
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            
            ret, frame = cap.read()
            if not ret:
                break
            
            # 计算平均亮度
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray)
            brightness_values.append(brightness)
            
            if progress_callback:
                progress_callback(i + 1, total_samples, frame)
        
        cap.release()
        
        # 绘制波形
        if brightness_values:
            max_brightness = max(brightness_values)
            min_brightness = min(brightness_values)
            range_brightness = max_brightness - min_brightness if max_brightness != min_brightness else 1
            
            for i, brightness in enumerate(brightness_values):
                x = i * 2
                normalized_brightness = (brightness - min_brightness) / range_brightness
                y = int(waveform_height * (1 - normalized_brightness))
                
                # 绘制垂直线
                draw.line([(x, y), (x + 1, y)], fill=(0, 255, 0), width=2)
        
        waveform_image.save(output_path)
        print(f"波形指纹生成成功: {output_path}")
    
    def _generate_color_histogram_fingerprint(self, video_path, output_path, sample_rate_hz, progress_callback):
        """生成颜色直方图指纹"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frame_interval = max(1, int(fps / sample_rate_hz))
        total_samples = total_frames // frame_interval
        
        # 创建直方图图像
        hist_width = total_samples * 4
        hist_height = 200
        hist_image = Image.new('RGB', (hist_width, hist_height), (0, 0, 0))
        draw = ImageDraw.Draw(hist_image)
        
        color_data = {'red': [], 'green': [], 'blue': []}
        
        for i in range(total_samples):
            frame_index = i * frame_interval
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            
            ret, frame = cap.read()
            if not ret:
                break
            
            # 计算颜色直方图
            hist_b = cv2.calcHist([frame], [0], None, [256], [0, 256])
            hist_g = cv2.calcHist([frame], [1], None, [256], [0, 256])
            hist_r = cv2.calcHist([frame], [2], None, [256], [0, 256])
            
            # 获取主要颜色
            dominant_b = np.argmax(hist_b)
            dominant_g = np.argmax(hist_g)
            dominant_r = np.argmax(hist_r)
            
            color_data['red'].append(dominant_r)
            color_data['green'].append(dominant_g)
            color_data['blue'].append(dominant_b)
            
            if progress_callback:
                progress_callback(i + 1, total_samples, frame)
        
        cap.release()
        
        # 绘制颜色条
        if color_data['red']:
            for i in range(len(color_data['red'])):
                x = i * 4
                r = color_data['red'][i]
                g = color_data['green'][i]
                b = color_data['blue'][i]
                
                # 绘制垂直颜色条
                draw.rectangle([(x, 0), (x + 3, hist_height)], fill=(r, g, b))
        
        hist_image.save(output_path)
        print(f"颜色直方图指纹生成成功: {output_path}")
    
    def _generate_motion_blur_fingerprint(self, video_path, output_path, sample_rate_hz, progress_callback, blur_strength=5):
        """生成运动模糊效果指纹"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        frame_interval = max(1, int(fps / sample_rate_hz))
        total_samples = total_frames // frame_interval
        
        # 创建运动模糊图像
        blur_image = None
        
        for i in range(total_samples):
            frame_index = i * frame_interval
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            
            ret, frame = cap.read()
            if not ret:
                break
            
            # 提取中心列
            center_x = frame.shape[1] // 2
            center_column = frame[:, center_x]
            
            # 应用运动模糊效果
            kernel_size = blur_strength
            kernel = np.ones((kernel_size, 1), np.float32) / kernel_size
            blurred_column = cv2.filter2D(center_column, -1, kernel)
            
            # 转换为RGB
            rgb_column = cv2.cvtColor(blurred_column.reshape(height, 1, 3), cv2.COLOR_BGR2RGB)
            
            if blur_image is None:
                blur_image = rgb_column
            else:
                blur_image = np.hstack([blur_image, rgb_column])
            
            if progress_callback:
                progress_callback(i + 1, total_samples, frame)
        
        cap.release()
        
        if blur_image is None:
            raise Exception("未提取到任何像素列。")
        
        fingerprint_image = Image.fromarray(blur_image.astype('uint8'), 'RGB')
        fingerprint_image.save(output_path)
        print(f"运动模糊指纹生成成功: {output_path}")
    
    def get_video_info(self, video_path):
        """获取视频信息"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")
        
        info = {
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'duration': 0
        }
        
        info['duration'] = info['frame_count'] / info['fps'] if info['fps'] > 0 else 0
        
        cap.release()
        return info
    
    def __del__(self):
        """清理资源"""
        if hasattr(self, 'thread_pool'):
            self.thread_pool.shutdown(wait=False)

# 全局实例
_fingerprint_generator = None

def get_fingerprint_generator():
    """获取指纹生成器实例"""
    global _fingerprint_generator
    if _fingerprint_generator is None:
        _fingerprint_generator = VideoFingerprintGenerator()
    return _fingerprint_generator

def generate_fingerprint(video_path, output_path, fingerprint_type="timeline", 
                       sample_rate_hz=1.0, progress_callback=None, **kwargs):
    """便捷函数：生成视频指纹"""
    generator = get_fingerprint_generator()
    return generator.generate_fingerprint(
        video_path, output_path, fingerprint_type, 
        sample_rate_hz, progress_callback, **kwargs
    )

def get_video_info(video_path):
    """便捷函数：获取视频信息"""
    generator = get_fingerprint_generator()
    return generator.get_video_info(video_path)
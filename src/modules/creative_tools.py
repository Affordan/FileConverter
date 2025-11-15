import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps
import random
import math
import colorsys
from datetime import datetime
import hashlib

class CreativeTools:
    """创意工具集合"""
    
    def __init__(self):
        pass
    
    def create_ascii_art(self, image_path, output_path, width=100, charset=" .:-=+*#%@"):
        """
        将图像转换为ASCII艺术
        
        Args:
            image_path: 输入图像路径
            output_path: 输出文本文件路径
            width: ASCII艺术宽度（字符数）
            charset: 字符集（从暗到亮）
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            # 打开并调整图像大小
            img = Image.open(image_path)
            aspect_ratio = img.height / img.width
            height = int(width * aspect_ratio * 0.55)  # ASCII字符高度调整
            
            img = img.resize((width, height), Image.Resampling.LANCZOS)
            img = img.convert('L')  # 转换为灰度
            
            # 创建ASCII艺术
            ascii_art = ""
            chars = list(charset)
            
            for y in range(height):
                for x in range(width):
                    pixel = img.getpixel((x, y))
                    char_index = int(pixel / 255 * (len(chars) - 1))
                    ascii_art += chars[char_index]
                ascii_art += "\n"
            
            # 保存到文件
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(ascii_art)
            
            return True
        except Exception as e:
            raise Exception(f"ASCII艺术生成失败: {e}")
    
    def create_mosaic(self, image_paths, output_path, grid_size=(5, 5), tile_size=(100, 100)):
        """
        创建照片马赛克
        
        Args:
            image_paths: 输入图像路径列表
            output_path: 输出图像路径
            grid_size: 网格大小 (列, 行)
            tile_size: 每个瓦片的大小
        """
        if not image_paths:
            raise ValueError("未提供图像文件")
        
        try:
            # 创建马赛克画布
            canvas_width = grid_size[0] * tile_size[0]
            canvas_height = grid_size[1] * tile_size[1]
            mosaic = Image.new('RGB', (canvas_width, canvas_height))
            
            # 随机打乱图像顺序
            random.shuffle(image_paths)
            
            tile_index = 0
            for row in range(grid_size[1]):
                for col in range(grid_size[0]):
                    if tile_index >= len(image_paths):
                        # 如果图像不够，循环使用
                        tile_index = 0
                    
                    # 加载并调整瓦片图像
                    tile_img = Image.open(image_paths[tile_index])
                    tile_img = tile_img.resize(tile_size, Image.Resampling.LANCZOS)
                    
                    # 计算位置
                    x = col * tile_size[0]
                    y = row * tile_size[1]
                    
                    # 粘贴到画布
                    mosaic.paste(tile_img, (x, y))
                    tile_index += 1
            
            # 保存马赛克
            mosaic.save(output_path)
            return True
        except Exception as e:
            raise Exception(f"马赛克创建失败: {e}")
    
    def create_coloring_page(self, image_path, output_path, edge_threshold=30):
        """
        创建涂色书页面（线条画）
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            edge_threshold: 边缘检测阈值
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            # 使用OpenCV进行边缘检测
            img = cv2.imread(image_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 高斯模糊减少噪声
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Canny边缘检测
            edges = cv2.Canny(blurred, edge_threshold, edge_threshold * 2)
            
            # 反转颜色（白底黑线）
            edges = 255 - edges
            
            # 转换为PIL图像
            coloring_page = Image.fromarray(edges)
            
            # 增强线条
            enhancer = ImageEnhance.Contrast(coloring_page)
            coloring_page = enhancer.enhance(2.0)
            
            # 保存涂色页
            coloring_page.save(output_path)
            return True
        except Exception as e:
            raise Exception(f"涂色页创建失败: {e}")
    
    def create_pop_art(self, image_path, output_path, style="warhol"):
        """
        创建波普艺术效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            style: 风格类型 ("warhol", "lichstenstein", "comic")
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            
            if style == "warhol":
                # 安迪·沃霍尔风格：四格不同颜色
                width, height = img.size
                pop_art = Image.new('RGB', (width * 2, height * 2))
                
                # 定义颜色组合
                color_combinations = [
                    (1.0, 0.0, 0.0),   # 红色
                    (0.0, 1.0, 0.0),   # 绿色
                    (0.0, 0.0, 1.0),   # 蓝色
                    (1.0, 1.0, 0.0),   # 黄色
                ]
                
                positions = [(0, 0), (width, 0), (0, height), (width, height)]
                
                for i, (r_factor, g_factor, b_factor) in enumerate(color_combinations):
                    # 创建颜色版本
                    colored_img = Image.new('RGB', (width, height))
                    pixels = img.load()
                    colored_pixels = colored_img.load()
                    
                    for x in range(width):
                        for y in range(height):
                            r, g, b = pixels[x, y]
                            colored_pixels[x, y] = (
                                int(r * r_factor),
                                int(g * g_factor),
                                int(b * b_factor)
                            )
                    
                    pop_art.paste(colored_img, positions[i])
                
                pop_art.save(output_path)
                
            elif style == "lichstenstein":
                # 罗伊·利希滕斯坦风格：漫画点阵效果
                img = img.convert('L')  # 转换为灰度
                width, height = img.size
                
                # 创建点阵效果
                dot_size = 8
                dot_spacing = 10
                
                pop_art = Image.new('RGB', (width, height), (255, 255, 255))
                draw = ImageDraw.Draw(pop_art)
                
                for y in range(0, height, dot_spacing):
                    for x in range(0, width, dot_spacing):
                        # 获取平均亮度
                        box = (x, y, min(x + dot_size, width), min(y + dot_size, height))
                        cropped = img.crop(box)
                        brightness = np.mean(cropped)
                        
                        # 根据亮度决定点的大小
                        dot_radius = int((brightness / 255) * dot_size / 2)
                        if dot_radius > 0:
                            color_value = int(255 - brightness)
                            draw.ellipse(
                                [x, y, x + dot_size, y + dot_size],
                                fill=(color_value, color_value, color_value)
                            )
                
                pop_art.save(output_path)
                
            elif style == "comic":
                # 漫画风格：强化边缘和色彩
                # 转换为numpy数组
                img_array = np.array(img)
                
                # 边缘检测
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                edges = cv2.Canny(gray, 100, 200)
                edges = cv2.dilate(edges, np.ones((2, 2), np.uint8))
                
                # 色彩量化
                img_array = img_array // 64 * 64
                
                # 合并边缘和色彩
                edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
                result = np.where(edges > 0, edges_colored, img_array)
                
                pop_art = Image.fromarray(result)
                pop_art.save(output_path)
            
            return True
        except Exception as e:
            raise Exception(f"波普艺术创建失败: {e}")
    
    def create_glitch_art(self, image_path, output_path, intensity=5):
        """
        创建故障艺术效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            intensity: 故障强度 (1-10)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            width, height = img.size
            
            # 转换为numpy数组
            img_array = np.array(img)
            glitch_array = img_array.copy()
            
            # 随机故障效果
            for _ in range(intensity * 10):
                # 随机选择故障类型
                glitch_type = random.choice(['shift', 'sort', 'noise', 'channel'])
                
                if glitch_type == 'shift':
                    # 颜色通道位移
                    channel = random.choice([0, 1, 2])
                    shift_x = random.randint(-intensity * 5, intensity * 5)
                    shift_y = random.randint(-intensity * 5, intensity * 5)
                    
                    if shift_x != 0 or shift_y != 0:
                        glitch_array[:, :, channel] = np.roll(
                            glitch_array[:, :, channel], 
                            shift_y, axis=0
                        )
                        glitch_array[:, :, channel] = np.roll(
                            glitch_array[:, :, channel], 
                            shift_x, axis=1
                        )
                
                elif glitch_type == 'sort':
                    # 像素排序
                    y = random.randint(0, height - 1)
                    x_start = random.randint(0, width - 10)
                    x_end = random.randint(x_start + 1, width)
                    
                    slice_pixels = glitch_array[y, x_start:x_end].copy()
                    np.random.shuffle(slice_pixels)
                    glitch_array[y, x_start:x_end] = slice_pixels
                
                elif glitch_type == 'noise':
                    # 随机噪声
                    y = random.randint(0, height - 1)
                    x = random.randint(0, width - 1)
                    size = random.randint(1, intensity * 3)
                    
                    y_end = min(y + size, height)
                    x_end = min(x + size, width)
                    
                    noise = np.random.randint(0, 256, (y_end - y, x_end - x, 3), dtype=np.uint8)
                    glitch_array[y:y_end, x:x_end] = noise
                
                elif glitch_type == 'channel':
                    # 颜色通道分离
                    y_start = random.randint(0, height - 20)
                    y_end = random.randint(y_start + 1, height)
                    
                    channel = random.choice([0, 1, 2])
                    glitch_array[y_start:y_end, :, channel] = np.random.randint(
                        0, 256, (y_end - y_start, width), dtype=np.uint8
                    )
            
            # 保存故障艺术
            glitch_img = Image.fromarray(glitch_array)
            glitch_img.save(output_path)
            return True
        except Exception as e:
            raise Exception(f"故障艺术创建失败: {e}")
    
    def create_kaleidoscope(self, image_path, output_path, segments=8):
        """
        创建万花筒效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            segments: 分段数量
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            
            # 创建正方形画布
            size = min(img.width, img.height)
            canvas = Image.new('RGB', (size, size), (0, 0, 0))
            
            # 裁剪中心正方形
            img = img.resize((size, size), Image.Resampling.LANCZOS)
            
            center = size // 2
            angle_step = 360 / segments
            
            for i in range(segments):
                # 旋转图像
                angle = i * angle_step
                rotated = img.rotate(angle, expand=False)
                
                # 创建扇形蒙版
                mask = Image.new('L', (size, size), 0)
                draw = ImageDraw.Draw(mask)
                
                # 绘制扇形
                start_angle = i * angle_step
                end_angle = (i + 1) * angle_step
                
                # 简化：使用三角形近似扇形
                points = [
                    (center, center),
                    (center + size * math.cos(math.radians(start_angle)), 
                     center - size * math.sin(math.radians(start_angle))),
                    (center + size * math.cos(math.radians(end_angle)), 
                     center - size * math.sin(math.radians(end_angle)))
                ]
                
                draw.polygon(points, fill=255)
                
                # 应用蒙版
                rotated.putalpha(mask)
                canvas.paste(rotated, (0, 0), rotated)
            
            canvas.save(output_path)
            return True
        except Exception as e:
            raise Exception(f"万花筒创建失败: {e}")
    
    def create_animated_gif(self, image_paths, output_path, duration=500, loop=True):
        """
        创建动画GIF
        
        Args:
            image_paths: 输入图像路径列表
            output_path: 输出GIF路径
            duration: 每帧持续时间（毫秒）
            loop: 是否循环
        """
        if not image_paths:
            raise ValueError("未提供图像文件")
        
        try:
            images = []
            
            for img_path in image_paths:
                if not os.path.exists(img_path):
                    continue
                
                img = Image.open(img_path)
                # 转换为RGB模式
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                images.append(img)
            
            if not images:
                raise Exception("没有有效的图像文件")
            
            # 保存为GIF
            images[0].save(
                output_path,
                save_all=True,
                append_images=images[1:],
                duration=duration,
                loop=0 if loop else 1,
                optimize=True
            )
            
            return True
        except Exception as e:
            raise Exception(f"GIF创建失败: {e}")

# 全局实例
_creative_tools = None

def get_creative_tools():
    """获取创意工具实例"""
    global _creative_tools
    if _creative_tools is None:
        _creative_tools = CreativeTools()
    return _creative_tools
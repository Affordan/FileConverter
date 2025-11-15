import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import random
import math

class ImageEffects:
    """图像效果处理工具"""
    
    def __init__(self):
        pass
    
    def apply_vintage_effect(self, image_path, output_path, intensity=0.7):
        """
        应用复古效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            intensity: 效果强度 (0.0-1.0)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            
            # 转换为numpy数组
            img_array = np.array(img)
            
            # 应用复古色调
            # 创建复古色彩映射矩阵
            vintage_matrix = np.array([
                [0.393, 0.769, 0.189],
                [0.349, 0.686, 0.168],
                [0.272, 0.534, 0.131]
            ])
            
            # 应用色彩变换
            vintage_img = img_array.dot(vintage_matrix.T)
            vintage_img = np.clip(vintage_img, 0, 255).astype(np.uint8)
            
            # 添加噪点
            noise = np.random.normal(0, 25 * intensity, vintage_img.shape)
            vintage_img = np.clip(vintage_img + noise, 0, 255).astype(np.uint8)
            
            # 添加暗角效果
            height, width = vintage_img.shape[:2]
            center_x, center_y = width // 2, height // 2
            max_radius = math.sqrt(center_x**2 + center_y**2)
            
            for y in range(height):
                for x in range(width):
                    distance = math.sqrt((x - center_x)**2 + (y - center_y)**2)
                    vignette_factor = 1 - (distance / max_radius) * intensity * 0.5
                    vintage_img[y, x] = vintage_img[y, x] * vignette_factor
            
            vintage_img = np.clip(vintage_img, 0, 255).astype(np.uint8)
            
            # 转换回PIL图像
            result = Image.fromarray(vintage_img)
            result.save(output_path)
            return True
        except Exception as e:
            raise Exception(f"复古效果应用失败: {e}")
    
    def apply_cartoon_effect(self, image_path, output_path, blur_value=7, line_size=7, total_color=8):
        """
        应用卡通效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            blur_value: 模糊值
            line_size: 线条大小
            total_color: 颜色总数
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            # 使用OpenCV处理
            img = cv2.imread(image_path)
            
            # 边缘检测和增强
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            gray_blur = cv2.medianBlur(gray, blur_value)
            edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                         cv2.THRESH_BINARY, line_size, blur_value)
            
            # 颜色量化
            data = img.reshape((-1, 3))
            data = np.float32(data)
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
            _, labels, centers = cv2.kmeans(data, total_color, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
            centers = np.uint8(centers)
            cartoon_img = centers[labels.flatten()].reshape(img.shape)
            
            # 合并边缘和颜色
            cartoon_img = cv2.bitwise_and(cartoon_img, cartoon_img, mask=edges)
            
            # 保存结果
            cv2.imwrite(output_path, cartoon_img)
            return True
        except Exception as e:
            raise Exception(f"卡通效果应用失败: {e}")
    
    def apply_pencil_sketch(self, image_path, output_path, blur_value=21):
        """
        应用铅笔素描效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            blur_value: 模糊值
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = cv2.imread(image_path)
            
            # 转换为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 反转灰度图
            gray_invert = 255 - gray
            
            # 高斯模糊
            blurred = cv2.GaussianBlur(gray_invert, (blur_value, blur_value), 0)
            
            # 颜色减淡混合
            sketch = cv2.divide(gray, 255 - blurred, scale=256.0)
            
            # 保存结果
            cv2.imwrite(output_path, sketch)
            return True
        except Exception as e:
            raise Exception(f"铅笔素描效果应用失败: {e}")
    
    def apply_oil_painting_effect(self, image_path, output_path, size=7, dynamic_ratio=1):
        """
        应用油画效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            size: 邻域大小
            dynamic_ratio: 动态比率
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = cv2.imread(image_path)
            
            # 应用油画效果
            oil_painting = cv2.xphoto.oilPainting(img, size, dynamic_ratio)
            
            # 保存结果
            cv2.imwrite(output_path, oil_painting)
            return True
        except Exception as e:
            # 如果xphoto模块不可用，使用替代方法
            try:
                img = Image.open(image_path)
                img = img.convert('RGB')
                
                # 使用滤镜模拟油画效果
                oil_img = img.filter(ImageFilter.SMOOTH)
                oil_img = oil_img.filter(ImageFilter.EDGE_ENHANCE_MORE)
                
                # 增强色彩饱和度
                enhancer = ImageEnhance.Color(oil_img)
                oil_img = enhancer.enhance(1.5)
                
                oil_img.save(output_path)
                return True
            except Exception as e2:
                raise Exception(f"油画效果应用失败: {e2}")
    
    def apply_hdr_effect(self, image_path, output_path, gamma=0.5):
        """
        应用HDR效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            gamma: 伽马值
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = cv2.imread(image_path)
            
            # 转换为浮点数
            img_float = img.astype(np.float32) / 255.0
            
            # 应用HDR色调映射
            hdr_img = np.power(img_float, gamma)
            hdr_img = np.clip(hdr_img * 255, 0, 255).astype(np.uint8)
            
            # 增强对比度
            lab = cv2.cvtColor(hdr_img, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            hdr_img = cv2.merge([l, a, b])
            hdr_img = cv2.cvtColor(hdr_img, cv2.COLOR_LAB2BGR)
            
            # 保存结果
            cv2.imwrite(output_path, hdr_img)
            return True
        except Exception as e:
            raise Exception(f"HDR效果应用失败: {e}")
    
    def apply_neon_effect(self, image_path, output_path, color=(0, 255, 255)):
        """
        应用霓虹效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            color: 霓虹颜色 (B, G, R)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = cv2.imread(image_path)
            
            # 转换为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 边缘检测
            edges = cv2.Canny(gray, 50, 150)
            
            # 创建霓虹效果
            neon = np.zeros_like(img)
            neon[edges > 0] = color
            
            # 发光效果
            glow = cv2.GaussianBlur(neon, (15, 15), 0)
            neon = cv2.add(neon, glow)
            
            # 合并原图和霓虹效果
            result = cv2.addWeighted(img, 0.7, neon, 0.3, 0)
            
            # 保存结果
            cv2.imwrite(output_path, result)
            return True
        except Exception as e:
            raise Exception(f"霓虹效果应用失败: {e}")
    
    def apply_pixel_art_effect(self, image_path, output_path, pixel_size=10):
        """
        应用像素艺术效果
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            pixel_size: 像素大小
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            
            # 缩小图像
            width, height = img.size
            small_width = width // pixel_size
            small_height = height // pixel_size
            
            small_img = img.resize((small_width, small_height), Image.Resampling.NEAREST)
            
            # 放大回原始大小
            pixel_art = small_img.resize((width, height), Image.Resampling.NEAREST)
            
            # 保存结果
            pixel_art.save(output_path)
            return True
        except Exception as e:
            raise Exception(f"像素艺术效果应用失败: {e}")
    
    def create_depth_map(self, image_path, output_path):
        """
        创建深度图（伪3D效果）
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        try:
            img = cv2.imread(image_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 使用立体视觉算法创建深度图
            # 这里使用简化的方法：基于亮度和梯度
            grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            
            # 计算梯度幅值
            gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
            
            # 归一化到0-255范围
            depth_map = cv2.normalize(gradient_magnitude, None, 0, 255, cv2.NORM_MINMAX)
            depth_map = np.uint8(depth_map)
            
            # 应用颜色映射
            depth_colored = cv2.applyColorMap(depth_map, cv2.COLORMAP_JET)
            
            # 保存结果
            cv2.imwrite(output_path, depth_colored)
            return True
        except Exception as e:
            raise Exception(f"深度图创建失败: {e}")

# 全局实例
_image_effects = None

def get_image_effects():
    """获取图像效果实例"""
    global _image_effects
    if _image_effects is None:
        _image_effects = ImageEffects()
    return _image_effects
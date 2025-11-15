import os
import hashlib
import mimetypes
import json
from datetime import datetime
import cv2
from PIL import Image
import PyPDF2
import chardet

class FileAnalyzer:
    """文件信息分析工具"""
    
    def __init__(self):
        self.supported_types = {
            'image': ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff'],
            'video': ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm'],
            'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma'],
            'pdf': ['.pdf'],
            'text': ['.txt', '.csv', '.json', '.xml', '.html', '.md', '.py', '.js', '.css']
        }
    
    def analyze_file(self, file_path):
        """
        分析文件并返回详细信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            dict: 文件分析结果
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        result = {
            'basic_info': self._get_basic_info(file_path),
            'hash_info': self._get_hash_info(file_path),
            'content_info': {}
        }
        
        # 根据文件类型进行特定分析
        file_type = self._get_file_type(file_path)
        result['file_type'] = file_type
        
        if file_type == 'image':
            result['content_info'] = self._analyze_image(file_path)
        elif file_type == 'video':
            result['content_info'] = self._analyze_video(file_path)
        elif file_type == 'audio':
            result['content_info'] = self._analyze_audio(file_path)
        elif file_type == 'pdf':
            result['content_info'] = self._analyze_pdf(file_path)
        elif file_type == 'text':
            result['content_info'] = self._analyze_text(file_path)
        
        return result
    
    def _get_basic_info(self, file_path):
        """获取基本文件信息"""
        stat = os.stat(file_path)
        
        return {
            'name': os.path.basename(file_path),
            'size': stat.st_size,
            'size_human': self._format_size(stat.st_size),
            'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'extension': os.path.splitext(file_path)[1].lower(),
            'mime_type': mimetypes.guess_type(file_path)[0] or 'unknown'
        }
    
    def _get_hash_info(self, file_path):
        """获取文件哈希信息"""
        hashes = {}
        
        # MD5
        hashes['md5'] = self._calculate_hash(file_path, hashlib.md5())
        
        # SHA1
        hashes['sha1'] = self._calculate_hash(file_path, hashlib.sha1())
        
        # SHA256
        hashes['sha256'] = self._calculate_hash(file_path, hashlib.sha256())
        
        return hashes
    
    def _calculate_hash(self, file_path, hash_algorithm):
        """计算文件哈希值"""
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_algorithm.update(chunk)
        return hash_algorithm.hexdigest()
    
    def _get_file_type(self, file_path):
        """确定文件类型"""
        ext = os.path.splitext(file_path)[1].lower()
        
        for file_type, extensions in self.supported_types.items():
            if ext in extensions:
                return file_type
        
        return 'unknown'
    
    def _analyze_image(self, file_path):
        """分析图像文件"""
        try:
            with Image.open(file_path) as img:
                return {
                    'format': img.format,
                    'mode': img.mode,
                    'size': img.size,
                    'width': img.width,
                    'height': img.height,
                    'has_transparency': img.mode in ('RGBA', 'LA') or 'transparency' in img.info,
                    'color_palette': len(img.getcolors(maxcolors=256*256*256)) if img.mode == 'P' else None
                }
        except Exception as e:
            return {'error': str(e)}
    
    def _analyze_video(self, file_path):
        """分析视频文件"""
        try:
            cap = cv2.VideoCapture(file_path)
            if not cap.isOpened():
                return {'error': '无法打开视频文件'}
            
            info = {
                'fps': cap.get(cv2.CAP_PROP_FPS),
                'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'duration': 0,
                'codec': None
            }
            
            # 计算时长
            if info['fps'] > 0:
                info['duration'] = info['frame_count'] / info['fps']
            
            # 获取编解码器信息
            fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
            info['codec'] = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
            
            cap.release()
            return info
        except Exception as e:
            return {'error': str(e)}
    
    def _analyze_audio(self, file_path):
        """分析音频文件"""
        try:
            # 使用mutagen库获取音频信息（如果可用）
            try:
                from mutagen import File as MutagenFile
                audio_file = MutagenFile(file_path)
                
                if audio_file is not None:
                    info = {
                        'duration': getattr(audio_file.info, 'length', 0),
                        'bitrate': getattr(audio_file.info, 'bitrate', 0),
                        'sample_rate': getattr(audio_file.info, 'sample_rate', 0),
                        'channels': getattr(audio_file.info, 'channels', 0),
                        'format': audio_file.mime[0] if audio_file.mime else 'unknown'
                    }
                    
                    # 获取标签信息
                    tags = {}
                    for key, value in audio_file.items():
                        if isinstance(value, list) and len(value) == 1:
                            tags[key] = value[0]
                        else:
                            tags[key] = value
                    
                    info['tags'] = tags
                    return info
            except ImportError:
                pass
            
            # 如果mutagen不可用，使用基本分析
            stat = os.stat(file_path)
            return {
                'size': stat.st_size,
                'format': 'unknown',
                'note': '需要安装mutagen库获取详细信息'
            }
        except Exception as e:
            return {'error': str(e)}
    
    def _analyze_pdf(self, file_path):
        """分析PDF文件"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                info = {
                    'page_count': len(pdf_reader.pages),
                    'is_encrypted': pdf_reader.is_encrypted,
                    'has_attachments': False,
                    'metadata': {}
                }
                
                # 获取元数据
                if pdf_reader.metadata:
                    metadata = pdf_reader.metadata
                    info['metadata'] = {
                        'title': metadata.get('/Title', ''),
                        'author': metadata.get('/Author', ''),
                        'subject': metadata.get('/Subject', ''),
                        'creator': metadata.get('/Creator', ''),
                        'producer': metadata.get('/Producer', ''),
                        'creation_date': str(metadata.get('/CreationDate', '')),
                        'modification_date': str(metadata.get('/ModDate', ''))
                    }
                
                # 检查附件
                if hasattr(pdf_reader, '/Names') and '/EmbeddedFiles' in pdf_reader['/Names']:
                    info['has_attachments'] = True
                
                return info
        except Exception as e:
            return {'error': str(e)}
    
    def _analyze_text(self, file_path):
        """分析文本文件"""
        try:
            # 检测编码
            with open(file_path, 'rb') as f:
                raw_data = f.read(10240)  # 读取前10KB用于编码检测
                encoding_result = chardet.detect(raw_data)
                encoding = encoding_result['encoding']
                confidence = encoding_result['confidence']
            
            # 读取文件内容
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
            except:
                # 如果检测的编码失败，尝试常见编码
                for enc in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
                    try:
                        with open(file_path, 'r', encoding=enc) as f:
                            content = f.read()
                        encoding = enc
                        break
                    except:
                        continue
                else:
                    return {'error': '无法确定文件编码'}
            
            # 分析内容
            lines = content.splitlines()
            words = content.split()
            chars = len(content)
            
            # 统计字符类型
            chinese_chars = len([c for c in content if '\u4e00' <= c <= '\u9fff'])
            english_chars = len([c for c in content if c.isalpha() and ord(c) < 128])
            numbers = len([c for c in content if c.isdigit()])
            spaces = content.count(' ')
            
            return {
                'encoding': encoding,
                'encoding_confidence': confidence,
                'line_count': len(lines),
                'word_count': len(words),
                'char_count': chars,
                'chinese_chars': chinese_chars,
                'english_chars': english_chars,
                'numbers': numbers,
                'spaces': spaces,
                'avg_line_length': sum(len(line) for line in lines) / len(lines) if lines else 0,
                'is_empty': chars == 0
            }
        except Exception as e:
            return {'error': str(e)}
    
    def _format_size(self, size_bytes):
        """格式化文件大小"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.2f} {size_names[i]}"
    
    def batch_analyze(self, file_paths, output_path=None):
        """
        批量分析文件
        
        Args:
            file_paths: 文件路径列表
            output_path: 输出JSON文件路径（可选）
            
        Returns:
            list: 分析结果列表
        """
        results = []
        
        for file_path in file_paths:
            try:
                result = self.analyze_file(file_path)
                results.append(result)
            except Exception as e:
                results.append({
                    'file_path': file_path,
                    'error': str(e)
                })
        
        # 保存到文件
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
        
        return results
    
    def generate_report(self, analysis_results, output_path):
        """
        生成分析报告
        
        Args:
            analysis_results: 分析结果列表
            output_path: 输出报告文件路径
        """
        report_lines = []
        report_lines.append("# 文件分析报告")
        report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"分析文件数量: {len(analysis_results)}")
        report_lines.append("")
        
        total_size = 0
        file_types = {}
        
        for result in analysis_results:
            if 'basic_info' in result:
                basic_info = result['basic_info']
                total_size += basic_info['size']
                
                file_type = result.get('file_type', 'unknown')
                file_types[file_type] = file_types.get(file_type, 0) + 1
        
        report_lines.append("## 统计信息")
        report_lines.append(f"总大小: {self._format_size(total_size)}")
        report_lines.append("文件类型分布:")
        for file_type, count in file_types.items():
            report_lines.append(f"  {file_type}: {count} 个文件")
        report_lines.append("")
        
        report_lines.append("## 详细信息")
        report_lines.append("")
        
        for i, result in enumerate(analysis_results, 1):
            if 'basic_info' in result:
                basic_info = result['basic_info']
                report_lines.append(f"### {i}. {basic_info['name']}")
                report_lines.append(f"- 大小: {basic_info['size_human']}")
                report_lines.append(f"- 类型: {result.get('file_type', 'unknown')}")
                report_lines.append(f"- 修改时间: {basic_info['modified']}")
                
                # 添加特定类型信息
                if result['file_type'] == 'image' and 'content_info' in result:
                    content = result['content_info']
                    if 'width' in content:
                        report_lines.append(f"- 尺寸: {content['width']} x {content['height']}")
                        report_lines.append(f"- 格式: {content.get('format', 'unknown')}")
                
                elif result['file_type'] == 'video' and 'content_info' in result:
                    content = result['content_info']
                    if 'duration' in content:
                        minutes = int(content['duration'] // 60)
                        seconds = int(content['duration'] % 60)
                        report_lines.append(f"- 时长: {minutes}:{seconds:02d}")
                        report_lines.append(f"- 分辨率: {content.get('width', 0)} x {content.get('height', 0)}")
                
                elif result['file_type'] == 'pdf' and 'content_info' in result:
                    content = result['content_info']
                    if 'page_count' in content:
                        report_lines.append(f"- 页数: {content['page_count']}")
                        report_lines.append(f"- 是否加密: {'是' if content.get('is_encrypted') else '否'}")
                
                report_lines.append("")
        
        # 保存报告
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))

# 全局实例
_file_analyzer = None

def get_file_analyzer():
    """获取文件分析器实例"""
    global _file_analyzer
    if _file_analyzer is None:
        _file_analyzer = FileAnalyzer()
    return _file_analyzer
import os
import subprocess
import threading
from pydub import AudioSegment

def convert_audio(input_path, output_path, output_format="mp3", bitrate="192k", progress_callback=None):
    """
    转换音频文件格式
    
    Args:
        input_path: 输入音频文件路径
        output_path: 输出音频文件路径
        output_format: 输出格式 (mp3, wav, flac, aac, ogg)
        bitrate: 比特率 (如 "192k", "320k")
        progress_callback: 进度回调函数
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    try:
        # 读取音频文件
        audio = AudioSegment.from_file(input_path)
        
        if progress_callback:
            progress_callback(50)
        
        # 导出为指定格式
        if output_format.lower() == "mp3":
            audio.export(output_path, format="mp3", bitrate=bitrate)
        elif output_format.lower() == "wav":
            audio.export(output_path, format="wav")
        elif output_format.lower() == "flac":
            audio.export(output_path, format="flac")
        elif output_format.lower() == "aac":
            audio.export(output_path, format="aac", bitrate=bitrate)
        elif output_format.lower() == "ogg":
            audio.export(output_path, format="ogg")
        else:
            raise ValueError(f"不支持的输出格式: {output_format}")
        
        if progress_callback:
            progress_callback(100)
            
    except Exception as e:
        raise Exception(f"音频转换失败: {e}")

def extract_audio_from_video(video_path, audio_output_path, audio_format="mp3", progress_callback=None):
    """
    从视频文件中提取音频
    
    Args:
        video_path: 输入视频文件路径
        audio_output_path: 输出音频文件路径
        audio_format: 输出音频格式
        progress_callback: 进度回调函数
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")
    
    try:
        # 使用pydub提取音频
        video = AudioSegment.from_file(video_path)
        
        if progress_callback:
            progress_callback(50)
        
        # 导出音频
        if audio_format.lower() == "mp3":
            video.export(audio_output_path, format="mp3", bitrate="192k")
        elif audio_format.lower() == "wav":
            video.export(audio_output_path, format="wav")
        elif audio_format.lower() == "aac":
            video.export(audio_output_path, format="aac")
        else:
            raise ValueError(f"不支持的音频格式: {audio_format}")
        
        if progress_callback:
            progress_callback(100)
            
    except Exception as e:
        raise Exception(f"音频提取失败: {e}")

def merge_audio_files(audio_paths, output_path, output_format="mp3", crossfade_ms=1000):
    """
    合并多个音频文件
    
    Args:
        audio_paths: 音频文件路径列表
        output_path: 输出音频文件路径
        output_format: 输出格式
        crossfade_ms: 交叉淡入淡出时间（毫秒）
    """
    if not audio_paths:
        raise ValueError("未选择任何音频文件。")
    
    try:
        # 读取第一个音频文件
        merged_audio = AudioSegment.from_file(audio_paths[0])
        
        # 逐个合并其他音频文件
        for audio_path in audio_paths[1:]:
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"音频文件不存在: {audio_path}")
            
            audio = AudioSegment.from_file(audio_path)
            
            if crossfade_ms > 0:
                # 添加交叉淡入淡出效果
                merged_audio = merged_audio.append(audio, crossfade=crossfade_ms)
            else:
                merged_audio = merged_audio + audio
        
        # 导出合并后的音频
        if output_format.lower() == "mp3":
            merged_audio.export(output_path, format="mp3", bitrate="192k")
        elif output_format.lower() == "wav":
            merged_audio.export(output_path, format="wav")
        elif output_format.lower() == "flac":
            merged_audio.export(output_path, format="flac")
        else:
            raise ValueError(f"不支持的输出格式: {output_format}")
    
    except Exception as e:
        raise Exception(f"音频合并失败: {e}")

def split_audio(input_path, output_dir, split_duration_sec=60, output_format="mp3"):
    """
    分割音频文件
    
    Args:
        input_path: 输入音频文件路径
        output_dir: 输出目录
        split_duration_sec: 分割时长（秒）
        output_format: 输出格式
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    try:
        audio = AudioSegment.from_file(input_path)
        duration_ms = len(audio)
        split_duration_ms = split_duration_sec * 1000
        
        # 计算分割数量
        num_splits = (duration_ms + split_duration_ms - 1) // split_duration_ms
        
        base_filename = os.path.splitext(os.path.basename(input_path))[0]
        
        for i in range(num_splits):
            start_time = i * split_duration_ms
            end_time = min((i + 1) * split_duration_ms, duration_ms)
            
            split_audio = audio[start_time:end_time]
            
            output_filename = f"{base_filename}_part{i+1}.{output_format}"
            output_path = os.path.join(output_dir, output_filename)
            
            if output_format.lower() == "mp3":
                split_audio.export(output_path, format="mp3", bitrate="192k")
            elif output_format.lower() == "wav":
                split_audio.export(output_path, format="wav")
            elif output_format.lower() == "flac":
                split_audio.export(output_path, format="flac")
            else:
                raise ValueError(f"不支持的输出格式: {output_format}")
    
    except Exception as e:
        raise Exception(f"音频分割失败: {e}")

def get_audio_info(input_path):
    """
    获取音频文件信息
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"输入文件不存在: {input_path}")
    
    try:
        audio = AudioSegment.from_file(input_path)
        
        info = {
            "时长": f"{len(audio) / 1000:.2f} 秒",
            "声道数": audio.channels,
            "采样率": f"{audio.frame_rate} Hz",
            "文件大小": f"{os.path.getsize(input_path) / 1024:.2f} KB",
            "格式": os.path.splitext(input_path)[1][1:].upper()
        }
        
        return info
    except Exception as e:
        raise Exception(f"获取音频信息失败: {e}")
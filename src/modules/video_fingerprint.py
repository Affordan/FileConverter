import cv2
import numpy as np
from PIL import Image

def generate_fingerprint(video_path, output_path, sample_rate_hz=1.0, progress_callback=None):
    """
    生成电影指纹（时间轴压缩图像）。
    
    [优化版：使用 'set' 方法跳帧解码，极大提升速度]
    [修正版：水平拼接 (horizontal) 像素列，生成宽图]
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"无法打开视频文件: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) # 获取视频高度
    
    # 计算采样间隔
    frame_interval = max(1, int(fps / sample_rate_hz))
    # 计算我们实际需要处理的总帧数
    total_samples = total_frames // frame_interval
    
    print(f"视频信息: FPS={fps}, 总帧数={total_frames}")
    print(f"采样率: {sample_rate_hz} Hz, 采样间隔: {frame_interval} 帧, 总采样数: {total_samples}")

    pixel_columns = []
    
    if total_samples == 0:
        cap.release()
        raise Exception("视频太短或采样率太低，无法采样。")

    for i in range(total_samples):
        # 1. (关键优化) 计算并跳转到目标帧
        frame_index = i * frame_interval
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        
        ret, frame = cap.read()
        if not ret:
            # 如果 seek 失败或读取失败，提前结束
            break
        
        # 2. 提取垂直中心像素列 (OpenCV 是 BGR 格式)
        center_x = frame.shape[1] // 2
        center_column = frame[:, center_x]  # shape (height, 3)
        
        # 3. BGR 转换为 RGB (Pillow 需要 RGB)
        # 重塑为 (height, 1, 3) 以便 cvtColor 正确工作
        rgb_column = cv2.cvtColor(center_column.reshape(height, 1, 3), cv2.COLOR_BGR2RGB)
        
        # 4. 【修改】不再压平，直接添加 (height, 1, 3) 形状的数组
        pixel_columns.append(rgb_column)
        
        # 5. 报告进度 (回调现在传递 采样数 和 预览帧)
        if progress_callback:
            # 传递 (当前采样数, 总采样数, 当前帧画面)
            progress_callback(i + 1, total_samples, frame)
            
    cap.release()

    if not pixel_columns:
        raise Exception("未提取到任何像素列。")

    # 6. 【修改】使用 np.hstack (Horizontal Stack) 水平拼接
    # pixel_columns 是一个 (height, 1, 3) 数组的列表
    # hstack 会将它们沿着第二个维度 (列) 拼接
    # 最终形状为 (height, num_columns, 3)
    try:
        fingerprint_array = np.hstack(pixel_columns)
    except ValueError as e:
        # 如果视频帧高度不一致（罕见）会导致 hstack 失败
        raise Exception(f"Numpy 拼接失败: {e}. 视频帧尺寸可能不一致。")

    # 7. 转换为 PIL 图像并保存
    try:
        # fromarray 会正确处理 (height, width, 3) 形状
        fingerprint_image = Image.fromarray(fingerprint_array.astype('uint8'), 'RGB')
        fingerprint_image.save(output_path)
        print(f"电影指纹生成成功: {output_path}")
    except Exception as e:
        raise Exception(f"保存指纹图像失败: {e}")
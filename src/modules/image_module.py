from PIL import Image

def convert_images_to_pdf(image_paths, output_pdf_path):
    """
    批量将图像文件转换为一个 PDF 文件，图像顺序由列表顺序决定。
    :param image_paths: 排序后的图像文件路径列表
    :param output_pdf_path: 输出的 PDF 文件路径
    """
    if not image_paths:
        raise ValueError("未选择任何图像文件。")
    
    pil_images = []
    try:
        # 转换所有图像为 'RGB' 模式以确保兼容性
        for path in image_paths:
            img = Image.open(path).convert('RGB')
            pil_images.append(img)
    except Exception as e:
        raise Exception(f"打开图像文件失败: {e}")

    if not pil_images:
        raise Exception("无法处理任何图像文件。")

    first_image = pil_images[0]
    rest_images = pil_images[1:]
    
    try:
        first_image.save(
            output_pdf_path, 
            save_all=True, 
            append_images=rest_images,
            resolution=100.0  # 设置标准分辨率
        )
    except Exception as e:
        raise Exception(f"保存 PDF 失败: {e}")
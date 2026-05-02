#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量图片水印工具
支持设置水印文字、透明度、位置、字号
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional

from PIL import Image, ImageDraw, ImageFont


SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}


def get_text_dimensions(text: str, font: ImageFont.FreeTypeFont) -> Tuple[int, int]:
    """计算文本尺寸"""
    bbox = font.getbbox(text)
    if bbox:
        return bbox[2] - bbox[0], bbox[3] - bbox[1]
    return 0, 0


def calculate_position(
    position: str,
    img_width: int,
    img_height: int,
    text_width: int,
    text_height: int,
    padding: int = 20
) -> Tuple[int, int]:
    """计算水印位置坐标"""
    positions = {
        'top-left': (padding, padding),
        'top-center': ((img_width - text_width) // 2, padding),
        'top-right': (img_width - text_width - padding, padding),
        'center': ((img_width - text_width) // 2, (img_height - text_height) // 2),
        'bottom-left': (padding, img_height - text_height - padding),
        'bottom-center': ((img_width - text_width) // 2, img_height - text_height - padding),
        'bottom-right': (img_width - text_width - padding, img_height - text_height - padding),
    }
    return positions.get(position, positions['bottom-right'])


def add_watermark(
    input_path: str,
    output_path: str,
    text: str,
    font_size: int,
    opacity: float,
    position: str,
    font_path: Optional[str] = None
) -> Tuple[bool, str]:
    """
    给单张图片添加水印
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        text: 水印文字
        font_size: 字体大小
        opacity: 透明度 (0.0 - 1.0)
        position: 位置
        font_path: 字体文件路径（可选）
    
    Returns:
        (是否成功, 错误信息) - 如果成功，错误信息为空字符串
    """
    try:
        # 打开图片
        with Image.open(input_path) as img:
            img = img.convert('RGBA')
            width, height = img.size
            
            # 创建透明图层
            watermark = Image.new('RGBA', img.size, (255, 255, 255, 0))
            draw = ImageDraw.Draw(watermark)
            
            # 加载字体
            try:
                if font_path and os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, font_size)
                else:
                    # 尝试使用系统默认字体
                    try:
                        font = ImageFont.truetype("arial.ttf", font_size)
                    except (IOError, OSError):
                        # 尝试使用其他常见字体
                        try:
                            font = ImageFont.truetype("msyh.ttc", font_size)  # 微软雅黑
                        except (IOError, OSError):
                            try:
                                font = ImageFont.truetype("simhei.ttf", font_size)  # 黑体
                            except (IOError, OSError):
                                font = ImageFont.load_default()
            except Exception:
                font = ImageFont.load_default()
            
            # 计算文本尺寸
            text_width, text_height = get_text_dimensions(text, font)
            
            # 计算位置
            x, y = calculate_position(position, width, height, text_width, text_height)
            
            # 计算透明度
            alpha = int(opacity * 255)
            color = (255, 255, 255, alpha)  # 默认白色
            
            # 绘制水印
            draw.text((x, y), text, font=font, fill=color)
            
            # 合并图层
            combined = Image.alpha_composite(img, watermark)
            
            # 保存
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # 转换模式并保存
            if combined.mode == 'RGBA':
                if output_path.lower().endswith('.png'):
                    combined.save(output_path, 'PNG')
                else:
                    # 对于JPG等格式，需要转换为RGB
                    rgb_image = combined.convert('RGB')
                    rgb_image.save(output_path, quality=95)
            else:
                combined.save(output_path)
            
            return True, ""
            
    except Exception as e:
        error_msg = str(e)
        print(f"  错误: {error_msg}")
        return False, error_msg


def is_image_file(file_path: str) -> bool:
    """检查文件是否为图片"""
    ext = os.path.splitext(file_path)[1].lower()
    return ext in SUPPORTED_EXTENSIONS


def get_image_files(directory: str) -> List[str]:
    """获取目录下所有图片文件"""
    image_files = []
    if not os.path.exists(directory):
        return image_files
    
    for root, _, files in os.walk(directory):
        for file in files:
            if is_image_file(file):
                full_path = os.path.join(root, file)
                image_files.append(full_path)
    
    return image_files


def log_failure(log_path: str, file_path: str, error: str):
    """记录处理失败的文件"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {file_path}: {error}\n"
    
    try:
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    except Exception as e:
        print(f"警告: 无法写入日志文件: {str(e)}")


def main():
    parser = argparse.ArgumentParser(
        description='批量图片水印工具 - 给目录中的图片添加文字水印',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
位置选项:
  top-left      左上角
  top-center    顶部居中
  top-right     右上角
  center        居中
  bottom-left   左下角
  bottom-center 底部居中
  bottom-right  右下角 (默认)

示例:
  python watermark_tool.py -i ./input -o ./output -t "我的水印"
  python watermark_tool.py -i ./input -o ./output -t "水印" --opacity 0.3 --position center --font-size 36
        '''
    )
    
    parser.add_argument('-i', '--input', required=True, help='输入目录路径')
    parser.add_argument('-o', '--output', required=True, help='输出目录路径')
    parser.add_argument('-t', '--text', required=True, help='水印文字')
    parser.add_argument('--opacity', type=float, default=0.3, help='透明度 (0.0-1.0, 默认: 0.3)')
    parser.add_argument('--position', type=str, default='bottom-right',
                        choices=['top-left', 'top-center', 'top-right',
                                 'center',
                                 'bottom-left', 'bottom-center', 'bottom-right'],
                        help='水印位置 (默认: bottom-right)')
    parser.add_argument('--font-size', type=int, default=24, help='字体大小 (默认: 24)')
    parser.add_argument('--font', type=str, help='字体文件路径 (可选)')
    parser.add_argument('--log', type=str, default='failed_images.log', help='错误日志文件路径 (默认: failed_images.log)')
    
    args = parser.parse_args()
    
    # 验证参数
    if not os.path.exists(args.input):
        print(f"错误: 输入目录不存在: {args.input}")
        sys.exit(1)
    
    if not os.path.isdir(args.input):
        print(f"错误: 输入路径不是目录: {args.input}")
        sys.exit(1)
    
    if args.opacity < 0.0 or args.opacity > 1.0:
        print("错误: 透明度必须在 0.0 到 1.0 之间")
        sys.exit(1)
    
    if args.font_size < 1:
        print("错误: 字体大小必须大于 0")
        sys.exit(1)
    
    # 创建输出目录
    if not os.path.exists(args.output):
        os.makedirs(args.output)
    
    # 获取所有图片文件
    image_files = get_image_files(args.input)
    
    if not image_files:
        print(f"在目录 {args.input} 中未找到支持的图片文件")
        print(f"支持的格式: {', '.join(SUPPORTED_EXTENSIONS)}")
        sys.exit(0)
    
    print(f"找到 {len(image_files)} 张图片")
    print(f"水印文字: {args.text}")
    print(f"透明度: {args.opacity}")
    print(f"位置: {args.position}")
    print(f"字体大小: {args.font_size}")
    print("-" * 50)
    
    # 清空旧的错误日志
    if os.path.exists(args.log):
        try:
            os.remove(args.log)
        except Exception:
            pass
    
    # 处理图片
    success_count = 0
    fail_count = 0
    
    for i, input_path in enumerate(image_files, 1):
        # 计算相对路径以保持目录结构
        rel_path = os.path.relpath(input_path, args.input)
        output_path = os.path.join(args.output, rel_path)
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        print(f"[{i}/{len(image_files)}] 处理: {os.path.basename(input_path)}")
        
        success, error_msg = add_watermark(
            input_path=input_path,
            output_path=output_path,
            text=args.text,
            font_size=args.font_size,
            opacity=args.opacity,
            position=args.position,
            font_path=args.font
        )
        
        if success:
            print(f"  成功: {os.path.basename(output_path)}")
            success_count += 1
        else:
            log_failure(args.log, input_path, error_msg)
            print(f"  失败: 已记录到 {args.log}")
            fail_count += 1
    
    print("-" * 50)
    print(f"处理完成!")
    print(f"成功: {success_count} 张")
    print(f"失败: {fail_count} 张")
    
    if fail_count > 0:
        print(f"失败的图片已记录到: {os.path.abspath(args.log)}")


if __name__ == '__main__':
    main()

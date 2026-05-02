#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成测试图片用于验证水印工具
"""

import os
from PIL import Image, ImageDraw, ImageFont


def create_test_image(filename, size, color, text):
    """创建一张测试图片"""
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    
    # 绘制一些简单的图形
    draw.rectangle([20, 20, size[0]-20, size[1]-20], outline='white', width=3)
    draw.line([0, 0, size[0], size[1]], fill='gray', width=2)
    draw.line([0, size[1], size[0], 0], fill='gray', width=2)
    
    # 保存
    if filename.endswith('.jpg') or filename.endswith('.jpeg'):
        img.save(filename, 'JPEG', quality=95)
    elif filename.endswith('.png'):
        img.save(filename, 'PNG')
    elif filename.endswith('.bmp'):
        img.save(filename, 'BMP')
    elif filename.endswith('.gif'):
        img.save(filename, 'GIF')
    print(f"已创建: {filename}")


def create_corrupted_image(filename):
    """创建一个损坏的图片文件（不是有效的图片格式）"""
    with open(filename, 'wb') as f:
        # 写入一些无效的数据
        f.write(b'This is not a valid image file')
    print(f"已创建损坏图片: {filename}")


def create_text_file(filename, content):
    """创建一个文本文件（非图片）"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"已创建文本文件: {filename}")


def main():
    # 创建测试目录
    test_dir = 'test_input'
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
    
    print("=" * 50)
    print("正在生成测试图片...")
    print("=" * 50)
    
    # 创建不同格式的测试图片
    create_test_image(
        os.path.join(test_dir, 'image1.jpg'),
        (600, 400),
        (50, 100, 150),
        '测试图片1 (JPG)'
    )
    
    create_test_image(
        os.path.join(test_dir, 'image2.png'),
        (800, 600),
        (150, 50, 100),
        '测试图片2 (PNG)'
    )
    
    create_test_image(
        os.path.join(test_dir, 'image3.bmp'),
        (400, 300),
        (100, 150, 50),
        '测试图片3 (BMP)'
    )
    
    # 创建非图片文件
    create_text_file(
        os.path.join(test_dir, 'readme.txt'),
        '这是一个非图片文件，应该被水印工具跳过。\n'
        '包含的图片格式：jpg, png, bmp\n'
        '测试时间：2026-05-02'
    )
    
    print("\n" + "=" * 50)
    print("测试文件创建完成！")
    print("=" * 50)
    
    # 列出目录内容
    print(f"\n{test_dir} 目录内容:")
    for f in os.listdir(test_dir):
        file_path = os.path.join(test_dir, f)
        if os.path.isfile(file_path):
            size = os.path.getsize(file_path)
            print(f"  - {f} ({size} bytes)")


if __name__ == '__main__':
    main()

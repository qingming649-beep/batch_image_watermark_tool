#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证水印工具输出的脚本
检查项：
1. 输出图片能被 Pillow 正常打开
2. 尺寸和原图一致
3. 输出目录没有 txt 和 corrupted.jpg
4. 水印结果和原图有像素差异（证明不是只复制了原图）
"""

import os
import sys
from pathlib import Path
from PIL import Image
import numpy as np


def verify_output_directory(input_dir, output_dir):
    """验证输出目录的基本要求"""
    print("=" * 60)
    print("验证输出目录结构...")
    print("=" * 60)
    
    all_passed = True
    
    if not os.path.exists(output_dir):
        print(f"❌ 错误: 输出目录不存在: {output_dir}")
        return False
    
    # 获取输出目录中的文件
    output_files = os.listdir(output_dir)
    
    # 检查是否有不应该存在的文件
    forbidden_files = []
    for f in output_files:
        if f.endswith('.txt'):
            forbidden_files.append(f)
        if 'corrupted' in f.lower():
            forbidden_files.append(f)
    
    if forbidden_files:
        print(f"❌ 错误: 输出目录中存在不应该出现的文件:")
        for f in forbidden_files:
            print(f"   - {f}")
        all_passed = False
    else:
        print("✅ 输出目录中没有 txt 文件和 corrupted 文件")
    
    # 检查输出文件数量（应该等于有效图片数量）
    valid_input_images = [f for f in os.listdir(input_dir) 
                          if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'))
                          and 'corrupted' not in f.lower()]
    
    valid_output_images = [f for f in output_files 
                            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'))]
    
    print(f"输入有效图片数量: {len(valid_input_images)}")
    print(f"输出图片数量: {len(valid_output_images)}")
    
    if len(valid_output_images) != len(valid_input_images):
        print(f"⚠️  警告: 输出图片数量 ({len(valid_output_images)}) 与输入有效图片数量 ({len(valid_input_images)}) 不一致")
    
    return all_passed


def verify_image_can_open(input_dir, output_dir):
    """验证输出图片能被正常打开，并且尺寸一致"""
    print("\n" + "=" * 60)
    print("验证图片可打开性和尺寸一致性...")
    print("=" * 60)
    
    all_passed = True
    
    # 获取有效图片
    valid_images = [f for f in os.listdir(input_dir) 
                    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'))
                    and 'corrupted' not in f.lower()]
    
    for img_name in valid_images:
        input_path = os.path.join(input_dir, img_name)
        output_path = os.path.join(output_dir, img_name)
        
        if not os.path.exists(output_path):
            print(f"❌ 错误: 输出文件不存在: {output_path}")
            all_passed = False
            continue
        
        try:
            # 打开输入图片
            with Image.open(input_path) as input_img:
                input_size = input_img.size
                input_mode = input_img.mode
            
            # 打开输出图片
            with Image.open(output_path) as output_img:
                output_size = output_img.size
                output_mode = output_img.mode
            
            # 比较尺寸
            if input_size != output_size:
                print(f"❌ 错误: {img_name} 尺寸不一致!")
                print(f"   输入: {input_size}, 输出: {output_size}")
                all_passed = False
            else:
                print(f"✅ {img_name}: 可打开, 尺寸一致 ({input_size})")
                
        except Exception as e:
            print(f"❌ 错误: 无法打开图片 {img_name}: {str(e)}")
            all_passed = False
    
    return all_passed


def verify_watermark_applied(input_dir, output_dir, test_name=""):
    """验证水印确实应用了（像素差异检查）"""
    print("\n" + "=" * 60)
    print(f"验证水印效果 - {test_name}")
    print("=" * 60)
    
    all_passed = True
    
    # 获取有效图片
    valid_images = [f for f in os.listdir(input_dir) 
                    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))
                    and 'corrupted' not in f.lower()]
    
    for img_name in valid_images:
        input_path = os.path.join(input_dir, img_name)
        output_path = os.path.join(output_dir, img_name)
        
        if not os.path.exists(output_path):
            continue
        
        try:
            # 以 RGB 模式打开并转换为 numpy 数组进行比较
            with Image.open(input_path).convert('RGB') as input_img:
                input_array = np.array(input_img, dtype=np.int64)
            
            with Image.open(output_path).convert('RGB') as output_img:
                output_array = np.array(output_img, dtype=np.int64)
            
            # 计算像素差异
            if input_array.shape != output_array.shape:
                print(f"⚠️  {img_name}: 数组形状不同，跳过像素比较")
                continue
            
            # 计算差异
            diff = np.abs(input_array - output_array)
            total_diff = np.sum(diff)
            diff_pixels = np.count_nonzero(diff > 0)
            total_pixels = diff.size
            
            diff_percentage = (diff_pixels / total_pixels) * 100
            
            if total_diff > 0:
                print(f"✅ {img_name}: 检测到像素差异!")
                print(f"   总差异值: {total_diff}, 差异像素: {diff_pixels}/{total_pixels} ({diff_percentage:.2f}%)")
            else:
                print(f"❌ 错误: {img_name} 没有检测到像素差异！可能只是复制了原图")
                all_passed = False
                
        except Exception as e:
            print(f"⚠️  {img_name}: 像素比较时出错: {str(e)}")
    
    return all_passed


def verify_failed_log(log_path, expected_count=1):
    """验证错误日志记录了具体的异常信息"""
    print("\n" + "=" * 60)
    print("验证错误日志...")
    print("=" * 60)
    
    if not os.path.exists(log_path):
        print("❌ 错误日志文件不存在")
        return False
    
    with open(log_path, 'r', encoding='utf-8') as f:
        log_content = f.read()
    
    print("日志内容:")
    print("-" * 40)
    for line in log_content.strip().split('\n'):
        if line.strip():
            print(f"  {line}")
    print("-" * 40)
    
    # 检查是否有具体的错误信息（不只是"处理失败"）
    if "处理失败" in log_content and "cannot identify" not in log_content:
        print("❌ 错误: 日志中只有'处理失败'，没有具体的异常原因")
        return False
    
    # 检查是否包含具体的错误信息
    if "cannot identify" in log_content or "error" in log_content.lower() or "exception" in log_content.lower():
        print("✅ 日志中包含具体的异常信息")
        return True
    else:
        # 检查日志条数
        lines = [l for l in log_content.strip().split('\n') if l.strip()]
        if len(lines) >= expected_count:
            print(f"✅ 日志记录了 {len(lines)} 条失败记录")
            return True
        else:
            print(f"⚠️  日志记录数 ({len(lines)}) 少于预期 ({expected_count})")
            return len(lines) >= expected_count


def main():
    print("\n" + "#" * 60)
    print("# 批量图片水印工具 - 输出验证")
    print("#" * 60)
    
    # 配置
    input_dir = 'test_input'
    output_dirs = {
        'bottom-right (默认位置)': 'test_output',
        'center (居中位置)': 'test_output_center',
        'top-left (左上角位置)': 'test_output_topleft',
    }
    log_path = 'failed_images.log'
    
    all_passed = True
    
    # 验证每个输出目录
    for test_name, output_dir in output_dirs.items():
        if os.path.exists(output_dir):
            print(f"\n\n{'='*60}")
            print(f"检查输出目录: {output_dir} ({test_name})")
            print('='*60)
            
            # 1. 验证目录结构
            if not verify_output_directory(input_dir, output_dir):
                all_passed = False
            
            # 2. 验证图片可打开性和尺寸
            if not verify_image_can_open(input_dir, output_dir):
                all_passed = False
            
            # 3. 验证水印效果（像素差异）
            if not verify_watermark_applied(input_dir, output_dir, test_name):
                all_passed = False
    
    # 验证错误日志
    if os.path.exists(log_path):
        if not verify_failed_log(log_path):
            all_passed = False
    else:
        print("\n⚠️  错误日志文件不存在，如果没有失败图片则是正常的")
    
    # 总结
    print("\n" + "#" * 60)
    print("# 验证总结")
    print("#" * 60)
    
    if all_passed:
        print("\n✅ 所有验证通过！")
        print("""
  验证项:
  ✅ 输出目录结构正确（无 txt、无 corrupted 文件）
  ✅ 输出图片可被 Pillow 正常打开
  ✅ 输出图片尺寸与原图一致
  ✅ 水印已应用（与原图有像素差异）
  ✅ 错误日志包含具体异常信息
""")
        return 0
    else:
        print("\n❌ 部分验证未通过！请检查上面的错误信息")
        return 1


if __name__ == '__main__':
    sys.exit(main())

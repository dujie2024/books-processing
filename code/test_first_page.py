#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：只处理第一讲的第一页
用于快速测试优化效果
"""

import os
import sys
import time

# 设置控制台输出编码为UTF-8，避免中文乱码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
import easyocr
import fitz  # PyMuPDF

# 导入主程序的函数
from process_pdfs import (
    get_ocr_reader,
    detect_answer_boxes,
    expand_region_for_content,
    erase_leaked_answers,
    process_single_page
)

def test_first_page():
    """测试第一讲的第一页"""
    
    pdf_path = Path("高中物理讲义  教师版/秋季第1讲：打点计时器及推论应用 (1).pdf")
    output_dir = Path("test_output")
    
    if not pdf_path.exists():
        print(f"错误: PDF文件不存在 {pdf_path}")
        return
    
    print("="*60)
    print("测试：第一讲第一页处理")
    print("="*60)
    
    # 创建输出目录
    original_dir = output_dir / "original"
    processed_dir = output_dir / "processed"
    original_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # 提取第一页
    print("\n1. 提取PDF第一页...")
    start_time = time.time()
    
    doc = fitz.open(pdf_path)
    page = doc[0]  # 只取第一页
    mat = fitz.Matrix(200/72, 200/72)
    pix = page.get_pixmap(matrix=mat)
    
    img_path = original_dir / "page_1.png"
    pix.save(str(img_path))
    doc.close()
    
    extract_time = time.time() - start_time
    print(f"   ✅ 第一页已提取 ({extract_time:.2f}秒)")
    
    # 处理第一页
    print("\n2. 处理第一页...")
    start_time = time.time()
    
    output_path = processed_dir / "page_1_processed.png"
    process_single_page(str(img_path), str(output_path), prev_page_had_bottom_box=False)
    
    process_time = time.time() - start_time
    print(f"   ✅ 第一页已处理 ({process_time:.2f}秒)")
    
    # 统计信息
    print("\n" + "="*60)
    print("处理完成！")
    print("="*60)
    print(f"提取时间: {extract_time:.2f}秒")
    print(f"处理时间: {process_time:.2f}秒")
    print(f"总耗时: {extract_time + process_time:.2f}秒")
    print(f"\n原始图片: {img_path}")
    print(f"处理后图片: {output_path}")
    print("\n请打开图片查看效果！")
    print("="*60)

if __name__ == '__main__':
    test_first_page()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF答案隐藏处理系统
自动将教师版PDF转换为学生版PDF，隐藏答案和解析内容
"""

import os
import sys
import argparse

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

# 全局OCR识别器
_ocr_reader = None

def get_ocr_reader():
    """获取OCR识别器（单例模式）"""
    global _ocr_reader
    if _ocr_reader is None:
        print("初始化OCR识别器（GPU加速）...")
        _ocr_reader = easyocr.Reader(['ch_sim'], gpu=True)
    return _ocr_reader

def pdf_to_images(pdf_path, output_dir, dpi=200):
    """将PDF转换为图片"""
    print(f"正在提取PDF页面: {pdf_path}")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    doc = fitz.open(pdf_path)
    image_paths = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        mat = fitz.Matrix(dpi/72, dpi/72)
        pix = page.get_pixmap(matrix=mat)
        
        img_path = output_dir / f"page_{page_num + 1}.png"
        pix.save(str(img_path))
        image_paths.append(str(img_path))
        print(f"  页面 {page_num + 1}/{len(doc)} 已提取")
    
    doc.close()
    return image_paths

def verify_box_with_ocr(image, box):
    """使用OCR验证框内是否包含"答案"或"解析"关键词"""
    x, y, w, h = box
    roi = image[y:y+h, x:x+w]
    
    try:
        reader = get_ocr_reader()
        results = reader.readtext(roi)
        
        for (bbox, text, prob) in results:
            if '答案' in text or '解析' in text:
                return True
    except:
        pass
    
    return False

def detect_answer_boxes(image_path):
    """检测答案框（三重验证：颜色+尺寸+OCR）"""
    # 使用imdecode处理中文路径
    img = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 颜色检测：深灰色背景
    _, binary = cv2.threshold(img_gray, 120, 255, cv2.THRESH_BINARY_INV)
    
    # 查找轮廓
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    boxes = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        
        # 尺寸过滤：80-200px宽，30-60px高
        if 80 < w < 200 and 30 < h < 60:
            # 宽高比过滤
            if w / h > 1.5:
                # OCR验证
                if verify_box_with_ocr(img, (x, y, w, h)):
                    boxes.append((x, y, w, h))
    
    return boxes

def detect_next_question_boundary(image, y_start, max_scan_height=800):
    """OCR检测下一题边界（物理讲义版本）"""
    try:
        width, height = image.size
        scan_end = min(y_start + max_scan_height, height)
        
        # 裁剪扫描区域
        scan_region = image.crop((0, y_start, width, scan_end))
        
        # OCR识别
        reader = get_ocr_reader()
        results = reader.readtext(np.array(scan_region))
        
        next_question_y = None
        
        # 查找下一题标题 - 物理讲义格式：【例题1、题版】【例题2、题版】等
        for (bbox, text, prob) in results:
            # 检测"例题"关键词
            if '例题' in text or '题版' in text:
                # 获取检测到的文本位置，向上留30px余量
                next_question_y = y_start + int(bbox[0][1]) - 30
                print(f"    OCR检测到下一题标志: '{text}' at y={next_question_y}")
                break
        
        return next_question_y
        
    except Exception as e:
        print(f"    OCR边界检测失败: {e}")
    
    return None

def expand_region_for_content(image, box, page_height):
    """智能扩展区域（OCR检测例题边界）"""
    x, y, w, h = box
    page_width = image.size[0]
    
    # 扩展宽度：从答案框左边缘到页面右边缘（覆盖整个答案和解析区域）
    expanded_x = x
    expanded_w = page_width - x
    
    # 检查是否是底部框（跨页处理）- 只有最后300px才算底部
    is_bottom = (y > page_height - 300)
    
    if is_bottom:
        # 底部框：扩展到页面底部
        expanded_h = page_height - y
        print(f"    底部框，扩展到页面底部: {expanded_h}px")
        return (expanded_x, y, expanded_w, expanded_h)
    
    # 尝试OCR检测下一题边界
    boundary = detect_next_question_boundary(image, y + h)
    
    if boundary:
        # 找到下一题：精确扩展到下一题之前
        expanded_h = boundary - y
        print(f"    OCR检测到边界，扩展高度: {expanded_h}px")
    else:
        # 未找到下一题：使用保守值
        is_top = (y < 800)
        max_height = 300 if is_top else 500
        content_height = min(800, page_height - (y + h))
        expanded_h = h + min(content_height, max_height)
        print(f"    未检测到边界，使用保守值: {expanded_h}px")
    
    return (expanded_x, y, expanded_w, expanded_h)

def erase_leaked_answers(image):
    """后处理：擦除泄露的答案关键词"""
    try:
        reader = get_ocr_reader()
        results = reader.readtext(np.array(image))
        
        keywords = ['故选', '答案选', '因此选', '正确答案是', '应选']
        draw = ImageDraw.Draw(image)
        
        erased_count = 0
        for (bbox, text, prob) in results:
            if any(kw in text for kw in keywords):
                x1, y1 = int(bbox[0][0]), int(bbox[0][1])
                x2, y2 = int(bbox[2][0]), int(bbox[2][1])
                
                # 扩大范围覆盖选项字母
                draw.rectangle([x1-10, y1-5, x2+50, y2+5], fill='white')
                erased_count += 1
        
        if erased_count > 0:
            print(f"    擦除了 {erased_count} 个泄露的答案关键词")
    
    except Exception as e:
        print(f"    后处理擦除失败: {e}")

def process_single_page(image_path, output_path, prev_page_had_bottom_box=False):
    """处理单个页面"""
    # 使用imdecode处理中文路径
    img_cv = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    img_pil = Image.open(image_path)
    height, width = img_cv.shape[:2]
    
    # 如果上一页有底部框，当前页顶部自动覆盖
    if prev_page_had_bottom_box:
        draw = ImageDraw.Draw(img_pil)
        draw.rectangle([0, 0, width, 300], fill='white')
        print(f"  跨页处理：覆盖顶部300px")
    
    # 检测答案框
    boxes = detect_answer_boxes(image_path)
    print(f"  检测到 {len(boxes)} 个答案框")
    
    if boxes:
        draw = ImageDraw.Draw(img_pil)
        
        for i, box in enumerate(boxes):
            print(f"  处理答案框 {i+1}/{len(boxes)}")
            expanded_box = expand_region_for_content(img_pil, box, height)
            x, y, w, h = expanded_box
            
            # 覆盖区域
            draw.rectangle([x, y, x+w, y+h], fill='white')
    
    # 后处理擦除
    erase_leaked_answers(img_pil)
    
    # 检查是否有底部框
    has_bottom_box = any(box[1] > height - 800 for box in boxes)
    
    # 保存处理后的图片
    img_pil.save(output_path)
    
    return has_bottom_box

def images_to_pdf(image_paths, output_pdf):
    """将图片转换为PDF"""
    print(f"正在生成PDF: {output_pdf}")
    
    images = [Image.open(img_path).convert('RGB') for img_path in image_paths]
    
    if images:
        images[0].save(
            output_pdf,
            save_all=True,
            append_images=images[1:],
            resolution=200.0,
            quality=95
        )
    
    print(f"PDF生成完成: {output_pdf}")

def process_single_pdf(pdf_path, output_dir="output", student_dir="学生版"):
    """处理单个PDF文件"""
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        print(f"错误: 文件不存在 {pdf_path}")
        return
    
    # 检查是否是教师版PDF（文件名包含"(教师版)"或在"教师版"目录下）
    is_teacher_version = "(教师版)" in pdf_path.name or "教师版" in str(pdf_path.parent)
    
    if not is_teacher_version:
        print(f"警告: 不是教师版PDF，跳过: {pdf_path.name}")
        return
    
    print(f"\n{'='*60}")
    print(f"处理PDF: {pdf_path.name}")
    print(f"{'='*60}")
    
    # 创建输出目录
    pdf_output_dir = Path(output_dir) / pdf_path.stem
    original_dir = pdf_output_dir / "original_images"
    processed_dir = pdf_output_dir / "processed_images"
    
    # 步骤1: PDF转图片
    image_paths = pdf_to_images(pdf_path, original_dir)
    
    # 步骤2: 处理每个页面
    processed_paths = []
    prev_page_had_bottom_box = False
    
    for i, img_path in enumerate(image_paths):
        print(f"\n处理页面 {i+1}/{len(image_paths)}")
        output_path = processed_dir / f"page_{i+1}.png"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        has_bottom_box = process_single_page(img_path, output_path, prev_page_had_bottom_box)
        processed_paths.append(str(output_path))
        prev_page_had_bottom_box = has_bottom_box
    
    # 步骤3: 生成学生版PDF
    if "(教师版)" in pdf_path.name:
        student_pdf_name = pdf_path.name.replace("(教师版)", "(学生版)")
    else:
        # 如果文件名中没有"(教师版)"，在扩展名前添加"(学生版)"
        student_pdf_name = pdf_path.stem + " (学生版)" + pdf_path.suffix
    
    student_pdf_path = Path(student_dir) / student_pdf_name
    student_pdf_path.parent.mkdir(parents=True, exist_ok=True)
    
    images_to_pdf(processed_paths, student_pdf_path)
    
    print(f"\n{'='*60}")
    print(f"处理完成: {student_pdf_name}")
    print(f"{'='*60}\n")

def process_all_pdfs(teacher_dir="教师版", output_dir="output", student_dir="学生版"):
    """批量处理所有PDF"""
    teacher_path = Path(teacher_dir)
    
    if not teacher_path.exists():
        print(f"错误: 目录不存在 {teacher_dir}")
        return
    
    pdf_files = list(teacher_path.glob("*.pdf"))
    # 如果目录名包含"教师版"，处理所有PDF；否则只处理文件名包含"(教师版)"的PDF
    if "教师版" in str(teacher_path):
        # 目录本身就是教师版目录，处理所有PDF
        pass
    else:
        # 只处理文件名包含"(教师版)"的PDF
        pdf_files = [f for f in pdf_files if "(教师版)" in f.name]
    
    print(f"\n找到 {len(pdf_files)} 个PDF文件")
    
    for i, pdf_file in enumerate(pdf_files):
        print(f"\n[{i+1}/{len(pdf_files)}] 开始处理...")
        process_single_pdf(pdf_file, output_dir, student_dir)

def main():
    parser = argparse.ArgumentParser(description='PDF答案隐藏处理系统')
    parser.add_argument('--file', type=str, help='处理单个PDF文件')
    parser.add_argument('--all', action='store_true', help='批量处理所有PDF')
    parser.add_argument('--dir', type=str, default='教师版', help='PDF文件目录（默认：教师版）')
    
    args = parser.parse_args()
    
    if args.file:
        process_single_pdf(args.file)
    elif args.all:
        process_all_pdfs(teacher_dir=args.dir)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()

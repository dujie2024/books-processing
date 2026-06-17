#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF移动脚本
将output目录中生成的学生版PDF移动到统一的学生版文件夹
"""

import os
import shutil
from pathlib import Path

def move_pdfs_to_folder(output_dir="output", target_dir="学生版"):
    """将所有学生版PDF移动到统一文件夹"""
    output_path = Path(output_dir)
    target_path = Path(target_dir)
    
    # 创建目标目录
    target_path.mkdir(parents=True, exist_ok=True)
    
    if not output_path.exists():
        print(f"错误: 输出目录不存在 {output_dir}")
        return
    
    # 查找所有学生版PDF
    moved_count = 0
    
    for pdf_folder in output_path.iterdir():
        if pdf_folder.is_dir():
            # 查找学生版PDF
            for pdf_file in pdf_folder.glob("*学生版*.pdf"):
                target_file = target_path / pdf_file.name
                
                print(f"移动: {pdf_file.name}")
                shutil.copy2(pdf_file, target_file)
                moved_count += 1
    
    print(f"\n✅ 完成! 共移动 {moved_count} 个PDF文件到 {target_dir}/")

if __name__ == '__main__':
    move_pdfs_to_folder()

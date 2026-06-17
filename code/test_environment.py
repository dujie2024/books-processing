#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境测试脚本
验证所有依赖是否正确安装
"""

import sys

def test_imports():
    """测试所有必需的库是否可以导入"""
    print("="*60)
    print("环境测试 - 检查依赖库")
    print("="*60)
    
    tests = [
        ("cv2", "OpenCV"),
        ("numpy", "NumPy"),
        ("PIL", "Pillow"),
        ("easyocr", "EasyOCR"),
        ("fitz", "PyMuPDF"),
        ("torch", "PyTorch"),
    ]
    
    all_passed = True
    
    for module_name, display_name in tests:
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"✅ {display_name:15} - 版本: {version}")
        except ImportError as e:
            print(f"❌ {display_name:15} - 未安装")
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("✅ 所有依赖库已正确安装!")
        print("\n可以运行以下命令测试:")
        print("  python process_pdfs.py --help")
    else:
        print("❌ 部分依赖库未安装，请运行:")
        print("  pip install -r requirements.txt")
    
    print("="*60)
    
    return all_passed

def test_git_node_python():
    """测试Git、Node.js、Python环境"""
    import subprocess
    
    print("\n" + "="*60)
    print("开发工具环境检查")
    print("="*60)
    
    tools = [
        ("git", ["git", "--version"]),
        ("node", ["node", "--version"]),
        ("npm", ["npm", "--version"]),
        ("python", ["python", "--version"]),
        ("pip", ["pip", "--version"]),
    ]
    
    for name, cmd in tools:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version = result.stdout.strip()
                print(f"✅ {name:10} - {version}")
            else:
                print(f"❌ {name:10} - 命令执行失败")
        except Exception as e:
            print(f"❌ {name:10} - 未找到或错误")
    
    print("="*60)

if __name__ == '__main__':
    # 测试Python依赖
    deps_ok = test_imports()
    
    # 测试开发工具
    test_git_node_python()
    
    sys.exit(0 if deps_ok else 1)

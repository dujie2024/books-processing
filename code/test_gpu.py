#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试GPU是否可用"""

import torch

print("="*60)
print("GPU测试")
print("="*60)

print(f"\nPyTorch版本: {torch.__version__}")
print(f"CUDA可用: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA版本: {torch.version.cuda}")
    print(f"GPU数量: {torch.cuda.device_count()}")
    print(f"GPU名称: {torch.cuda.get_device_name(0)}")
    print(f"当前GPU: {torch.cuda.current_device()}")
else:
    print("\n⚠️ CUDA不可用！")
    print("当前安装的是CPU版本的PyTorch")
    print("\n需要安装GPU版本:")
    print("pip uninstall torch torchvision")
    print("pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121")

print("="*60)

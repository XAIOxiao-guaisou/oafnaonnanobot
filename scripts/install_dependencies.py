#!/usr/bin/env python3
"""
安装依赖脚本
"""
import subprocess
import sys

def install_dependencies():
    """安装所需依赖"""
    dependencies = [
        "tkinterdnd2>=0.3.0"
    ]
    
    print("正在安装依赖...")
    print("Installing dependencies...")
    
    for dep in dependencies:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✓ 已安装: {dep}")
            print(f"✓ Installed: {dep}")
        except subprocess.CalledProcessError as e:
            print(f"✗ 安装失败: {dep}")
            print(f"✗ Failed to install: {dep}")
            print(f"错误信息: {e}")
            print(f"Error: {e}")
    
    print("\n安装完成！")
    print("Installation complete!")

if __name__ == "__main__":
    install_dependencies()
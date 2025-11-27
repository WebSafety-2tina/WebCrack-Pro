#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebCrack-PRO 测试脚本
用于验证修复和改进的功能
"""

import os
import sys
import subprocess

def test_imports():
    """测试所有模块是否可以正确导入"""
    print("测试模块导入...")
    
    modules = [
        "pyfiglet",
        "requests",
        "beautifulsoup4",
        "lxml",
        "ddddocr"
    ]
    
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module} 导入成功")
        except ImportError:
            print(f"✗ {module} 导入失败")
    
    # 测试项目模块
    project_modules = [
        "src.core.brute_force",
        "src.core.page_parser", 
        "src.utils.config",
        "src.utils.dict_generator",
        "src.utils.header_generator",
        "src.utils.logger"
    ]
    
    for module in project_modules:
        try:
            __import__(module, fromlist=[''])
            print(f"✓ {module} 导入成功")
        except ImportError as e:
            print(f"✗ {module} 导入失败: {e}")

def test_config():
    """测试配置加载"""
    print("\n测试配置加载...")
    try:
        from src.utils.config import load_config
        config = load_config()
        print("✓ 配置加载成功")
        
        # 检查新增的配置项
        if "batch_max_workers" in config["brute_force"]:
            print("✓ batch_max_workers 配置项存在")
        else:
            print("✗ batch_max_workers 配置项缺失")
            
        if config["captcha"]["enabled"] is not None:
            print("✓ 验证码配置正常")
        else:
            print("✗ 验证码配置异常")
            
    except Exception as e:
        print(f"✗ 配置加载失败: {e}")

def test_main_file():
    """测试主文件是否存在必需的导入"""
    print("\n测试主文件结构...")
    try:
        with open("WebCrack-PRO.py", "r", encoding="utf-8") as f:
            content = f.read()
            
        # 检查是否导入了concurrent.futures
        if "import concurrent.futures" in content:
            print("✓ 主文件包含concurrent.futures导入")
        else:
            print("✗ 主文件缺少concurrent.futures导入")
            
        # 检查是否包含测试模式
        if "测试模式" in content:
            print("✓ 主文件包含测试模式")
        else:
            print("✗ 主文件缺少测试模式")
        
        # 检查多线程批量处理功能
        if "ThreadPoolExecutor" in content and "batch_max_workers" in content:
            print("✓ 主文件包含多线程批量处理功能")
        else:
            print("✗ 主文件缺少多线程批量处理功能")
            
    except Exception as e:
        print(f"✗ 读取主文件失败: {e}")

def run_tests():
    """运行所有测试"""
    print("开始运行 WebCrack-PRO 修复和改进验证测试...")
    print("=" * 50)
    
    test_imports()
    test_config()
    test_main_file()
    
    print("\n" + "=" * 50)
    print("测试完成！")

if __name__ == "__main__":
    run_tests()
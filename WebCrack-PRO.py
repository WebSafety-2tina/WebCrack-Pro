#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebCrack - Modern Version
Advanced Web Login Brute Force Tool with CAPTCHA Recognition

This is a modernized version of the WebCrack tool with improved structure,
enhanced CAPTCHA recognition, and better code organization.
"""

# 首先导入兼容性修复模块
from src.utils.image_compat import *

import os
import sys
import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from pyfiglet import Figlet
from src.core.brute_force import BruteForceTask
from src.utils.config import load_config
from src.utils.logger import init_logger


def print_banner():
    """Print the application banner with color and compact ASCII art"""
    # 定义 ANSI 颜色代码
    GREEN = '\033[92m'
    YELLOW = '\033[33m'
    BLUE = '\033[96m'  # 使用青色作为蓝色，在黑色背景下更清晰
    RESET = '\033[0m'

    # 使用pyfiglet生成ASCII艺术标题
    f = Figlet(font='slant')
    print(GREEN + f.renderText('WebCrack-PRO') + RESET)

    # 缩小并美化 ASCII 艺术标题
    banner = f'''
{BLUE}[*]WEB后台弱口令和万能密码检测工具
[*]根据https://github.com/yzddmr6/WebCrack/进行升级
[*]原作者: @yzddmr6 & AI
[*]BY: @WebSafety-2tina & AI
[*]Github:https://github.com/WebSafety-2tina/WebCrack-PRO
[*]增加:1.增加更多的UA 2.增加https代理模式 3.增加更多字典 4.增加多线程模式
{RESET}'''

    print(banner)


def get_display_width(text):
    """
    计算字符串显示宽度 (中文算2)
    
    Args:
        text (str): 文本
        
    Returns:
        int: 显示宽度
    """
    width = 0
    for char in text:
        # 简单判断中文范围
        if '\u4e00' <= char <= '\u9fff':
            width += 2
        else:
            width += 1
    return width


def print_box(title, content="", width=80, color='\033[96m'):
    """
    打印带边框的文本
    
    Args:
        title (str): 标题
        content (str): 内容
        width (int): 宽度
        color (str): 颜色代码
    """
    print(color + "╭" + "─" * (width - 2) + "╮")
    
    # 处理标题
    title_width = get_display_width(title)
    padding = width - 4 - title_width
    print(f"│ {title}{' ' * max(0, padding)} │")
    
    if content:
        for line in content.split('\n'):
            line_width = get_display_width(line)
            padding = width - 4 - line_width
            print(f"│ {line}{' ' * max(0, padding)} │")
            
    print("╰" + "─" * (width - 2) + "╯")
    # 不重置颜色，以便后续输入也使用该颜色


def load_urls_from_file(file_path):
    """
    从文件加载URL列表
    
    Args:
        file_path (str): 包含URL的文件路径
        
    Returns:
        list: 有效的URL列表
    """
    urls = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                url = line.strip()
                if url and not url.startswith('#') and not ('.edu.cn' in url or '.gov.cn' in url):
                    urls.append(url)
    except FileNotFoundError:
        print(f"错误: 文件 {file_path} 不存在!")
        sys.exit(1)
    except Exception as e:
        print(f"读取文件出错: {e}")
        sys.exit(1)
        
    return urls


def set_proxy(config):
    """
    设置代理配置
    
    Args:
        config (dict): 配置字典
    """
    print_box("代理设置 / Proxy Settings")
    proxy_choice = input("是否使用代理? (y/n): ").strip().lower()
    
    if proxy_choice == 'y':
        print("\n支持 HTTP/HTTPS/SOCKS5 代理")
        print("格式示例: 127.0.0.1:8080 或 socks5://127.0.0.1:1080")
        proxy_addr = input("请输入代理地址: ").strip()
        
        if proxy_addr:
            # 检查是否包含协议前缀
            if '://' not in proxy_addr:
                # 默认为HTTP代理
                proxies = {
                    "http": f"http://{proxy_addr}",
                    "https": f"http://{proxy_addr}"
                }
            else:
                # 支持 socks5://, http:// 等
                scheme = proxy_addr.split('://')[0]
                proxies = {
                    "http": proxy_addr,
                    "https": proxy_addr
                }
                
            config["brute_force"]["requests_proxies"] = proxies
            print(f"代理已设置为: {proxy_addr}")
            
            # 如果是SOCKS代理，提示用户可能需要安装依赖
            if 'socks' in proxy_addr:
                try:
                    import socks
                except ImportError:
                    print("\n[!] 检测到SOCKS代理，但未安装 'pysocks' 库。")
                    print("请运行: pip install pysocks")
        else:
            print("代理地址为空，将不使用代理。")
    else:
        print("将不使用代理。")
        # 显式禁用代理，防止requests使用系统环境变量中的代理设置
        config["brute_force"]["requests_proxies"] = {
            "http": None,
            "https": None
        }
        
        # 强制清除系统环境变量中的代理设置
        proxy_vars = [
            'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY',
            'http_proxy', 'https_proxy', 'all_proxy'
        ]
        for var in proxy_vars:
            if var in os.environ:
                os.environ.pop(var)
                print(f"已清除环境变量: {var}")
    
    # 重置颜色
    print('\033[0m')


def run_single_task(task_id, url, config):
    """
    运行单个暴力破解任务
    
    Args:
        task_id (int): 任务ID
        url (str): 目标URL
        config (dict): 配置字典
    """
    task = BruteForceTask(config)
    task.run(task_id, url)


def run_batch_tasks(urls, config):
    """
    运行批量暴力破解任务（支持多线程处理多个URL）
    
    Args:
        urls (list): URL列表
        config (dict): 配置字典
    """
    total_tasks = len(urls)
    print(f"总任务数: {total_tasks}")
    
    # 从配置中获取多线程设置
    max_workers = config.get("brute_force", {}).get("batch_max_workers", 1)
    print(f"使用 {max_workers} 个线程并行处理URL")
    
    start_time = datetime.datetime.now()
    
    if max_workers > 1:
        # 使用多线程处理多个URL
        print("使用多线程并行处理多个URL")
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 创建任务
            future_to_url = {
                executor.submit(run_single_task, i, url, config): (i, url)
                for i, url in enumerate(urls, 1)
            }
            
            # 等待所有任务完成
            for future in as_completed(future_to_url):
                task_id, url = future_to_url[future]
                try:
                    future.result()
                except Exception as e:
                    print(f"任务 {task_id} 处理URL {url} 时出错: {e}")
    else:
        # 单线程顺序处理
        print("逐个处理URL任务，每个URL内部可使用多线程加速暴力破解")
        for i, url in enumerate(urls, 1):
            try:
                run_single_task(i, url, config)
            except Exception as e:
                print(f"任务 {i} 处理URL {url} 时出错: {e}")

    end_time = datetime.datetime.now()
    print(f'所有任务已完成! 耗时: {end_time - start_time}')


def main():
    """主函数"""
    print_banner()
    
    # 加载配置
    try:
        config = load_config()
    except Exception as e:
        print(f"加载配置失败: {e}")
        sys.exit(1)
    
    # 设置代理
    set_proxy(config)
    
    # 选择模式
    print_box("模式选择 / Mode Selection", "1: 简单模式 (Simple)\n2: 复杂模式 (Complex)\n3: 测试模式 (Test)")
    mode_choice = input("请选择模式 (1/2/3): ").strip()
    if mode_choice == "1":
        # 简单模式 - 只使用基础字典中的用户名和password_list.txt中的密码
        config["dictionary"]["file"]["enabled"] = False  # 禁用文件字典
        config["dictionary"]["domain"]["enabled"] = False  # 禁用域名字典
        print("已选择简单模式")
    elif mode_choice == "2":
        # 复杂模式 - 使用username.txt和password.txt文件
        config["dictionary"]["file"]["enabled"] = True
        config["dictionary"]["file"]["username_file"] = "username.txt"
        config["dictionary"]["file"]["password_file"] = "password.txt"
        print("已选择复杂模式")
    elif mode_choice == "3":
        # 测试模式 - 使用最小字典快速测试
        config["dictionary"]["base"]["username_list"] = ["admin"]
        config["dictionary"]["base"]["password_list"] = ["123456", "password"]
        config["dictionary"]["file"]["enabled"] = False
        config["dictionary"]["domain"]["enabled"] = False
        config["brute_force"]["timeout"] = 5  # 缩短超时时间
        print("已选择测试模式")
    else:
        print("无效选择，使用默认设置")
    print('\033[0m') # 重置颜色
    
    # 设置线程数
    print_box("线程设置 / Thread Settings")
    try:
        thread_input = input("请输入线程数 (默认为10): ").strip()
        if thread_input:
            thread_count = int(thread_input)
            if thread_count > 0:
                config["brute_force"]["max_workers"] = thread_count
                print(f"线程数已设置为: {thread_count}")
            else:
                print("线程数必须大于0，使用默认值")
        else:
            print("使用默认线程数: 10")
    except ValueError:
        print("输入无效，使用默认线程数: 10")
    print('\033[0m') # 重置颜色
    
    # 获取URL输入
    print_box("目标设置 / Target Settings")
    url_input = input('请输入URL文件名或单个URL:\n').strip()
    print('\033[0m') # 重置颜色
    
    if '://' in url_input:
        # 单个URL
        run_single_task(1, url_input, config)
    else:
        # URL文件
        urls = load_urls_from_file(url_input)
        if not urls:
            print("文件中未找到有效的URL!")
            sys.exit(1)
        
        run_batch_tasks(urls, config)


if __name__ == '__main__':
    main()
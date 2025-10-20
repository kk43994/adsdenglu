#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AdsPower Pro 主启动器
选择并启动不同版本的界面
"""

import sys
import os

# 确保路径正确
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def clear_screen():
    """清屏"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    """打印横幅"""
    print("=" * 60)
    print(" " * 15 + "AdsPower Pro - 启动器")
    print("=" * 60)
    print()

def main():
    """主函数"""
    clear_screen()
    print_banner()

    print("请选择界面版本：\n")
    print("  1. 经典专业版界面 (推荐)")
    print("  2. 命令行模式 (增强版 v2.0)")
    print("  0. 退出")
    print()

    while True:
        choice = input("请输入选项 (0-2): ").strip()

        if choice == '1':
            print("\n正在启动经典界面...")
            try:
                from modern_gui import main
                main()
                break
            except Exception as e:
                print(f"启动失败: {e}")
                input("按回车键返回...")

        elif choice == '2':
            print("\n正在启动命令行模式（增强版 v2.0）...")
            print("加载新功能: 代理检查、模板管理、状态监控、批量操作、自动登录...\n")
            try:
                import main as cmd_main
                # 这里需要调用main.py的主函数
                os.system('python main.py')
                break
            except Exception as e:
                print(f"启动失败: {e}")
                input("按回车键返回...")

        elif choice == '0':
            print("\n感谢使用，再见！")
            break

        else:
            print("无效选项，请重新输入！\n")

if __name__ == "__main__":
    main()
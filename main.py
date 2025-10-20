"""
AdsPower 批量配置系统 v2.0 (增强版)
用于批量创建和管理拼多多账号的浏览器环境

新增功能:
- 代理健康检查
- 配置模板管理
- 账号状态监控
- 批量操作增强
- 导入导出优化
- 自动登录功能
"""

import sys
import os
from colorama import init, Fore

# 初始化colorama
init(autoreset=True)


def check_requirements():
    """检查依赖是否已安装"""
    try:
        import requests
        import pandas
        import PyQt5
        import selenium
        return True
    except ImportError as e:
        print(f"{Fore.RED}缺少依赖: {e}")
        return False


def install_requirements():
    """安装依赖"""
    print(f"{Fore.YELLOW}正在安装依赖...")
    os.system("pip install -r requirements.txt")
    print(f"{Fore.GREEN}✓ 依赖安装完成")


def print_banner():
    """打印横幅"""
    banner = f"""
{Fore.CYAN}============================================================

         AdsPower 批量配置系统 v2.0 (增强版)

         专业的浏览器环境管理工具

============================================================{Fore.RESET}

{Fore.GREEN}新功能：
  - 代理健康检查 - 批量测试代理可用性
  - 配置模板管理 - 预设平台配置模板
  - 账号状态监控 - 实时监控浏览器状态
  - 批量操作增强 - 批量开关/更新/删除
  - 导入导出优化 - 支持多格式/备份恢复
  - 自动登录功能 - Selenium自动化登录{Fore.RESET}
"""
    print(banner)


def enhanced_main_menu():
    """增强版主菜单"""
    from batch_creator import BatchProfileCreator
    from proxy_checker import ProxyChecker, load_proxies_from_file
    from config_templates import TemplateManager
    from status_monitor import StatusMonitor
    from batch_operations import BatchOperations
    from import_export import ImportExportManager
    from auto_login_enhanced import AutoLoginManager
    from adspower_api import AdsPowerAPI

    creator = BatchProfileCreator()
    proxy_checker = ProxyChecker()
    template_manager = TemplateManager()
    status_monitor = StatusMonitor()
    batch_ops = BatchOperations()
    import_export_mgr = ImportExportManager()
    auto_login_mgr = AutoLoginManager()

    while True:
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.CYAN}主菜单")
        print(f"{Fore.CYAN}{'=' * 60}")
        print(f"\n{Fore.YELLOW}【基础功能】")
        print("1. 批量创建100个浏览器环境")
        print("2. 批量创建指定数量环境")
        print("3. 导入账号信息 (Excel/CSV/JSON/TXT)")
        print("4. 导入代理列表")
        print("5. 查看账号统计")

        print(f"\n{Fore.YELLOW}【新增功能】")
        print("6. 代理健康检查")
        print("7. 配置模板管理")
        print("8. 账号状态监控")
        print("9. 批量操作中心")
        print("10. 导入导出中心")
        print("11. 自动登录功能")

        print(f"\n{Fore.YELLOW}【系统管理】")
        print("12. 数据备份与恢复")
        print("13. 删除所有配置 (谨慎)")
        print("0. 退出")
        print(f"{Fore.CYAN}{'=' * 60}")

        choice = input(f"\n{Fore.WHITE}请选择操作: ")

        if choice == "1":
            creator.batch_create(count=100)

        elif choice == "2":
            count = input("请输入创建数量: ")
            try:
                count = int(count)
                if count > 0:
                    creator.batch_create(count=count)
                else:
                    print(f"{Fore.RED}数量必须大于0")
            except ValueError:
                print(f"{Fore.RED}请输入有效数字")

        elif choice == "3":
            file_path = input("请输入文件路径: ")
            import_export_mgr.import_accounts_advanced(file_path)

        elif choice == "4":
            proxy_file = input("请输入代理文件路径: ")
            creator.account_manager.import_proxies_from_file(proxy_file)

        elif choice == "5":
            stats = creator.account_manager.get_statistics()
            print(f"\n{Fore.CYAN}账号统计:")
            for key, value in stats.items():
                print(f"  {key}: {value}")

        elif choice == "6":
            proxy_menu(proxy_checker, creator)

        elif choice == "7":
            template_menu(template_manager)

        elif choice == "8":
            monitor_menu(status_monitor)

        elif choice == "9":
            batch_operations_menu(batch_ops)

        elif choice == "10":
            import_export_menu(import_export_mgr, creator.api)

        elif choice == "11":
            auto_login_menu(auto_login_mgr, creator)

        elif choice == "12":
            backup_menu(import_export_mgr)

        elif choice == "13":
            creator.delete_all_profiles()

        elif choice == "0":
            print(f"{Fore.GREEN}感谢使用，再见！")
            break

        else:
            print(f"{Fore.RED}无效选择，请重试")


def proxy_menu(proxy_checker, creator):
    """代理管理菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}代理健康检查")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 从文件检查代理")
    print("2. 检查账号已配置的代理")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        file_path = input("请输入代理文件路径: ")
        from proxy_checker import load_proxies_from_file
        proxies = load_proxies_from_file(file_path)
        if proxies:
            proxy_checker.batch_check_proxies(proxies)

    elif choice == "2":
        print(f"{Fore.YELLOW}检查账号配置的代理...")
        # 实现检查账号代理的逻辑
        print(f"{Fore.GREEN}功能开发中...")


def template_menu(template_manager):
    """模板管理菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}配置模板管理")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 查看所有模板")
    print("2. 查看模板详情")
    print("3. 按平台筛选模板")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        templates = template_manager.list_templates()
        print(f"\n{Fore.CYAN}所有模板:")
        for i, template in enumerate(templates, 1):
            print(f"{i}. {template.name} ({template.platform}) - {template.description}")

    elif choice == "2":
        name = input("请输入模板名称: ")
        template = template_manager.get_template(name)
        if template:
            template_manager.print_template_info(template)
        else:
            print(f"{Fore.RED}模板不存在")

    elif choice == "3":
        platform = input("请输入平台名称 (拼多多/淘宝/亚马逊/通用): ")
        templates = template_manager.list_templates_by_platform(platform)
        print(f"\n{Fore.CYAN}{platform} 平台模板:")
        for template in templates:
            print(f"  • {template.name} - {template.description}")


def monitor_menu(status_monitor):
    """状态监控菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}账号状态监控")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 检查所有浏览器状态")
    print("2. 启动持续监控")
    print("3. 停止持续监控")
    print("4. 查看监控统计")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        report = status_monitor.check_all_browsers()
        status_monitor.save_report(report)

    elif choice == "2":
        interval = input("请输入检查间隔（秒，默认300）: ")
        try:
            interval = int(interval) if interval else 300
            status_monitor.start_continuous_monitoring(interval)
        except ValueError:
            print(f"{Fore.RED}无效的间隔时间")

    elif choice == "3":
        status_monitor.stop_continuous_monitoring()

    elif choice == "4":
        stats = status_monitor.get_statistics()
        print(f"\n{Fore.CYAN}监控统计:")
        for key, value in stats.items():
            print(f"  {key}: {value}")


def batch_operations_menu(batch_ops):
    """批量操作菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}批量操作中心")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 批量打开浏览器")
    print("2. 批量关闭浏览器")
    print("3. 关闭所有运行中的浏览器")
    print("4. 批量移动到分组")
    print("5. 查看分组配置")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        print(f"{Fore.YELLOW}请输入浏览器ID，用逗号分隔:")
        ids = input().strip().split(',')
        user_ids = [id.strip() for id in ids if id.strip()]
        if user_ids:
            batch_ops.batch_open_browsers(user_ids)

    elif choice == "2":
        print(f"{Fore.YELLOW}请输入浏览器ID，用逗号分隔:")
        ids = input().strip().split(',')
        user_ids = [id.strip() for id in ids if id.strip()]
        if user_ids:
            batch_ops.batch_close_browsers(user_ids)

    elif choice == "3":
        active_ids = batch_ops.get_active_browsers()
        if active_ids:
            batch_ops.batch_close_browsers(active_ids)

    elif choice == "4":
        group_id = input("请输入目标分组ID: ")
        print(f"{Fore.YELLOW}请输入浏览器ID，用逗号分隔:")
        ids = input().strip().split(',')
        user_ids = [id.strip() for id in ids if id.strip()]
        if user_ids:
            batch_ops.batch_move_to_group(user_ids, group_id)

    elif choice == "5":
        group_id = input("请输入分组ID: ")
        profiles = batch_ops.get_profiles_by_group(group_id)
        for profile in profiles:
            print(f"  • {profile.get('name')} (ID: {profile.get('user_id')})")


def import_export_menu(import_export_mgr, api):
    """导入导出菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}导入导出中心")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 导出账号及浏览器配置")
    print("2. 导出完整配置")
    print("3. 高级导入账号")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        import_export_mgr.export_accounts_with_browsers(api)

    elif choice == "2":
        import_export_mgr.export_configuration()

    elif choice == "3":
        file_path = input("请输入文件路径: ")
        import_export_mgr.import_accounts_advanced(file_path)


def auto_login_menu(auto_login_mgr, creator):
    """自动登录菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}自动登录功能")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 单个账号登录")
    print("2. 批量账号登录")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        user_id = input("请输入浏览器ID: ")
        username = input("请输入用户名: ")
        password = input("请输入密码: ")

        driver = auto_login_mgr.connect_to_browser(user_id)
        if driver:
            auto_login_mgr.login_pinduoduo(driver, username, password)

    elif choice == "2":
        # 获取已配置的账号
        accounts = creator.account_manager.accounts
        if not accounts:
            print(f"{Fore.RED}没有找到账号")
            return

        print(f"\n{Fore.CYAN}找到 {len(accounts)} 个账号")
        count = input("请输入要登录的账号数量: ")

        try:
            count = int(count)
            selected_accounts = accounts[:count]

            # 准备登录数据
            login_data = []
            for account in selected_accounts:
                if account.browser_id:
                    login_data.append({
                        'user_id': account.browser_id,
                        'username': account.username,
                        'password': account.password
                    })

            if login_data:
                auto_login_mgr.batch_login(login_data)
            else:
                print(f"{Fore.RED}没有可登录的账号（需要先配置浏览器）")

        except ValueError:
            print(f"{Fore.RED}无效的数量")


def backup_menu(import_export_mgr):
    """备份恢复菜单"""
    print(f"\n{Fore.CYAN}{'=' * 50}")
    print(f"{Fore.CYAN}数据备份与恢复")
    print(f"{Fore.CYAN}{'=' * 50}")
    print("1. 创建备份")
    print("2. 查看备份列表")
    print("3. 恢复备份")
    print("4. 删除备份")
    print("0. 返回")

    choice = input("\n请选择: ")

    if choice == "1":
        import_export_mgr.backup_all_data()

    elif choice == "2":
        backups = import_export_mgr.list_backups()
        if backups:
            print(f"\n{Fore.CYAN}找到 {len(backups)} 个备份:")
            for i, backup in enumerate(backups, 1):
                print(f"{i}. {backup['name']} - {backup['size_mb']} MB - {backup['time']}")
        else:
            print(f"{Fore.YELLOW}没有找到备份")

    elif choice == "3":
        backups = import_export_mgr.list_backups()
        if not backups:
            print(f"{Fore.YELLOW}没有找到备份")
            return

        print(f"\n{Fore.CYAN}可用备份:")
        for i, backup in enumerate(backups, 1):
            print(f"{i}. {backup['name']} - {backup['time']}")

        idx = input("\n请选择备份编号: ")
        try:
            idx = int(idx) - 1
            if 0 <= idx < len(backups):
                backup_file = backups[idx]['path']
                overwrite = input("是否覆盖现有文件? (yes/no): ").lower() == 'yes'
                import_export_mgr.restore_from_backup(backup_file, overwrite)
            else:
                print(f"{Fore.RED}无效的编号")
        except ValueError:
            print(f"{Fore.RED}无效的输入")

    elif choice == "4":
        backups = import_export_mgr.list_backups()
        if not backups:
            print(f"{Fore.YELLOW}没有找到备份")
            return

        print(f"\n{Fore.CYAN}可用备份:")
        for i, backup in enumerate(backups, 1):
            print(f"{i}. {backup['name']}")

        idx = input("\n请选择要删除的备份编号: ")
        try:
            idx = int(idx) - 1
            if 0 <= idx < len(backups):
                import_export_mgr.delete_backup(backups[idx]['path'])
            else:
                print(f"{Fore.RED}无效的编号")
        except ValueError:
            print(f"{Fore.RED}无效的输入")


def main():
    """主程序入口"""
    print_banner()

    # 检查依赖
    if not check_requirements():
        print(f"{Fore.YELLOW}检测到缺少必要依赖")
        install = input("是否自动安装？(y/n): ")
        if install.lower() == 'y':
            install_requirements()
        else:
            print(f"{Fore.RED}请手动运行: pip install -r requirements.txt")
            return

    # 启动增强版主菜单
    try:
        enhanced_main_menu()
    except Exception as e:
        print(f"{Fore.RED}程序启动失败: {e}")
        print(f"{Fore.YELLOW}请确保AdsPower已启动并开启API服务")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}程序已退出")
    except Exception as e:
        print(f"\n{Fore.RED}发生错误: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
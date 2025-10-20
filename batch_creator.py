import sys
import time
from typing import List
from colorama import init, Fore, Style
from adspower_api import AdsPowerAPI, BrowserProfile, ProxyConfig, generate_user_agents, generate_fingerprint_config
from account_manager import AccountManager, PinduoduoAccount

# 初始化colorama
init(autoreset=True)


class BatchProfileCreator:
    """批量创建AdsPower浏览器配置"""

    def __init__(self):
        self.api = AdsPowerAPI()
        self.account_manager = AccountManager()

    def check_connection(self) -> bool:
        """检查API连接"""
        print(f"{Fore.YELLOW}检查AdsPower API连接...")
        if self.api.test_connection():
            print(f"{Fore.GREEN}✓ API连接成功")
            return True
        else:
            print(f"{Fore.RED}✗ API连接失败")
            print(f"{Fore.RED}请确保AdsPower已启动并开启了API服务")
            print(f"{Fore.YELLOW}设置方法：AdsPower -> 自动化 -> API -> 开启本地API")
            return False

    def create_pdd_group(self) -> str:
        """创建拼多多专用分组"""
        group_name = "拼多多账号组"
        print(f"\n{Fore.YELLOW}创建分组: {group_name}")

        # 先检查是否已存在
        result = self.api.list_groups()
        if result.get('code') == 0:
            groups = result.get('data', {}).get('list', [])
            for group in groups:
                if group.get('group_name') == group_name:
                    print(f"{Fore.GREEN}✓ 分组已存在")
                    return group.get('group_id')

        # 创建新分组
        result = self.api.create_group(group_name)
        if result.get('code') == 0:
            print(f"{Fore.GREEN}✓ 分组创建成功")
            return result.get('data', {}).get('group_id', "0")
        else:
            print(f"{Fore.RED}✗ 分组创建失败: {result.get('msg')}")
            return "0"

    def prepare_profiles(self, accounts: List[PinduoduoAccount], group_id: str) -> List[BrowserProfile]:
        """
        准备浏览器配置文件

        Args:
            accounts: 账号列表
            group_id: 分组ID

        Returns:
            配置文件列表
        """
        profiles = []
        user_agents = generate_user_agents(len(accounts))

        for i, account in enumerate(accounts):
            # 配置名称
            profile_name = f"PDD_{i+1:03d}_{account.username[:6]}"

            # 代理配置
            proxy_config = None
            if account.proxy_host and account.proxy_port:
                proxy_config = ProxyConfig(
                    type=account.proxy_type,
                    host=account.proxy_host,
                    port=account.proxy_port,
                    username=account.proxy_username,
                    password=account.proxy_password
                )

            # 指纹配置
            fingerprint = generate_fingerprint_config()

            # 创建配置文件
            profile = BrowserProfile(
                name=profile_name,
                group_id=group_id,
                user_agent=user_agents[i],
                proxy=proxy_config,
                fingerprint_config=fingerprint,
                remark=f"账号: {account.username}"
            )

            profiles.append(profile)

        return profiles

    def batch_create(self, count: int = 100, use_accounts: bool = True):
        """
        批量创建浏览器环境

        Args:
            count: 创建数量
            use_accounts: 是否使用账号信息
        """
        # 检查连接
        if not self.check_connection():
            return

        # 创建分组
        group_id = self.create_pdd_group()

        # 准备账号
        if use_accounts:
            accounts = self.account_manager.get_unconfigured_accounts()[:count]
            if not accounts:
                print(f"{Fore.YELLOW}没有待配置的账号，创建示例账号...")
                # 创建示例账号
                for i in range(count):
                    account = PinduoduoAccount(
                        username=f"pdd_user_{i+1:03d}",
                        password=f"password_{i+1:03d}"
                    )
                    self.account_manager.accounts.append(account)
                self.account_manager.save_accounts()
                accounts = self.account_manager.accounts[:count]
        else:
            # 创建空账号
            accounts = []
            for i in range(count):
                account = PinduoduoAccount(
                    username=f"pdd_user_{i+1:03d}",
                    password=f"password_{i+1:03d}"
                )
                accounts.append(account)

        print(f"\n{Fore.CYAN}准备创建 {len(accounts)} 个浏览器环境")

        # 准备配置文件
        profiles = self.prepare_profiles(accounts, group_id)

        # 批量创建
        print(f"\n{Fore.YELLOW}开始批量创建...")
        print(f"{Fore.YELLOW}预计耗时: {len(profiles) * 0.5:.1f} 秒\n")

        start_time = time.time()
        results = self.api.batch_create_profiles(profiles, delay=0.5)

        # 统计结果
        success_count = sum(1 for r in results if r['success'])
        failed_count = len(results) - success_count
        elapsed_time = time.time() - start_time

        print(f"\n{Fore.CYAN}{'=' * 50}")
        print(f"{Fore.GREEN}创建完成！")
        print(f"{Fore.CYAN}{'=' * 50}")
        print(f"总计: {len(results)} 个")
        print(f"{Fore.GREEN}成功: {success_count} 个")
        print(f"{Fore.RED}失败: {failed_count} 个")
        print(f"耗时: {elapsed_time:.1f} 秒")
        print(f"平均: {elapsed_time/len(results):.2f} 秒/个")

        # 更新账号状态
        if use_accounts:
            for result in results:
                if result['success']:
                    # 根据配置名称找到对应账号
                    profile_name = result['name']
                    # 从 PDD_001_xxx 格式中提取序号
                    index = int(profile_name.split('_')[1]) - 1
                    if index < len(accounts):
                        account = accounts[index]
                        browser_id = result['data'].get('data', {}).get('id')
                        self.account_manager.update_account_status(
                            account.username,
                            "已配置",
                            browser_id
                        )

        # 保存结果报告
        self._save_report(results)

    def _save_report(self, results: List[dict]):
        """保存创建报告"""
        report_file = f"创建报告_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("AdsPower批量创建报告\n")
            f.write(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"{'=' * 50}\n\n")

            success_list = [r for r in results if r['success']]
            failed_list = [r for r in results if not r['success']]

            f.write(f"成功创建 ({len(success_list)} 个):\n")
            for r in success_list:
                f.write(f"  - {r['name']}\n")

            if failed_list:
                f.write(f"\n创建失败 ({len(failed_list)} 个):\n")
                for r in failed_list:
                    error_msg = r.get('data', {}).get('msg', r.get('error', '未知错误'))
                    f.write(f"  - {r['name']}: {error_msg}\n")

        print(f"\n{Fore.GREEN}报告已保存到: {report_file}")

    def delete_all_profiles(self):
        """删除所有配置（谨慎使用）"""
        print(f"{Fore.RED}警告：此操作将删除所有浏览器配置！")
        confirm = input("确认删除？(yes/no): ")
        if confirm.lower() != 'yes':
            print("已取消")
            return

        # 获取所有配置
        result = self.api.list_profiles(page_size=1000)
        if result.get('code') != 0:
            print(f"{Fore.RED}获取配置列表失败")
            return

        profiles = result.get('data', {}).get('list', [])
        if not profiles:
            print(f"{Fore.YELLOW}没有配置需要删除")
            return

        print(f"\n{Fore.YELLOW}开始删除 {len(profiles)} 个配置...")
        deleted = 0
        for profile in profiles:
            user_id = profile.get('user_id')
            result = self.api.delete_profile(user_id)
            if result.get('code') == 0:
                deleted += 1
                print(f"{Fore.GREEN}✓ 删除: {profile.get('name')}")
            else:
                print(f"{Fore.RED}✗ 删除失败: {profile.get('name')}")
            time.sleep(0.2)

        print(f"\n{Fore.GREEN}删除完成: {deleted}/{len(profiles)}")


def main_menu():
    """主菜单"""
    creator = BatchProfileCreator()

    while True:
        print(f"\n{Fore.CYAN}{'=' * 50}")
        print(f"{Fore.CYAN}AdsPower 批量配置系统")
        print(f"{Fore.CYAN}{'=' * 50}")
        print("1. 批量创建100个浏览器环境")
        print("2. 批量创建指定数量环境")
        print("3. 导入账号信息 (Excel/CSV)")
        print("4. 导入代理列表")
        print("5. 查看账号统计")
        print("6. 删除所有配置 (谨慎)")
        print("0. 退出")
        print(f"{Fore.CYAN}{'=' * 50}")

        choice = input("\n请选择操作: ")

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
            file_path = input("请输入Excel或CSV文件路径: ")
            if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                creator.account_manager.import_from_excel(file_path)
            elif file_path.endswith('.csv'):
                creator.account_manager.import_from_csv(file_path)
            else:
                print(f"{Fore.RED}不支持的文件格式")

        elif choice == "4":
            proxy_file = input("请输入代理文件路径: ")
            creator.account_manager.import_proxies_from_file(proxy_file)

        elif choice == "5":
            stats = creator.account_manager.get_statistics()
            print(f"\n{Fore.CYAN}账号统计:")
            for key, value in stats.items():
                print(f"  {key}: {value}")

        elif choice == "6":
            creator.delete_all_profiles()

        elif choice == "0":
            print(f"{Fore.GREEN}感谢使用，再见！")
            break

        else:
            print(f"{Fore.RED}无效选择，请重试")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}程序已中断")
    except Exception as e:
        print(f"\n{Fore.RED}发生错误: {e}")
        import traceback
        traceback.print_exc()
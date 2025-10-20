import time
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from adspower_api import AdsPowerAPI, ProxyConfig
from colorama import Fore


class BatchOperations:
    """批量操作增强"""

    def __init__(self, api: AdsPowerAPI = None, max_workers: int = 10):
        """
        初始化批量操作

        Args:
            api: AdsPower API实例
            max_workers: 最大并发数
        """
        self.api = api or AdsPowerAPI()
        self.max_workers = max_workers

    def batch_open_browsers(self, user_ids: List[str],
                           ip_tab: bool = False,
                           delay: float = 1.0) -> Dict:
        """
        批量打开浏览器

        Args:
            user_ids: 浏览器ID列表
            ip_tab: 是否打开IP检测标签
            delay: 延迟时间（秒）

        Returns:
            操作结果
        """
        print(f"\n{Fore.YELLOW}开始批量打开 {len(user_ids)} 个浏览器...")

        success = []
        failed = []

        for i, user_id in enumerate(user_ids, 1):
            try:
                result = self.api.open_browser(user_id, ip_tab)
                if result.get('code') == 0:
                    success.append(user_id)
                    print(f"{Fore.GREEN}[{i}/{len(user_ids)}] ✓ 打开成功: {user_id}")
                else:
                    failed.append({
                        'user_id': user_id,
                        'error': result.get('msg', '未知错误')
                    })
                    print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 打开失败: {user_id} - {result.get('msg')}")

                # 延迟
                if i < len(user_ids):
                    time.sleep(delay)

            except Exception as e:
                failed.append({
                    'user_id': user_id,
                    'error': str(e)
                })
                print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 打开异常: {user_id} - {e}")

        print(f"\n{Fore.CYAN}批量打开完成: {Fore.GREEN}成功 {len(success)} 个, {Fore.RED}失败 {len(failed)} 个")

        return {
            'success': success,
            'failed': failed,
            'total': len(user_ids),
            'success_count': len(success),
            'failed_count': len(failed)
        }

    def batch_close_browsers(self, user_ids: List[str], delay: float = 0.5) -> Dict:
        """
        批量关闭浏览器

        Args:
            user_ids: 浏览器ID列表
            delay: 延迟时间（秒）

        Returns:
            操作结果
        """
        print(f"\n{Fore.YELLOW}开始批量关闭 {len(user_ids)} 个浏览器...")

        success = []
        failed = []

        for i, user_id in enumerate(user_ids, 1):
            try:
                result = self.api.close_browser(user_id)
                if result.get('code') == 0:
                    success.append(user_id)
                    print(f"{Fore.GREEN}[{i}/{len(user_ids)}] ✓ 关闭成功: {user_id}")
                else:
                    failed.append({
                        'user_id': user_id,
                        'error': result.get('msg', '未知错误')
                    })
                    print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 关闭失败: {user_id}")

                if i < len(user_ids):
                    time.sleep(delay)

            except Exception as e:
                failed.append({
                    'user_id': user_id,
                    'error': str(e)
                })
                print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 关闭异常: {user_id}")

        print(f"\n{Fore.CYAN}批量关闭完成: {Fore.GREEN}成功 {len(success)} 个, {Fore.RED}失败 {len(failed)} 个")

        return {
            'success': success,
            'failed': failed,
            'total': len(user_ids),
            'success_count': len(success),
            'failed_count': len(failed)
        }

    def batch_update_proxies(self, updates: List[Dict[str, any]], delay: float = 0.5) -> Dict:
        """
        批量更新代理

        Args:
            updates: 更新列表，格式: [{'user_id': 'xxx', 'proxy': ProxyConfig}, ...]
            delay: 延迟时间（秒）

        Returns:
            操作结果
        """
        print(f"\n{Fore.YELLOW}开始批量更新 {len(updates)} 个浏览器代理...")

        success = []
        failed = []

        for i, update in enumerate(updates, 1):
            user_id = update.get('user_id')
            proxy = update.get('proxy')

            try:
                # 构建更新数据
                data = {
                    'user_id': user_id,
                    'user_proxy_config': {
                        'proxy_type': proxy.type,
                        'proxy_host': proxy.host,
                        'proxy_port': proxy.port,
                        'proxy_user': proxy.username or "",
                        'proxy_password': proxy.password or "",
                        'proxy_soft': 'other'
                    }
                }

                # 调用API更新
                url = f"{self.api.base_url}/api/v1/user/update"
                response = self.api.session.post(url, json=data)
                result = response.json()

                if result.get('code') == 0:
                    success.append(user_id)
                    print(f"{Fore.GREEN}[{i}/{len(updates)}] ✓ 更新成功: {user_id}")
                else:
                    failed.append({
                        'user_id': user_id,
                        'error': result.get('msg', '未知错误')
                    })
                    print(f"{Fore.RED}[{i}/{len(updates)}] ✗ 更新失败: {user_id}")

                if i < len(updates):
                    time.sleep(delay)

            except Exception as e:
                failed.append({
                    'user_id': user_id,
                    'error': str(e)
                })
                print(f"{Fore.RED}[{i}/{len(updates)}] ✗ 更新异常: {user_id}")

        print(f"\n{Fore.CYAN}批量更新完成: {Fore.GREEN}成功 {len(success)} 个, {Fore.RED}失败 {len(failed)} 个")

        return {
            'success': success,
            'failed': failed,
            'total': len(updates),
            'success_count': len(success),
            'failed_count': len(failed)
        }

    def batch_delete_profiles(self, user_ids: List[str], delay: float = 0.3) -> Dict:
        """
        批量删除配置

        Args:
            user_ids: 浏览器ID列表
            delay: 延迟时间（秒）

        Returns:
            操作结果
        """
        print(f"\n{Fore.RED}警告: 即将删除 {len(user_ids)} 个浏览器配置!")
        confirm = input(f"{Fore.YELLOW}确认删除? (yes/no): ")

        if confirm.lower() != 'yes':
            print(f"{Fore.YELLOW}已取消删除操作")
            return {'success': [], 'failed': [], 'total': 0, 'success_count': 0, 'failed_count': 0}

        print(f"\n{Fore.YELLOW}开始批量删除...")

        success = []
        failed = []

        for i, user_id in enumerate(user_ids, 1):
            try:
                result = self.api.delete_profile(user_id)
                if result.get('code') == 0:
                    success.append(user_id)
                    print(f"{Fore.GREEN}[{i}/{len(user_ids)}] ✓ 删除成功: {user_id}")
                else:
                    failed.append({
                        'user_id': user_id,
                        'error': result.get('msg', '未知错误')
                    })
                    print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 删除失败: {user_id}")

                if i < len(user_ids):
                    time.sleep(delay)

            except Exception as e:
                failed.append({
                    'user_id': user_id,
                    'error': str(e)
                })
                print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 删除异常: {user_id}")

        print(f"\n{Fore.CYAN}批量删除完成: {Fore.GREEN}成功 {len(success)} 个, {Fore.RED}失败 {len(failed)} 个")

        return {
            'success': success,
            'failed': failed,
            'total': len(user_ids),
            'success_count': len(success),
            'failed_count': len(failed)
        }

    def batch_move_to_group(self, user_ids: List[str], group_id: str, delay: float = 0.3) -> Dict:
        """
        批量移动到分组

        Args:
            user_ids: 浏览器ID列表
            group_id: 目标分组ID
            delay: 延迟时间（秒）

        Returns:
            操作结果
        """
        print(f"\n{Fore.YELLOW}开始批量移动 {len(user_ids)} 个浏览器到分组 {group_id}...")

        success = []
        failed = []

        for i, user_id in enumerate(user_ids, 1):
            try:
                data = {
                    'user_id': user_id,
                    'group_id': group_id
                }

                url = f"{self.api.base_url}/api/v1/user/update"
                response = self.api.session.post(url, json=data)
                result = response.json()

                if result.get('code') == 0:
                    success.append(user_id)
                    print(f"{Fore.GREEN}[{i}/{len(user_ids)}] ✓ 移动成功: {user_id}")
                else:
                    failed.append({
                        'user_id': user_id,
                        'error': result.get('msg', '未知错误')
                    })
                    print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 移动失败: {user_id}")

                if i < len(user_ids):
                    time.sleep(delay)

            except Exception as e:
                failed.append({
                    'user_id': user_id,
                    'error': str(e)
                })
                print(f"{Fore.RED}[{i}/{len(user_ids)}] ✗ 移动异常: {user_id}")

        print(f"\n{Fore.CYAN}批量移动完成: {Fore.GREEN}成功 {len(success)} 个, {Fore.RED}失败 {len(failed)} 个")

        return {
            'success': success,
            'failed': failed,
            'total': len(user_ids),
            'success_count': len(success),
            'failed_count': len(failed)
        }

    def get_profiles_by_group(self, group_id: str) -> List[Dict]:
        """
        获取指定分组的所有配置

        Args:
            group_id: 分组ID

        Returns:
            配置列表
        """
        result = self.api.list_profiles(page_size=1000)
        if result.get('code') != 0:
            print(f"{Fore.RED}获取配置列表失败")
            return []

        all_profiles = result.get('data', {}).get('list', [])
        group_profiles = [p for p in all_profiles if p.get('group_id') == group_id]

        print(f"{Fore.GREEN}分组 {group_id} 有 {len(group_profiles)} 个配置")
        return group_profiles

    def get_active_browsers(self) -> List[str]:
        """
        获取所有运行中的浏览器ID

        Returns:
            浏览器ID列表
        """
        result = self.api.list_profiles(page_size=1000)
        if result.get('code') != 0:
            return []

        profiles = result.get('data', {}).get('list', [])
        active_ids = []

        print(f"\n{Fore.YELLOW}检查浏览器运行状态...")

        for profile in profiles:
            user_id = profile.get('user_id')
            status_result = self.api.check_browser_status(user_id)

            if status_result.get('code') == 0:
                data = status_result.get('data', {})
                if data.get('status') == 'Active':
                    active_ids.append(user_id)

        print(f"{Fore.GREEN}找到 {len(active_ids)} 个运行中的浏览器")
        return active_ids

    def batch_update_remarks(self, updates: List[Dict[str, str]], delay: float = 0.3) -> Dict:
        """
        批量更新备注

        Args:
            updates: 更新列表，格式: [{'user_id': 'xxx', 'remark': 'xxx'}, ...]
            delay: 延迟时间（秒）

        Returns:
            操作结果
        """
        print(f"\n{Fore.YELLOW}开始批量更新 {len(updates)} 个浏览器备注...")

        success = []
        failed = []

        for i, update in enumerate(updates, 1):
            user_id = update.get('user_id')
            remark = update.get('remark')

            try:
                data = {
                    'user_id': user_id,
                    'remark': remark
                }

                url = f"{self.api.base_url}/api/v1/user/update"
                response = self.api.session.post(url, json=data)
                result = response.json()

                if result.get('code') == 0:
                    success.append(user_id)
                    print(f"{Fore.GREEN}[{i}/{len(updates)}] ✓ 更新成功: {user_id}")
                else:
                    failed.append({
                        'user_id': user_id,
                        'error': result.get('msg', '未知错误')
                    })
                    print(f"{Fore.RED}[{i}/{len(updates)}] ✗ 更新失败: {user_id}")

                if i < len(updates):
                    time.sleep(delay)

            except Exception as e:
                failed.append({
                    'user_id': user_id,
                    'error': str(e)
                })
                print(f"{Fore.RED}[{i}/{len(updates)}] ✗ 更新异常: {user_id}")

        print(f"\n{Fore.CYAN}批量更新完成: {Fore.GREEN}成功 {len(success)} 个, {Fore.RED}失败 {len(failed)} 个")

        return {
            'success': success,
            'failed': failed,
            'total': len(updates),
            'success_count': len(success),
            'failed_count': len(failed)
        }


if __name__ == "__main__":
    # 测试代码
    print("批量操作增强测试\n")

    batch_ops = BatchOperations()

    # 获取所有配置
    result = batch_ops.api.list_profiles(page_size=5)
    if result.get('code') == 0:
        profiles = result.get('data', {}).get('list', [])
        print(f"找到 {len(profiles)} 个配置")

        if profiles:
            # 测试批量打开
            user_ids = [p.get('user_id') for p in profiles[:2]]
            # batch_ops.batch_open_browsers(user_ids, delay=2.0)

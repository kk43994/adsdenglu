import pandas as pd
import json
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import os


@dataclass
class PinduoduoAccount:
    """拼多多账号信息"""
    username: str  # 账号
    password: str  # 密码
    phone: Optional[str] = None  # 手机号
    nickname: Optional[str] = None  # 昵称
    proxy_host: Optional[str] = None  # 代理地址
    proxy_port: Optional[int] = None  # 代理端口
    proxy_username: Optional[str] = None  # 代理用户名
    proxy_password: Optional[str] = None  # 代理密码
    proxy_type: str = "http"  # 代理类型
    status: str = "待配置"  # 状态：待配置、已配置、登录成功、登录失败
    browser_id: Optional[str] = None  # AdsPower浏览器ID
    remark: Optional[str] = None  # 备注


class AccountManager:
    """账号管理器"""

    def __init__(self, data_file: str = "accounts.json"):
        """
        初始化账号管理器

        Args:
            data_file: 数据文件路径
        """
        self.data_file = data_file
        self.accounts: List[PinduoduoAccount] = []
        self.load_accounts()

    def load_accounts(self):
        """从文件加载账号"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.accounts = [PinduoduoAccount(**acc) for acc in data]
                    print(f"已加载 {len(self.accounts)} 个账号")
            except Exception as e:
                print(f"加载账号失败: {e}")
                self.accounts = []
        else:
            self.accounts = []

    def save_accounts(self):
        """保存账号到文件"""
        try:
            data = [asdict(acc) for acc in self.accounts]
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"已保存 {len(self.accounts)} 个账号")
        except Exception as e:
            print(f"保存账号失败: {e}")

    def import_from_excel(self, excel_file: str) -> int:
        """
        从Excel导入账号

        Excel格式要求：
        - 列名：username, password, phone, nickname, proxy_host, proxy_port,
                proxy_username, proxy_password, remark

        Args:
            excel_file: Excel文件路径

        Returns:
            导入的账号数量
        """
        try:
            df = pd.read_excel(excel_file)
            imported_count = 0

            # 必须的列
            required_columns = ['username', 'password']
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"Excel缺少必须列: {col}")

            for _, row in df.iterrows():
                account_data = {
                    'username': str(row['username']),
                    'password': str(row['password']),
                }

                # 可选列
                optional_columns = [
                    'phone', 'nickname', 'proxy_host', 'proxy_port',
                    'proxy_username', 'proxy_password', 'proxy_type', 'remark'
                ]

                for col in optional_columns:
                    if col in df.columns and pd.notna(row[col]):
                        if col == 'proxy_port':
                            account_data[col] = int(row[col])
                        else:
                            account_data[col] = str(row[col])

                account = PinduoduoAccount(**account_data)
                self.accounts.append(account)
                imported_count += 1

            self.save_accounts()
            print(f"成功导入 {imported_count} 个账号")
            return imported_count

        except Exception as e:
            print(f"导入Excel失败: {e}")
            return 0

    def import_from_csv(self, csv_file: str) -> int:
        """
        从CSV导入账号

        CSV格式要求：
        - 列名：username, password, phone, nickname, proxy_host, proxy_port,
                proxy_username, proxy_password, remark

        Args:
            csv_file: CSV文件路径

        Returns:
            导入的账号数量
        """
        try:
            df = pd.read_csv(csv_file, encoding='utf-8-sig')
            imported_count = 0

            # 必须的列
            required_columns = ['username', 'password']
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"CSV缺少必须列: {col}")

            for _, row in df.iterrows():
                account_data = {
                    'username': str(row['username']),
                    'password': str(row['password']),
                }

                # 可选列
                optional_columns = [
                    'phone', 'nickname', 'proxy_host', 'proxy_port',
                    'proxy_username', 'proxy_password', 'proxy_type', 'remark'
                ]

                for col in optional_columns:
                    if col in df.columns and pd.notna(row[col]):
                        if col == 'proxy_port':
                            account_data[col] = int(row[col])
                        else:
                            account_data[col] = str(row[col])

                account = PinduoduoAccount(**account_data)
                self.accounts.append(account)
                imported_count += 1

            self.save_accounts()
            print(f"成功导入 {imported_count} 个账号")
            return imported_count

        except Exception as e:
            print(f"导入CSV失败: {e}")
            return 0

    def import_proxies_from_file(self, proxy_file: str) -> int:
        """
        从文件导入代理

        代理格式：
        - http://username:password@host:port
        - socks5://username:password@host:port
        - host:port:username:password

        Args:
            proxy_file: 代理文件路径

        Returns:
            成功分配代理的账号数量
        """
        try:
            with open(proxy_file, 'r', encoding='utf-8') as f:
                proxy_lines = f.readlines()

            proxies = []
            for line in proxy_lines:
                line = line.strip()
                if not line:
                    continue

                proxy_info = self._parse_proxy(line)
                if proxy_info:
                    proxies.append(proxy_info)

            # 分配代理给账号
            assigned_count = 0
            for i, account in enumerate(self.accounts):
                if i < len(proxies):
                    proxy = proxies[i]
                    account.proxy_type = proxy['type']
                    account.proxy_host = proxy['host']
                    account.proxy_port = proxy['port']
                    account.proxy_username = proxy.get('username')
                    account.proxy_password = proxy.get('password')
                    assigned_count += 1

            self.save_accounts()
            print(f"成功为 {assigned_count} 个账号分配代理")
            return assigned_count

        except Exception as e:
            print(f"导入代理失败: {e}")
            return 0

    def _parse_proxy(self, proxy_str: str) -> Optional[Dict]:
        """
        解析代理字符串

        Args:
            proxy_str: 代理字符串

        Returns:
            代理信息字典
        """
        proxy_str = proxy_str.strip()

        # 格式1: http://username:password@host:port
        if '://' in proxy_str:
            parts = proxy_str.split('://')
            proxy_type = parts[0]
            rest = parts[1]

            if '@' in rest:
                auth, address = rest.split('@')
                username, password = auth.split(':')
                host, port = address.split(':')
            else:
                host, port = rest.split(':')
                username = password = None

            return {
                'type': proxy_type,
                'host': host,
                'port': int(port),
                'username': username,
                'password': password
            }

        # 格式2: host:port:username:password
        elif proxy_str.count(':') >= 1:
            parts = proxy_str.split(':')
            if len(parts) == 2:
                return {
                    'type': 'http',
                    'host': parts[0],
                    'port': int(parts[1]),
                    'username': None,
                    'password': None
                }
            elif len(parts) == 4:
                return {
                    'type': 'http',
                    'host': parts[0],
                    'port': int(parts[1]),
                    'username': parts[2],
                    'password': parts[3]
                }

        return None

    def get_unconfigured_accounts(self) -> List[PinduoduoAccount]:
        """获取未配置的账号"""
        return [acc for acc in self.accounts if acc.status == "待配置"]

    def update_account_status(self, username: str, status: str, browser_id: Optional[str] = None):
        """
        更新账号状态

        Args:
            username: 账号用户名
            status: 新状态
            browser_id: AdsPower浏览器ID
        """
        for account in self.accounts:
            if account.username == username:
                account.status = status
                if browser_id:
                    account.browser_id = browser_id
                self.save_accounts()
                break

    def export_to_excel(self, excel_file: str):
        """导出账号到Excel"""
        try:
            data = [asdict(acc) for acc in self.accounts]
            df = pd.DataFrame(data)
            df.to_excel(excel_file, index=False)
            print(f"已导出 {len(self.accounts)} 个账号到 {excel_file}")
        except Exception as e:
            print(f"导出Excel失败: {e}")

    def get_statistics(self) -> Dict:
        """获取统计信息"""
        stats = {
            "总账号数": len(self.accounts),
            "待配置": len([a for a in self.accounts if a.status == "待配置"]),
            "已配置": len([a for a in self.accounts if a.status == "已配置"]),
            "登录成功": len([a for a in self.accounts if a.status == "登录成功"]),
            "登录失败": len([a for a in self.accounts if a.status == "登录失败"]),
            "有代理": len([a for a in self.accounts if a.proxy_host]),
            "无代理": len([a for a in self.accounts if not a.proxy_host])
        }
        return stats


def create_sample_excel(filename: str = "账号模板.xlsx"):
    """创建示例Excel模板"""
    data = {
        'username': ['account1', 'account2', 'account3'],
        'password': ['password1', 'password2', 'password3'],
        'phone': ['13800138001', '13800138002', '13800138003'],
        'nickname': ['用户1', '用户2', '用户3'],
        'proxy_host': ['proxy1.example.com', 'proxy2.example.com', 'proxy3.example.com'],
        'proxy_port': [8080, 8080, 8080],
        'proxy_username': ['user1', 'user2', 'user3'],
        'proxy_password': ['pass1', 'pass2', 'pass3'],
        'proxy_type': ['http', 'http', 'socks5'],
        'remark': ['备注1', '备注2', '备注3']
    }

    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)
    print(f"已创建示例模板: {filename}")


if __name__ == "__main__":
    # 测试代码
    manager = AccountManager()

    # 创建示例Excel模板
    create_sample_excel()

    # 显示统计信息
    stats = manager.get_statistics()
    print("\n账号统计:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
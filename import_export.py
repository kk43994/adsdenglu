import json
import os
import shutil
import zipfile
from datetime import datetime
from typing import Dict, List, Optional
from colorama import Fore
import pandas as pd


class ImportExportManager:
    """导入导出管理器（增强版）"""

    def __init__(self, backup_dir: str = "backups"):
        """
        初始化导入导出管理器

        Args:
            backup_dir: 备份目录
        """
        self.backup_dir = backup_dir
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)

    def backup_all_data(self, include_files: List[str] = None) -> str:
        """
        备份所有数据

        Args:
            include_files: 要备份的文件列表，默认备份所有配置文件

        Returns:
            备份文件路径
        """
        if include_files is None:
            include_files = [
                "accounts.json",
                "templates.json",
                "proxies.txt",
                "创建报告_*.txt",
                "监控报告_*.json"
            ]

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{timestamp}.zip"
        backup_path = os.path.join(self.backup_dir, backup_name)

        print(f"\n{Fore.YELLOW}开始备份数据...")

        try:
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                backed_up_count = 0

                for pattern in include_files:
                    # 如果包含通配符
                    if '*' in pattern:
                        import glob
                        files = glob.glob(pattern)
                        for file_path in files:
                            if os.path.exists(file_path):
                                zipf.write(file_path, os.path.basename(file_path))
                                backed_up_count += 1
                                print(f"{Fore.GREEN}  ✓ {file_path}")
                    else:
                        # 具体文件
                        if os.path.exists(pattern):
                            zipf.write(pattern, os.path.basename(pattern))
                            backed_up_count += 1
                            print(f"{Fore.GREEN}  ✓ {pattern}")

                # 添加备份元数据
                metadata = {
                    "backup_time": timestamp,
                    "backed_up_files": backed_up_count,
                    "version": "1.0"
                }
                zipf.writestr("backup_metadata.json", json.dumps(metadata, indent=2))

            print(f"\n{Fore.GREEN}备份完成！")
            print(f"{Fore.CYAN}备份文件: {backup_path}")
            print(f"{Fore.CYAN}备份文件数: {backed_up_count}")

            return backup_path

        except Exception as e:
            print(f"{Fore.RED}备份失败: {e}")
            return ""

    def restore_from_backup(self, backup_file: str, overwrite: bool = False) -> bool:
        """
        从备份恢复数据

        Args:
            backup_file: 备份文件路径
            overwrite: 是否覆盖现有文件

        Returns:
            是否成功
        """
        if not os.path.exists(backup_file):
            print(f"{Fore.RED}备份文件不存在: {backup_file}")
            return False

        print(f"\n{Fore.YELLOW}开始恢复数据...")

        try:
            with zipfile.ZipFile(backup_file, 'r') as zipf:
                # 读取元数据
                try:
                    metadata_str = zipf.read("backup_metadata.json").decode('utf-8')
                    metadata = json.loads(metadata_str)
                    print(f"{Fore.CYAN}备份时间: {metadata.get('backup_time')}")
                    print(f"{Fore.CYAN}文件数量: {metadata.get('backed_up_files')}")
                except:
                    print(f"{Fore.YELLOW}无法读取备份元数据")

                # 恢复文件
                restored_count = 0
                skipped_count = 0

                for file_name in zipf.namelist():
                    if file_name == "backup_metadata.json":
                        continue

                    # 检查文件是否已存在
                    if os.path.exists(file_name) and not overwrite:
                        print(f"{Fore.YELLOW}  - 跳过（已存在）: {file_name}")
                        skipped_count += 1
                        continue

                    # 恢复文件
                    zipf.extract(file_name)
                    restored_count += 1
                    print(f"{Fore.GREEN}  ✓ {file_name}")

            print(f"\n{Fore.GREEN}恢复完成！")
            print(f"{Fore.CYAN}恢复文件: {restored_count} 个")
            print(f"{Fore.YELLOW}跳过文件: {skipped_count} 个")

            return True

        except Exception as e:
            print(f"{Fore.RED}恢复失败: {e}")
            return False

    def list_backups(self) -> List[Dict]:
        """
        列出所有备份

        Returns:
            备份信息列表
        """
        backups = []

        if not os.path.exists(self.backup_dir):
            return backups

        for file_name in os.listdir(self.backup_dir):
            if file_name.endswith('.zip'):
                file_path = os.path.join(self.backup_dir, file_name)
                file_size = os.path.getsize(file_path)
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))

                backup_info = {
                    'name': file_name,
                    'path': file_path,
                    'size': file_size,
                    'size_mb': round(file_size / 1024 / 1024, 2),
                    'time': file_time.strftime("%Y-%m-%d %H:%M:%S")
                }

                backups.append(backup_info)

        # 按时间排序（最新的在前）
        backups.sort(key=lambda x: x['time'], reverse=True)

        return backups

    def delete_backup(self, backup_file: str) -> bool:
        """
        删除备份文件

        Args:
            backup_file: 备份文件路径

        Returns:
            是否成功
        """
        try:
            if os.path.exists(backup_file):
                os.remove(backup_file)
                print(f"{Fore.GREEN}已删除备份: {backup_file}")
                return True
            else:
                print(f"{Fore.RED}备份文件不存在: {backup_file}")
                return False
        except Exception as e:
            print(f"{Fore.RED}删除备份失败: {e}")
            return False

    def export_accounts_with_browsers(self, api, output_file: str = None) -> str:
        """
        导出账号及关联的浏览器配置

        Args:
            api: AdsPower API实例
            output_file: 输出文件路径

        Returns:
            导出文件路径
        """
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"账号浏览器配置_{timestamp}.xlsx"

        print(f"\n{Fore.YELLOW}开始导出账号和浏览器配置...")

        try:
            # 加载账号数据
            accounts_data = []
            if os.path.exists("accounts.json"):
                with open("accounts.json", 'r', encoding='utf-8') as f:
                    accounts_data = json.load(f)

            # 获取浏览器配置列表
            result = api.list_profiles(page_size=1000)
            if result.get('code') != 0:
                print(f"{Fore.RED}获取浏览器列表失败")
                return ""

            browsers = result.get('data', {}).get('list', [])

            # 构建浏览器ID到配置的映射
            browser_map = {b.get('user_id'): b for b in browsers}

            # 合并数据
            export_data = []
            for account in accounts_data:
                browser_id = account.get('browser_id')
                browser_info = browser_map.get(browser_id, {})

                export_data.append({
                    '账号': account.get('username'),
                    '密码': account.get('password'),
                    '手机号': account.get('phone', ''),
                    '昵称': account.get('nickname', ''),
                    '状态': account.get('status', ''),
                    '浏览器ID': browser_id or '',
                    '浏览器名称': browser_info.get('name', ''),
                    '分组ID': browser_info.get('group_id', ''),
                    '代理类型': account.get('proxy_type', ''),
                    '代理地址': account.get('proxy_host', ''),
                    '代理端口': account.get('proxy_port', ''),
                    '代理用户名': account.get('proxy_username', ''),
                    '备注': account.get('remark', '')
                })

            # 导出到Excel
            df = pd.DataFrame(export_data)
            df.to_excel(output_file, index=False)

            print(f"{Fore.GREEN}导出完成！")
            print(f"{Fore.CYAN}文件路径: {output_file}")
            print(f"{Fore.CYAN}导出数量: {len(export_data)} 条")

            return output_file

        except Exception as e:
            print(f"{Fore.RED}导出失败: {e}")
            import traceback
            traceback.print_exc()
            return ""

    def import_accounts_advanced(self, file_path: str, format_type: str = "auto") -> Dict:
        """
        高级账号导入（支持多种格式）

        Args:
            file_path: 文件路径
            format_type: 格式类型（auto/excel/csv/json/txt）

        Returns:
            导入结果
        """
        # 自动检测格式
        if format_type == "auto":
            ext = os.path.splitext(file_path)[1].lower()
            if ext in ['.xlsx', '.xls']:
                format_type = "excel"
            elif ext == '.csv':
                format_type = "csv"
            elif ext == '.json':
                format_type = "json"
            elif ext == '.txt':
                format_type = "txt"
            else:
                print(f"{Fore.RED}不支持的文件格式: {ext}")
                return {'success': False, 'count': 0}

        print(f"\n{Fore.YELLOW}开始导入账号（格式: {format_type}）...")

        try:
            accounts = []

            if format_type == "excel":
                df = pd.read_excel(file_path)
                accounts = df.to_dict('records')

            elif format_type == "csv":
                df = pd.read_csv(file_path, encoding='utf-8-sig')
                accounts = df.to_dict('records')

            elif format_type == "json":
                with open(file_path, 'r', encoding='utf-8') as f:
                    accounts = json.load(f)

            elif format_type == "txt":
                # TXT格式: 每行一个账号，用逗号或制表符分隔
                # 格式: username,password,phone,nickname
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith('#'):
                            continue

                        # 尝试多种分隔符
                        parts = None
                        for sep in [',', '\t', '|', ' ']:
                            if sep in line:
                                parts = line.split(sep)
                                break

                        if parts and len(parts) >= 2:
                            account = {
                                'username': parts[0].strip(),
                                'password': parts[1].strip()
                            }
                            if len(parts) > 2:
                                account['phone'] = parts[2].strip()
                            if len(parts) > 3:
                                account['nickname'] = parts[3].strip()
                            accounts.append(account)

            # 保存账号
            existing_accounts = []
            if os.path.exists("accounts.json"):
                with open("accounts.json", 'r', encoding='utf-8') as f:
                    existing_accounts = json.load(f)

            # 合并账号（去重）
            existing_usernames = {acc.get('username') for acc in existing_accounts}
            new_count = 0

            for account in accounts:
                if account.get('username') not in existing_usernames:
                    # 确保必需字段
                    if 'status' not in account:
                        account['status'] = '待配置'
                    if 'proxy_type' not in account:
                        account['proxy_type'] = 'http'

                    existing_accounts.append(account)
                    new_count += 1

            # 保存
            with open("accounts.json", 'w', encoding='utf-8') as f:
                json.dump(existing_accounts, f, ensure_ascii=False, indent=2)

            print(f"{Fore.GREEN}导入完成！")
            print(f"{Fore.CYAN}新增账号: {new_count} 个")
            print(f"{Fore.CYAN}总账号数: {len(existing_accounts)} 个")

            return {
                'success': True,
                'count': new_count,
                'total': len(existing_accounts)
            }

        except Exception as e:
            print(f"{Fore.RED}导入失败: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'count': 0}

    def export_configuration(self, output_dir: str = None) -> str:
        """
        导出完整配置（包括模板、账号、代理等）

        Args:
            output_dir: 输出目录

        Returns:
            导出目录路径
        """
        if output_dir is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_dir = f"config_export_{timestamp}"

        print(f"\n{Fore.YELLOW}开始导出配置...")

        try:
            # 创建导出目录
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)

            exported_files = []

            # 导出各种配置文件
            config_files = [
                "accounts.json",
                "templates.json",
                "proxies.txt"
            ]

            for file_name in config_files:
                if os.path.exists(file_name):
                    dest_path = os.path.join(output_dir, file_name)
                    shutil.copy2(file_name, dest_path)
                    exported_files.append(file_name)
                    print(f"{Fore.GREEN}  ✓ {file_name}")

            # 创建配置说明文件
            readme_content = f"""# AdsPower 配置导出

导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
导出文件数: {len(exported_files)}

## 文件说明

- accounts.json: 账号配置
- templates.json: 浏览器模板配置
- proxies.txt: 代理列表

## 使用方法

将这些文件复制到 AdsPower 配置目录即可使用。
"""

            readme_path = os.path.join(output_dir, "README.md")
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content)

            print(f"\n{Fore.GREEN}导出完成！")
            print(f"{Fore.CYAN}导出目录: {output_dir}")
            print(f"{Fore.CYAN}导出文件: {len(exported_files)} 个")

            return output_dir

        except Exception as e:
            print(f"{Fore.RED}导出失败: {e}")
            return ""


if __name__ == "__main__":
    # 测试代码
    manager = ImportExportManager()

    print("导入导出管理器测试\n")

    # 列出备份
    backups = manager.list_backups()
    if backups:
        print(f"\n找到 {len(backups)} 个备份:")
        for backup in backups:
            print(f"  - {backup['name']} ({backup['size_mb']} MB) - {backup['time']}")
    else:
        print("\n没有找到备份文件")

    # 创建新备份
    # backup_path = manager.backup_all_data()

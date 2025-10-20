import time
import json
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from adspower_api import AdsPowerAPI
from colorama import Fore
import threading


@dataclass
class BrowserStatus:
    """浏览器状态"""
    user_id: str
    name: str
    is_active: bool  # 是否运行中
    last_check: str  # 最后检查时间
    status: str  # 状态：正常/异常/离线
    error_count: int = 0  # 错误次数
    last_error: Optional[str] = None  # 最后错误信息


@dataclass
class MonitorReport:
    """监控报告"""
    total: int  # 总数
    active: int  # 运行中
    inactive: int  # 未运行
    normal: int  # 正常
    abnormal: int  # 异常
    offline: int  # 离线
    check_time: str  # 检查时间
    details: List[BrowserStatus]  # 详细状态


class StatusMonitor:
    """账号状态监控器"""

    def __init__(self, api: AdsPowerAPI = None):
        """
        初始化监控器

        Args:
            api: AdsPower API实例
        """
        self.api = api or AdsPowerAPI()
        self.status_history: Dict[str, List[BrowserStatus]] = {}
        self.monitoring = False
        self.monitor_thread = None

    def check_single_browser(self, user_id: str, name: str) -> BrowserStatus:
        """
        检查单个浏览器状态

        Args:
            user_id: 浏览器ID
            name: 浏览器名称

        Returns:
            浏览器状态
        """
        try:
            # 检查浏览器是否运行
            result = self.api.check_browser_status(user_id)
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if result.get('code') == 0:
                # API调用成功
                data = result.get('data', {})
                is_active = data.get('status') == 'Active'

                status = BrowserStatus(
                    user_id=user_id,
                    name=name,
                    is_active=is_active,
                    last_check=current_time,
                    status="正常",
                    error_count=0
                )
                return status
            else:
                # API调用失败
                return BrowserStatus(
                    user_id=user_id,
                    name=name,
                    is_active=False,
                    last_check=current_time,
                    status="异常",
                    error_count=1,
                    last_error=result.get('msg', '未知错误')
                )

        except Exception as e:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return BrowserStatus(
                user_id=user_id,
                name=name,
                is_active=False,
                last_check=current_time,
                status="离线",
                error_count=1,
                last_error=str(e)
            )

    def check_all_browsers(self, show_progress: bool = True) -> MonitorReport:
        """
        检查所有浏览器状态

        Args:
            show_progress: 是否显示进度

        Returns:
            监控报告
        """
        # 获取所有配置
        result = self.api.list_profiles(page_size=1000)

        if result.get('code') != 0:
            print(f"{Fore.RED}获取配置列表失败: {result.get('msg')}")
            return MonitorReport(0, 0, 0, 0, 0, 0, "", [])

        profiles = result.get('data', {}).get('list', [])
        total = len(profiles)

        if show_progress:
            print(f"\n{Fore.YELLOW}开始检查 {total} 个浏览器环境...")

        statuses = []
        active_count = 0
        normal_count = 0
        abnormal_count = 0
        offline_count = 0

        for i, profile in enumerate(profiles, 1):
            user_id = profile.get('user_id')
            name = profile.get('name', f'Browser_{user_id}')

            status = self.check_single_browser(user_id, name)
            statuses.append(status)

            # 统计
            if status.is_active:
                active_count += 1
            if status.status == "正常":
                normal_count += 1
            elif status.status == "异常":
                abnormal_count += 1
            elif status.status == "离线":
                offline_count += 1

            # 保存历史
            if user_id not in self.status_history:
                self.status_history[user_id] = []
            self.status_history[user_id].append(status)
            # 只保留最近50条记录
            if len(self.status_history[user_id]) > 50:
                self.status_history[user_id] = self.status_history[user_id][-50:]

            if show_progress:
                status_icon = "✓" if status.status == "正常" else "✗"
                active_text = "运行中" if status.is_active else "未运行"
                print(f"[{i}/{total}] {status_icon} {name} - {active_text} - {status.status}")

        check_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        inactive_count = total - active_count

        report = MonitorReport(
            total=total,
            active=active_count,
            inactive=inactive_count,
            normal=normal_count,
            abnormal=abnormal_count,
            offline=offline_count,
            check_time=check_time,
            details=statuses
        )

        if show_progress:
            self._print_report(report)

        return report

    def _print_report(self, report: MonitorReport):
        """
        打印监控报告

        Args:
            report: 监控报告
        """
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.CYAN}状态监控报告 - {report.check_time}")
        print(f"{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.WHITE}总计: {report.total} 个")
        print(f"{Fore.GREEN}运行中: {report.active} 个  {Fore.YELLOW}未运行: {report.inactive} 个")
        print(f"{Fore.GREEN}正常: {report.normal} 个  "
              f"{Fore.YELLOW}异常: {report.abnormal} 个  "
              f"{Fore.RED}离线: {report.offline} 个")

        # 显示异常详情
        abnormal_browsers = [s for s in report.details if s.status in ["异常", "离线"]]
        if abnormal_browsers:
            print(f"\n{Fore.RED}异常详情:")
            for status in abnormal_browsers[:10]:  # 只显示前10个
                print(f"  {status.name}: {status.status} - {status.last_error}")
            if len(abnormal_browsers) > 10:
                print(f"  ... 还有 {len(abnormal_browsers) - 10} 个")

        print(f"{Fore.CYAN}{'=' * 60}\n")

    def save_report(self, report: MonitorReport, filename: Optional[str] = None):
        """
        保存监控报告到文件

        Args:
            report: 监控报告
            filename: 文件名
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"监控报告_{timestamp}.json"

        try:
            data = asdict(report)
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"{Fore.GREEN}报告已保存到: {filename}")
        except Exception as e:
            print(f"{Fore.RED}保存报告失败: {e}")

    def get_browser_history(self, user_id: str) -> List[BrowserStatus]:
        """
        获取浏览器历史状态

        Args:
            user_id: 浏览器ID

        Returns:
            状态历史列表
        """
        return self.status_history.get(user_id, [])

    def get_abnormal_browsers(self) -> List[str]:
        """
        获取异常浏览器ID列表

        Returns:
            异常浏览器ID列表
        """
        abnormal = []
        for user_id, history in self.status_history.items():
            if history and history[-1].status != "正常":
                abnormal.append(user_id)
        return abnormal

    def start_continuous_monitoring(self, interval: int = 300):
        """
        开始持续监控

        Args:
            interval: 检查间隔（秒）
        """
        if self.monitoring:
            print(f"{Fore.YELLOW}监控已在运行中")
            return

        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        print(f"{Fore.GREEN}持续监控已启动，间隔: {interval}秒")

    def stop_continuous_monitoring(self):
        """停止持续监控"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        print(f"{Fore.YELLOW}持续监控已停止")

    def _monitor_loop(self, interval: int):
        """
        监控循环

        Args:
            interval: 检查间隔（秒）
        """
        while self.monitoring:
            try:
                print(f"\n{Fore.CYAN}[{datetime.now().strftime('%H:%M:%S')}] 开始定期检查...")
                report = self.check_all_browsers(show_progress=False)
                self._print_report(report)

                # 如果有异常，保存报告
                if report.abnormal > 0 or report.offline > 0:
                    self.save_report(report)

                # 等待下次检查
                time.sleep(interval)

            except Exception as e:
                print(f"{Fore.RED}监控出错: {e}")
                time.sleep(interval)

    def get_statistics(self) -> Dict:
        """
        获取监控统计信息

        Returns:
            统计信息字典
        """
        total_checks = sum(len(history) for history in self.status_history.values())
        total_browsers = len(self.status_history)

        if total_browsers == 0:
            return {
                "总浏览器数": 0,
                "总检查次数": 0,
                "平均检查次数": 0
            }

        # 计算最近状态
        latest_statuses = [history[-1] for history in self.status_history.values() if history]
        normal = sum(1 for s in latest_statuses if s.status == "正常")
        abnormal = sum(1 for s in latest_statuses if s.status == "异常")
        offline = sum(1 for s in latest_statuses if s.status == "离线")

        return {
            "总浏览器数": total_browsers,
            "总检查次数": total_checks,
            "平均检查次数": round(total_checks / total_browsers, 2),
            "最近状态-正常": normal,
            "最近状态-异常": abnormal,
            "最近状态-离线": offline
        }


if __name__ == "__main__":
    # 测试代码
    print("账号状态监控器测试\n")

    monitor = StatusMonitor()

    # 检查所有浏览器
    report = monitor.check_all_browsers()

    # 保存报告
    monitor.save_report(report)

    # 获取统计
    stats = monitor.get_statistics()
    print("\n监控统计:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

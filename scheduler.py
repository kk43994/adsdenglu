import schedule
import time
import threading
from datetime import datetime
from typing import Callable, Optional, List, Dict
import json


class TaskScheduler:
    """定时任务调度器"""

    def __init__(self):
        self.tasks = []
        self.is_running = False
        self.thread = None
        self.task_history = []

    def add_daily_task(self, time_str: str, func: Callable, name: str = ""):
        """
        添加每日定时任务

        Args:
            time_str: 时间字符串，格式 "HH:MM"
            func: 要执行的函数
            name: 任务名称
        """
        job = schedule.every().day.at(time_str).do(func)
        self.tasks.append({
            "name": name or func.__name__,
            "type": "daily",
            "time": time_str,
            "job": job,
            "func": func
        })

    def add_hourly_task(self, func: Callable, name: str = ""):
        """添加每小时任务"""
        job = schedule.every().hour.do(func)
        self.tasks.append({
            "name": name or func.__name__,
            "type": "hourly",
            "job": job,
            "func": func
        })

    def add_interval_task(self, minutes: int, func: Callable, name: str = ""):
        """
        添加间隔任务

        Args:
            minutes: 间隔分钟数
            func: 要执行的函数
            name: 任务名称
        """
        job = schedule.every(minutes).minutes.do(func)
        self.tasks.append({
            "name": name or func.__name__,
            "type": "interval",
            "interval": minutes,
            "job": job,
            "func": func
        })

    def start(self):
        """启动调度器"""
        if not self.is_running:
            self.is_running = True
            self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
            self.thread.start()
            print(f"✅ 任务调度器已启动，共 {len(self.tasks)} 个任务")

    def stop(self):
        """停止调度器"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=2)
        print("⏹ 任务调度器已停止")

    def _run_scheduler(self):
        """运行调度器循环"""
        while self.is_running:
            schedule.run_pending()
            time.sleep(1)

    def get_tasks(self) -> List[Dict]:
        """获取任务列表"""
        return [{
            "name": task["name"],
            "type": task["type"],
            "time": task.get("time"),
            "interval": task.get("interval")
        } for task in self.tasks]

    def remove_task(self, name: str):
        """移除任务"""
        for task in self.tasks:
            if task["name"] == name:
                schedule.cancel_job(task["job"])
                self.tasks.remove(task)
                return True
        return False

    def run_task_once(self, name: str):
        """立即执行一次任务"""
        for task in self.tasks:
            if task["name"] == name:
                try:
                    task["func"]()
                    self._log_execution(name, "手动执行", True)
                    return True
                except Exception as e:
                    self._log_execution(name, "手动执行", False, str(e))
                    return False
        return False

    def _log_execution(self, task_name: str, trigger: str, success: bool, error: str = ""):
        """记录任务执行"""
        log_entry = {
            "task": task_name,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "trigger": trigger,
            "success": success,
            "error": error
        }
        self.task_history.append(log_entry)

        # 保持历史记录在1000条以内
        if len(self.task_history) > 1000:
            self.task_history = self.task_history[-1000:]

    def save_history(self, filepath: str):
        """保存执行历史"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.task_history, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存历史失败: {e}")
            return False


class AccountHealthChecker:
    """账号健康度检测器"""

    def __init__(self, api_client, account_manager):
        self.api = api_client
        self.account_manager = account_manager
        self.health_data = {}

    def check_all_accounts(self) -> Dict:
        """检查所有账号健康度"""
        results = {}
        accounts = self.account_manager.accounts

        for account in accounts:
            health = self.check_account_health(account)
            results[account.username] = health
            self.health_data[account.username] = {
                "health": health,
                "check_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

        return results

    def check_account_health(self, account) -> Dict:
        """
        检查单个账号健康度

        Returns:
            健康度数据字典
        """
        health = {
            "score": 100,  # 满分100
            "status": "健康",
            "issues": []
        }

        # 检查配置状态
        if account.status != "已配置" and account.status != "登录成功":
            health["score"] -= 30
            health["issues"].append(f"状态异常: {account.status}")

        # 检查是否有浏览器ID
        if not account.browser_id:
            health["score"] -= 20
            health["issues"].append("未分配浏览器")

        # 检查代理配置
        if not account.proxy_host:
            health["score"] -= 10
            health["issues"].append("未配置代理")

        # 检查浏览器是否可用
        if account.browser_id:
            try:
                status = self.api.check_browser_status(account.browser_id)
                if status.get("code") != 0:
                    health["score"] -= 20
                    health["issues"].append("浏览器不可用")
            except:
                health["score"] -= 20
                health["issues"].append("浏览器检查失败")

        # 根据分数设置状态
        if health["score"] >= 80:
            health["status"] = "健康"
        elif health["score"] >= 60:
            health["status"] = "良好"
        elif health["score"] >= 40:
            health["status"] = "警告"
        else:
            health["status"] = "异常"

        return health

    def get_statistics(self) -> Dict:
        """获取健康度统计"""
        if not self.health_data:
            return {}

        total = len(self.health_data)
        healthy = sum(1 for v in self.health_data.values() if v["health"]["status"] == "健康")
        warning = sum(1 for v in self.health_data.values() if v["health"]["status"] == "警告")
        abnormal = sum(1 for v in self.health_data.values() if v["health"]["status"] == "异常")

        avg_score = sum(v["health"]["score"] for v in self.health_data.values()) / total if total > 0 else 0

        return {
            "总数": total,
            "健康": healthy,
            "警告": warning,
            "异常": abnormal,
            "平均分数": round(avg_score, 1),
            "健康率": f"{(healthy/total*100):.1f}%" if total > 0 else "0%"
        }

    def auto_repair(self, username: str) -> bool:
        """
        自动修复账号问题

        Args:
            username: 账号用户名

        Returns:
            是否修复成功
        """
        if username not in self.health_data:
            return False

        issues = self.health_data[username]["health"]["issues"]
        account = next((a for a in self.account_manager.accounts if a.username == username), None)

        if not account:
            return False

        fixed = False

        for issue in issues:
            if "未分配浏览器" in issue:
                # 尝试创建新的浏览器配置
                # TODO: 调用创建浏览器的API
                pass

            elif "未配置代理" in issue:
                # 尝试分配可用代理
                # TODO: 从代理池分配代理
                pass

            elif "状态异常" in issue:
                # 尝试重新登录
                # TODO: 调用自动登录
                pass

        return fixed


class AutomationTasks:
    """自动化任务集合"""

    def __init__(self, api_client, account_manager):
        self.api = api_client
        self.account_manager = account_manager
        self.health_checker = AccountHealthChecker(api_client, account_manager)

    def daily_health_check(self):
        """每日健康检查"""
        print(f"[{datetime.now()}] 开始每日健康检查...")
        results = self.health_checker.check_all_accounts()
        stats = self.health_checker.get_statistics()

        print(f"健康检查完成:")
        for key, value in stats.items():
            print(f"  {key}: {value}")

        # 保存报告
        report_file = f"health_report_{datetime.now().strftime('%Y%m%d')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "statistics": stats,
                "details": results
            }, f, ensure_ascii=False, indent=2)

        return results

    def auto_restart_failed_browsers(self):
        """自动重启失败的浏览器"""
        print(f"[{datetime.now()}] 检查并重启失败的浏览器...")
        restarted = 0

        for account in self.account_manager.accounts:
            if account.browser_id:
                try:
                    status = self.api.check_browser_status(account.browser_id)
                    if status.get("code") != 0:
                        # 尝试重新打开
                        result = self.api.open_browser(account.browser_id)
                        if result.get("code") == 0:
                            restarted += 1
                            print(f"  重启成功: {account.username}")
                except:
                    pass

        print(f"重启完成，共重启 {restarted} 个浏览器")
        return restarted

    def batch_check_login_status(self):
        """批量检查登录状态"""
        from auto_login import BatchAutoLogin

        print(f"[{datetime.now()}] 批量检查登录状态...")
        batch_login = BatchAutoLogin(self.api)
        status_dict = batch_login.check_all_status(self.account_manager.accounts)

        # 更新账号状态
        for username, status in status_dict.items():
            account = next((a for a in self.account_manager.accounts if a.username == username), None)
            if account:
                if status == "已登录":
                    account.status = "登录成功"
                elif status == "未登录":
                    account.status = "需要登录"

        self.account_manager.save_accounts()
        print(f"状态检查完成，共检查 {len(status_dict)} 个账号")
        return status_dict

    def cleanup_old_logs(self, days: int = 7):
        """清理旧日志文件"""
        import os
        from datetime import timedelta

        print(f"[{datetime.now()}] 清理 {days} 天前的日志...")
        cleaned = 0
        cutoff_date = datetime.now() - timedelta(days=days)

        for filename in os.listdir('.'):
            if filename.startswith('创建报告_') or filename.startswith('health_report_'):
                try:
                    # 从文件名提取日期
                    date_str = filename.split('_')[1].split('.')[0]
                    file_date = datetime.strptime(date_str[:8], '%Y%m%d')

                    if file_date < cutoff_date:
                        os.remove(filename)
                        cleaned += 1
                        print(f"  删除: {filename}")
                except:
                    continue

        print(f"清理完成，删除 {cleaned} 个文件")
        return cleaned


# 示例：设置定时任务
if __name__ == "__main__":
    from adspower_api import AdsPowerAPI
    from account_manager import AccountManager

    # 初始化
    api = AdsPowerAPI()
    account_manager = AccountManager()
    automation = AutomationTasks(api, account_manager)

    # 创建调度器
    scheduler = TaskScheduler()

    # 添加定时任务
    scheduler.add_daily_task("09:00", automation.daily_health_check, "每日健康检查")
    scheduler.add_hourly_task(automation.auto_restart_failed_browsers, "重启失败浏览器")
    scheduler.add_interval_task(30, automation.batch_check_login_status, "检查登录状态")
    scheduler.add_daily_task("02:00", lambda: automation.cleanup_old_logs(7), "清理旧日志")

    # 启动调度器
    scheduler.start()

    print("定时任务已配置:")
    for task in scheduler.get_tasks():
        print(f"  - {task['name']} ({task['type']})")

    try:
        # 保持运行
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        scheduler.stop()
        print("程序已退出")
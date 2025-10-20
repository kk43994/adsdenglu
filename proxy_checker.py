import requests
import time
import threading
from typing import List, Dict, Optional
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
from colorama import Fore


@dataclass
class ProxyInfo:
    """代理信息"""
    protocol: str  # http, https, socks5
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None

    def get_proxy_url(self) -> str:
        """获取代理URL"""
        if self.username and self.password:
            return f"{self.protocol}://{self.username}:{self.password}@{self.host}:{self.port}"
        return f"{self.protocol}://{self.host}:{self.port}"

    def get_proxy_dict(self) -> Dict:
        """获取代理字典格式"""
        proxy_url = self.get_proxy_url()
        return {
            "http": proxy_url,
            "https": proxy_url
        }


@dataclass
class ProxyCheckResult:
    """代理检查结果"""
    proxy: ProxyInfo
    is_valid: bool
    response_time: float  # 响应时间(秒)
    ip_address: Optional[str] = None  # 代理IP地址
    location: Optional[str] = None  # 代理位置
    error: Optional[str] = None


class ProxyChecker:
    """代理健康检查器"""

    def __init__(self, timeout: int = 10, max_workers: int = 10):
        """
        初始化代理检查器

        Args:
            timeout: 超时时间(秒)
            max_workers: 最大并发数
        """
        self.timeout = timeout
        self.max_workers = max_workers
        self.test_urls = [
            "http://ipinfo.io/json",
            "http://ip-api.com/json",
            "https://api.ipify.org?format=json"
        ]

    def check_proxy(self, proxy: ProxyInfo, test_url: str = None) -> ProxyCheckResult:
        """
        检查单个代理

        Args:
            proxy: 代理信息
            test_url: 测试URL

        Returns:
            检查结果
        """
        if test_url is None:
            test_url = self.test_urls[0]

        start_time = time.time()

        try:
            proxies = proxy.get_proxy_dict()
            response = requests.get(
                test_url,
                proxies=proxies,
                timeout=self.timeout,
                verify=False
            )

            response_time = time.time() - start_time

            if response.status_code == 200:
                try:
                    data = response.json()
                    ip_address = data.get('ip') or data.get('query')
                    location = data.get('country') or data.get('city') or None

                    return ProxyCheckResult(
                        proxy=proxy,
                        is_valid=True,
                        response_time=response_time,
                        ip_address=ip_address,
                        location=location
                    )
                except:
                    return ProxyCheckResult(
                        proxy=proxy,
                        is_valid=True,
                        response_time=response_time
                    )
            else:
                return ProxyCheckResult(
                    proxy=proxy,
                    is_valid=False,
                    response_time=response_time,
                    error=f"HTTP {response.status_code}"
                )

        except requests.exceptions.Timeout:
            return ProxyCheckResult(
                proxy=proxy,
                is_valid=False,
                response_time=self.timeout,
                error="超时"
            )
        except requests.exceptions.ProxyError as e:
            return ProxyCheckResult(
                proxy=proxy,
                is_valid=False,
                response_time=time.time() - start_time,
                error=f"代理错误: {str(e)}"
            )
        except Exception as e:
            return ProxyCheckResult(
                proxy=proxy,
                is_valid=False,
                response_time=time.time() - start_time,
                error=str(e)
            )

    def batch_check_proxies(self, proxies: List[ProxyInfo],
                           show_progress: bool = True) -> List[ProxyCheckResult]:
        """
        批量检查代理

        Args:
            proxies: 代理列表
            show_progress: 是否显示进度

        Returns:
            检查结果列表
        """
        results = []
        total = len(proxies)
        completed = 0

        if show_progress:
            print(f"\n{Fore.YELLOW}开始检查 {total} 个代理...")
            print(f"{Fore.YELLOW}最大并发: {self.max_workers}, 超时: {self.timeout}秒\n")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_proxy = {
                executor.submit(self.check_proxy, proxy): proxy
                for proxy in proxies
            }

            for future in as_completed(future_to_proxy):
                result = future.result()
                results.append(result)
                completed += 1

                if show_progress:
                    status = f"{Fore.GREEN}✓" if result.is_valid else f"{Fore.RED}✗"
                    speed = f"{result.response_time:.2f}s"
                    location = result.location or "Unknown"
                    ip = result.ip_address or "Unknown"

                    print(f"[{completed}/{total}] {status} {result.proxy.host}:{result.proxy.port} "
                          f"- {speed} - {ip} ({location})")

        if show_progress:
            valid_count = sum(1 for r in results if r.is_valid)
            invalid_count = total - valid_count
            avg_time = sum(r.response_time for r in results if r.is_valid) / max(valid_count, 1)

            print(f"\n{Fore.CYAN}{'=' * 60}")
            print(f"{Fore.GREEN}有效: {valid_count} 个  "
                  f"{Fore.RED}无效: {invalid_count} 个  "
                  f"{Fore.YELLOW}平均响应: {avg_time:.2f}s")
            print(f"{Fore.CYAN}{'=' * 60}\n")

        return results

    def get_valid_proxies(self, proxies: List[ProxyInfo]) -> List[ProxyInfo]:
        """
        获取有效的代理列表

        Args:
            proxies: 代理列表

        Returns:
            有效代理列表
        """
        results = self.batch_check_proxies(proxies)
        return [r.proxy for r in results if r.is_valid]

    def sort_by_speed(self, results: List[ProxyCheckResult]) -> List[ProxyCheckResult]:
        """
        按响应速度排序

        Args:
            results: 检查结果列表

        Returns:
            排序后的结果
        """
        valid_results = [r for r in results if r.is_valid]
        return sorted(valid_results, key=lambda x: x.response_time)


def parse_proxy_string(proxy_str: str) -> Optional[ProxyInfo]:
    """
    解析代理字符串

    支持格式:
    - http://user:pass@host:port
    - socks5://user:pass@host:port
    - host:port:user:pass
    - host:port

    Args:
        proxy_str: 代理字符串

    Returns:
        代理信息对象
    """
    proxy_str = proxy_str.strip()

    try:
        # 格式1: protocol://user:pass@host:port
        if "://" in proxy_str:
            parts = proxy_str.split("://")
            protocol = parts[0]
            rest = parts[1]

            if "@" in rest:
                auth, address = rest.split("@")
                username, password = auth.split(":")
                host, port = address.split(":")
            else:
                username, password = None, None
                host, port = rest.split(":")

            return ProxyInfo(
                protocol=protocol,
                host=host,
                port=int(port),
                username=username,
                password=password
            )

        # 格式2: host:port:user:pass
        elif proxy_str.count(":") == 3:
            host, port, username, password = proxy_str.split(":")
            return ProxyInfo(
                protocol="http",
                host=host,
                port=int(port),
                username=username,
                password=password
            )

        # 格式3: host:port
        elif proxy_str.count(":") == 1:
            host, port = proxy_str.split(":")
            return ProxyInfo(
                protocol="http",
                host=host,
                port=int(port)
            )

    except Exception as e:
        print(f"{Fore.RED}解析代理失败: {proxy_str} - {e}")
        return None

    return None


def load_proxies_from_file(file_path: str) -> List[ProxyInfo]:
    """
    从文件加载代理列表

    Args:
        file_path: 文件路径

    Returns:
        代理列表
    """
    proxies = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    proxy = parse_proxy_string(line)
                    if proxy:
                        proxies.append(proxy)

        print(f"{Fore.GREEN}成功加载 {len(proxies)} 个代理")
        return proxies

    except FileNotFoundError:
        print(f"{Fore.RED}文件不存在: {file_path}")
        return []
    except Exception as e:
        print(f"{Fore.RED}加载代理失败: {e}")
        return []


if __name__ == "__main__":
    # 测试代码
    print("代理健康检查器测试\n")

    # 创建测试代理
    test_proxies = [
        ProxyInfo("http", "proxy1.example.com", 8080),
        ProxyInfo("http", "proxy2.example.com", 8080, "user", "pass"),
    ]

    # 创建检查器
    checker = ProxyChecker(timeout=10, max_workers=5)

    # 批量检查
    results = checker.batch_check_proxies(test_proxies)

    # 按速度排序
    sorted_results = checker.sort_by_speed(results)

    print("\n最快的代理:")
    for i, result in enumerate(sorted_results[:5], 1):
        print(f"{i}. {result.proxy.host}:{result.proxy.port} - {result.response_time:.2f}s")

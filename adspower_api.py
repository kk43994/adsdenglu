import requests
import json
import time
import random
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class ProxyConfig:
    """代理配置"""
    type: str  # http, https, socks5
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None


@dataclass
class BrowserProfile:
    """浏览器配置文件"""
    name: str
    group_id: str = "0"
    user_agent: Optional[str] = None
    proxy: Optional[ProxyConfig] = None
    fingerprint_config: Optional[Dict] = None
    remark: Optional[str] = None


class AdsPowerAPI:
    """AdsPower API 封装类"""

    def __init__(self, host: str = "localhost", port: int = 50325):
        """
        初始化 AdsPower API

        Args:
            host: API服务地址
            port: API服务端口
        """
        self.base_url = f"http://{host}:{port}"
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })

    def test_connection(self) -> bool:
        """测试API连接"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/status")
            return response.status_code == 200
        except:
            return False

    def create_profile(self, profile: BrowserProfile) -> Dict:
        """
        创建单个浏览器配置文件

        Args:
            profile: 浏览器配置

        Returns:
            创建结果
        """
        data = {
            "name": profile.name,
            "group_id": profile.group_id,
            "domain_name": "https://www.pinduoduo.com",
            "open_urls": ["https://www.pinduoduo.com"],
            "repeat_config": ["0", "0", "0", "0", "0"],  # 防重复配置
        }

        # 添加User Agent
        if profile.user_agent:
            data["user_agent"] = profile.user_agent

        # 添加代理配置
        if profile.proxy:
            data["user_proxy_config"] = {
                "proxy_type": profile.proxy.type,
                "proxy_host": profile.proxy.host,
                "proxy_port": profile.proxy.port,
                "proxy_user": profile.proxy.username or "",
                "proxy_password": profile.proxy.password or "",
                "proxy_soft": "other"
            }

        # 添加指纹配置
        if profile.fingerprint_config:
            data["fingerprint_config"] = profile.fingerprint_config

        # 添加备注
        if profile.remark:
            data["remark"] = profile.remark

        url = f"{self.base_url}/api/v1/user/create"
        response = self.session.post(url, json=data)
        return response.json()

    def batch_create_profiles(self, profiles: List[BrowserProfile],
                            delay: float = 0.5) -> List[Dict]:
        """
        批量创建浏览器配置文件

        Args:
            profiles: 配置文件列表
            delay: 创建间隔（秒）

        Returns:
            创建结果列表
        """
        results = []
        total = len(profiles)

        for i, profile in enumerate(profiles, 1):
            print(f"正在创建配置 {i}/{total}: {profile.name}")
            try:
                result = self.create_profile(profile)
                results.append({
                    "name": profile.name,
                    "success": result.get("code") == 0,
                    "data": result
                })

                if result.get("code") == 0:
                    print(f"✓ 成功创建: {profile.name}")
                else:
                    print(f"✗ 创建失败: {profile.name} - {result.get('msg')}")

            except Exception as e:
                print(f"✗ 创建异常: {profile.name} - {str(e)}")
                results.append({
                    "name": profile.name,
                    "success": False,
                    "error": str(e)
                })

            # 延迟，避免请求过快
            if i < total:
                time.sleep(delay)

        return results

    def delete_profile(self, user_id: str) -> Dict:
        """删除浏览器配置"""
        url = f"{self.base_url}/api/v1/user/delete"
        data = {"user_ids": [user_id]}
        response = self.session.post(url, json=data)
        return response.json()

    def list_profiles(self, page: int = 1, page_size: int = 100) -> Dict:
        """
        获取配置文件列表

        Args:
            page: 页码
            page_size: 每页数量

        Returns:
            配置文件列表
        """
        url = f"{self.base_url}/api/v1/user/list"
        params = {
            "page": page,
            "page_size": page_size
        }
        response = self.session.get(url, params=params)
        return response.json()

    def open_browser(self, user_id: str, ip_tab: bool = True) -> Dict:
        """
        打开浏览器

        Args:
            user_id: 配置ID
            ip_tab: 是否打开IP检测标签

        Returns:
            浏览器信息
        """
        url = f"{self.base_url}/api/v1/browser/start"
        params = {
            "user_id": user_id,
            "ip_tab": 1 if ip_tab else 0
        }
        response = self.session.get(url, params=params)
        return response.json()

    def close_browser(self, user_id: str) -> Dict:
        """关闭浏览器"""
        url = f"{self.base_url}/api/v1/browser/stop"
        params = {"user_id": user_id}
        response = self.session.get(url, params=params)
        return response.json()

    def check_browser_status(self, user_id: str) -> Dict:
        """检查浏览器状态"""
        url = f"{self.base_url}/api/v1/browser/active"
        params = {"user_id": user_id}
        response = self.session.get(url, params=params)
        return response.json()

    def create_group(self, group_name: str) -> Dict:
        """创建分组"""
        url = f"{self.base_url}/api/v1/group/create"
        data = {"group_name": group_name}
        response = self.session.post(url, json=data)
        return response.json()

    def list_groups(self) -> Dict:
        """获取分组列表"""
        url = f"{self.base_url}/api/v1/group/list"
        response = self.session.get(url)
        return response.json()


def generate_user_agents(count: int) -> List[str]:
    """
    生成随机User Agent列表

    Args:
        count: 生成数量

    Returns:
        User Agent列表
    """
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
    ]

    result = []
    for i in range(count):
        ua = random.choice(user_agents)
        result.append(ua)

    return result


def generate_fingerprint_config() -> Dict:
    """
    生成随机浏览器指纹配置

    Returns:
        指纹配置字典
    """
    screen_resolutions = [
        {"width": 1920, "height": 1080},
        {"width": 1366, "height": 768},
        {"width": 1440, "height": 900},
        {"width": 1536, "height": 864},
        {"width": 1600, "height": 900},
        {"width": 1680, "height": 1050}
    ]

    resolution = random.choice(screen_resolutions)

    return {
        "automatic_timezone": "1",  # 自动时区
        "webrtc": "1",  # WebRTC设置
        "location": "1",  # 定位设置
        "location_switch": "1",  # 定位开关
        "language": ["zh-CN", "zh", "en-US", "en"],  # 语言
        "screen_resolution": f"{resolution['width']}x{resolution['height']}",  # 屏幕分辨率
        "fonts": "1",  # 字体设置
        "canvas": "1",  # Canvas指纹
        "webgl_image": "1",  # WebGL图像
        "webgl_metadata": "1",  # WebGL元数据
        "audio": "1",  # 音频指纹
        "do_not_track": "1",  # DNT设置
        "hardware_concurrency": str(random.choice([4, 6, 8, 12, 16])),  # CPU核心数
        "device_memory": str(random.choice([4, 8, 16, 32])),  # 设备内存
    }


if __name__ == "__main__":
    # 测试代码
    api = AdsPowerAPI()

    # 测试连接
    if api.test_connection():
        print("✓ API连接成功")
    else:
        print("✗ API连接失败，请检查AdsPower是否运行")
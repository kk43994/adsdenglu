import json
import os
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from colorama import Fore


@dataclass
class BrowserTemplate:
    """浏览器配置模板"""
    name: str  # 模板名称
    description: str  # 模板描述
    platform: str  # 平台名称（拼多多、淘宝等）

    # 浏览器设置
    user_agent_pattern: str  # UA模式
    language: List[str]  # 语言设置
    timezone: str  # 时区
    webrtc: str  # WebRTC设置

    # 指纹设置
    canvas: str  # Canvas指纹
    webgl: str  # WebGL设置
    audio: str  # 音频指纹
    fonts: str  # 字体设置

    # 屏幕设置
    screen_resolutions: List[str]  # 支持的分辨率列表

    # 硬件设置
    hardware_concurrency_range: List[int]  # CPU核心数范围
    device_memory_range: List[int]  # 内存范围

    # 其他设置
    do_not_track: str  # DNT设置
    default_domain: str  # 默认域名
    open_urls: List[str]  # 默认打开的URLs


class TemplateManager:
    """配置模板管理器"""

    def __init__(self, template_file: str = "templates.json"):
        """
        初始化模板管理器

        Args:
            template_file: 模板文件路径
        """
        self.template_file = template_file
        self.templates: Dict[str, BrowserTemplate] = {}
        self._load_templates()
        self._init_default_templates()

    def _load_templates(self):
        """从文件加载模板"""
        if os.path.exists(self.template_file):
            try:
                with open(self.template_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for name, template_data in data.items():
                        self.templates[name] = BrowserTemplate(**template_data)
                print(f"{Fore.GREEN}成功加载 {len(self.templates)} 个模板")
            except Exception as e:
                print(f"{Fore.RED}加载模板失败: {e}")

    def _save_templates(self):
        """保存模板到文件"""
        try:
            data = {name: asdict(template) for name, template in self.templates.items()}
            with open(self.template_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"{Fore.GREEN}模板已保存")
        except Exception as e:
            print(f"{Fore.RED}保存模板失败: {e}")

    def _init_default_templates(self):
        """初始化默认模板"""
        # 如果没有模板，创建默认模板
        if not self.templates:
            # 拼多多模板
            self.templates["拼多多通用"] = BrowserTemplate(
                name="拼多多通用",
                description="拼多多平台通用配置，适合日常运营",
                platform="拼多多",
                user_agent_pattern="Chrome/120",
                language=["zh-CN", "zh", "en-US", "en"],
                timezone="Asia/Shanghai",
                webrtc="1",
                canvas="1",
                webgl="1",
                audio="1",
                fonts="1",
                screen_resolutions=[
                    "1920x1080", "1366x768", "1440x900",
                    "1536x864", "1600x900"
                ],
                hardware_concurrency_range=[4, 8],
                device_memory_range=[8, 16],
                do_not_track="1",
                default_domain="https://www.pinduoduo.com",
                open_urls=["https://www.pinduoduo.com"]
            )

            # 拼多多高配版
            self.templates["拼多多高配"] = BrowserTemplate(
                name="拼多多高配",
                description="高配置版本，更真实的指纹，适合重要账号",
                platform="拼多多",
                user_agent_pattern="Chrome/120",
                language=["zh-CN", "zh", "en-US", "en"],
                timezone="Asia/Shanghai",
                webrtc="1",
                canvas="1",
                webgl="1",
                audio="1",
                fonts="1",
                screen_resolutions=[
                    "1920x1080", "2560x1440", "3840x2160"
                ],
                hardware_concurrency_range=[8, 16],
                device_memory_range=[16, 32],
                do_not_track="1",
                default_domain="https://www.pinduoduo.com",
                open_urls=["https://www.pinduoduo.com"]
            )

            # 淘宝模板
            self.templates["淘宝通用"] = BrowserTemplate(
                name="淘宝通用",
                description="淘宝/天猫平台通用配置",
                platform="淘宝",
                user_agent_pattern="Chrome/120",
                language=["zh-CN", "zh", "en-US", "en"],
                timezone="Asia/Shanghai",
                webrtc="1",
                canvas="1",
                webgl="1",
                audio="1",
                fonts="1",
                screen_resolutions=[
                    "1920x1080", "1366x768", "1440x900"
                ],
                hardware_concurrency_range=[4, 8],
                device_memory_range=[8, 16],
                do_not_track="1",
                default_domain="https://www.taobao.com",
                open_urls=["https://www.taobao.com"]
            )

            # 亚马逊模板
            self.templates["亚马逊通用"] = BrowserTemplate(
                name="亚马逊通用",
                description="亚马逊平台配置，支持多国站点",
                platform="亚马逊",
                user_agent_pattern="Chrome/120",
                language=["en-US", "en"],
                timezone="America/New_York",
                webrtc="1",
                canvas="1",
                webgl="1",
                audio="1",
                fonts="1",
                screen_resolutions=[
                    "1920x1080", "1440x900", "1680x1050"
                ],
                hardware_concurrency_range=[4, 8],
                device_memory_range=[8, 16],
                do_not_track="1",
                default_domain="https://www.amazon.com",
                open_urls=["https://www.amazon.com"]
            )

            # 通用模板
            self.templates["通用标准"] = BrowserTemplate(
                name="通用标准",
                description="适用于大多数网站的标准配置",
                platform="通用",
                user_agent_pattern="Chrome/120",
                language=["zh-CN", "zh", "en-US", "en"],
                timezone="Asia/Shanghai",
                webrtc="1",
                canvas="1",
                webgl="1",
                audio="1",
                fonts="1",
                screen_resolutions=[
                    "1920x1080", "1366x768", "1440x900",
                    "1536x864", "1600x900", "1680x1050"
                ],
                hardware_concurrency_range=[4, 12],
                device_memory_range=[8, 16],
                do_not_track="1",
                default_domain="https://www.google.com",
                open_urls=["https://www.google.com"]
            )

            self._save_templates()

    def get_template(self, name: str) -> Optional[BrowserTemplate]:
        """
        获取指定模板

        Args:
            name: 模板名称

        Returns:
            模板对象
        """
        return self.templates.get(name)

    def list_templates(self) -> List[BrowserTemplate]:
        """获取所有模板列表"""
        return list(self.templates.values())

    def list_templates_by_platform(self, platform: str) -> List[BrowserTemplate]:
        """
        按平台筛选模板

        Args:
            platform: 平台名称

        Returns:
            模板列表
        """
        return [t for t in self.templates.values() if t.platform == platform]

    def add_template(self, template: BrowserTemplate) -> bool:
        """
        添加新模板

        Args:
            template: 模板对象

        Returns:
            是否成功
        """
        if template.name in self.templates:
            print(f"{Fore.RED}模板已存在: {template.name}")
            return False

        self.templates[template.name] = template
        self._save_templates()
        print(f"{Fore.GREEN}模板添加成功: {template.name}")
        return True

    def update_template(self, name: str, template: BrowserTemplate) -> bool:
        """
        更新模板

        Args:
            name: 原模板名称
            template: 新模板对象

        Returns:
            是否成功
        """
        if name not in self.templates:
            print(f"{Fore.RED}模板不存在: {name}")
            return False

        # 如果改名了，删除旧的
        if name != template.name:
            del self.templates[name]

        self.templates[template.name] = template
        self._save_templates()
        print(f"{Fore.GREEN}模板更新成功: {template.name}")
        return True

    def delete_template(self, name: str) -> bool:
        """
        删除模板

        Args:
            name: 模板名称

        Returns:
            是否成功
        """
        if name not in self.templates:
            print(f"{Fore.RED}模板不存在: {name}")
            return False

        del self.templates[name]
        self._save_templates()
        print(f"{Fore.GREEN}模板删除成功: {name}")
        return True

    def apply_template_to_config(self, template: BrowserTemplate) -> Dict:
        """
        将模板应用到浏览器配置

        Args:
            template: 模板对象

        Returns:
            AdsPower配置字典
        """
        import random

        # 随机选择一个分辨率
        resolution = random.choice(template.screen_resolutions)

        # 随机硬件配置
        hardware_concurrency = random.choice(
            range(template.hardware_concurrency_range[0],
                  template.hardware_concurrency_range[1] + 1)
        )
        device_memory = random.choice(template.device_memory_range)

        config = {
            "domain_name": template.default_domain,
            "open_urls": template.open_urls,
            "fingerprint_config": {
                "automatic_timezone": "1",
                "timezone": template.timezone,
                "webrtc": template.webrtc,
                "location": "1",
                "location_switch": "1",
                "language": template.language,
                "screen_resolution": resolution,
                "fonts": template.fonts,
                "canvas": template.canvas,
                "webgl_image": template.webgl,
                "webgl_metadata": template.webgl,
                "audio": template.audio,
                "do_not_track": template.do_not_track,
                "hardware_concurrency": str(hardware_concurrency),
                "device_memory": str(device_memory),
            }
        }

        return config

    def print_template_info(self, template: BrowserTemplate):
        """
        打印模板详细信息

        Args:
            template: 模板对象
        """
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.CYAN}模板名称: {Fore.WHITE}{template.name}")
        print(f"{Fore.CYAN}平台: {Fore.WHITE}{template.platform}")
        print(f"{Fore.CYAN}描述: {Fore.WHITE}{template.description}")
        print(f"{Fore.CYAN}{'=' * 60}")
        print(f"\n{Fore.YELLOW}浏览器设置:")
        print(f"  User-Agent: {template.user_agent_pattern}")
        print(f"  语言: {', '.join(template.language)}")
        print(f"  时区: {template.timezone}")
        print(f"\n{Fore.YELLOW}指纹设置:")
        print(f"  Canvas: {template.canvas}, WebGL: {template.webgl}, Audio: {template.audio}")
        print(f"\n{Fore.YELLOW}硬件设置:")
        print(f"  分辨率: {', '.join(template.screen_resolutions[:3])}...")
        print(f"  CPU核心: {template.hardware_concurrency_range[0]}-{template.hardware_concurrency_range[1]}")
        print(f"  内存: {template.device_memory_range[0]}-{template.device_memory_range[1]}GB")
        print(f"\n{Fore.YELLOW}默认URL:")
        print(f"  {template.default_domain}")
        print(f"{Fore.CYAN}{'=' * 60}\n")


if __name__ == "__main__":
    # 测试代码
    manager = TemplateManager()

    print("\n所有模板:")
    for template in manager.list_templates():
        print(f"- {template.name} ({template.platform}): {template.description}")

    print("\n拼多多模板:")
    pdd_templates = manager.list_templates_by_platform("拼多多")
    for template in pdd_templates:
        manager.print_template_info(template)

    print("\n应用模板到配置:")
    template = manager.get_template("拼多多通用")
    if template:
        config = manager.apply_template_to_config(template)
        print(json.dumps(config, ensure_ascii=False, indent=2))

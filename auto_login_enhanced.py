import time
import random
from typing import Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from colorama import Fore
from adspower_api import AdsPowerAPI


class AutoLoginManager:
    """自动登录管理器（增强版）"""

    def __init__(self, api: AdsPowerAPI = None):
        """
        初始化自动登录管理器

        Args:
            api: AdsPower API实例
        """
        self.api = api or AdsPowerAPI()

    def connect_to_browser(self, user_id: str) -> Optional[webdriver.Chrome]:
        """
        连接到AdsPower浏览器

        Args:
            user_id: 浏览器ID

        Returns:
            WebDriver实例
        """
        try:
            # 启动浏览器
            result = self.api.open_browser(user_id, ip_tab=False)

            if result.get('code') != 0:
                print(f"{Fore.RED}启动浏览器失败: {result.get('msg')}")
                return None

            # 获取调试端口
            data = result.get('data', {})
            webdriver_path = data.get('webdriver')
            debug_port = data.get('ws', {}).get('selenium')

            if not debug_port:
                print(f"{Fore.RED}获取调试端口失败")
                return None

            # 连接Selenium
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", debug_port)

            driver = webdriver.Chrome(options=options)
            print(f"{Fore.GREEN}成功连接到浏览器: {user_id}")

            return driver

        except Exception as e:
            print(f"{Fore.RED}连接浏览器异常: {e}")
            return None

    def human_like_type(self, element, text: str, min_delay: float = 0.05, max_delay: float = 0.15):
        """
        模拟人类打字

        Args:
            element: 输入元素
            text: 要输入的文本
            min_delay: 最小延迟（秒）
            max_delay: 最大延迟（秒）
        """
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(min_delay, max_delay))

    def human_like_click(self, driver, element):
        """
        模拟人类点击（带随机偏移）

        Args:
            driver: WebDriver实例
            element: 要点击的元素
        """
        actions = ActionChains(driver)

        # 移动到元素附近的随机位置
        offset_x = random.randint(-5, 5)
        offset_y = random.randint(-5, 5)

        actions.move_to_element_with_offset(element, offset_x, offset_y)
        actions.pause(random.uniform(0.1, 0.3))
        actions.click()
        actions.perform()

        time.sleep(random.uniform(0.5, 1.0))

    def random_scroll(self, driver):
        """
        随机滚动页面

        Args:
            driver: WebDriver实例
        """
        scroll_amount = random.randint(100, 300)
        driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
        time.sleep(random.uniform(0.5, 1.0))

    def wait_for_element(self, driver, by: By, value: str, timeout: int = 10):
        """
        等待元素出现

        Args:
            driver: WebDriver实例
            by: 定位方式
            value: 定位值
            timeout: 超时时间（秒）

        Returns:
            元素对象
        """
        try:
            element = WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            print(f"{Fore.RED}等待元素超时: {value}")
            return None

    def login_pinduoduo(self, driver, username: str, password: str) -> bool:
        """
        拼多多自动登录

        Args:
            driver: WebDriver实例
            username: 用户名
            password: 密码

        Returns:
            是否成功
        """
        try:
            print(f"\n{Fore.YELLOW}开始拼多多登录: {username}")

            # 访问拼多多登录页
            driver.get("https://mms.pinduoduo.com/")
            time.sleep(random.uniform(2, 3))

            # 等待登录表单
            print(f"{Fore.YELLOW}等待登录表单...")

            # 查找用户名输入框（可能需要根据实际页面调整选择器）
            try:
                # 尝试多种可能的选择器
                username_selectors = [
                    'input[placeholder*="手机号"]',
                    'input[type="text"]',
                    'input[name="username"]',
                    '#usernameId'
                ]

                username_input = None
                for selector in username_selectors:
                    try:
                        username_input = driver.find_element(By.CSS_SELECTOR, selector)
                        if username_input.is_displayed():
                            break
                    except:
                        continue

                if not username_input:
                    print(f"{Fore.RED}未找到用户名输入框")
                    return False

                # 输入用户名
                print(f"{Fore.YELLOW}输入用户名...")
                time.sleep(random.uniform(0.5, 1.0))
                self.human_like_type(username_input, username)

                # 查找密码输入框
                password_selectors = [
                    'input[type="password"]',
                    'input[placeholder*="密码"]',
                    'input[name="password"]'
                ]

                password_input = None
                for selector in password_selectors:
                    try:
                        password_input = driver.find_element(By.CSS_SELECTOR, selector)
                        if password_input.is_displayed():
                            break
                    except:
                        continue

                if not password_input:
                    print(f"{Fore.RED}未找到密码输入框")
                    return False

                # 输入密码
                print(f"{Fore.YELLOW}输入密码...")
                time.sleep(random.uniform(0.5, 1.0))
                self.human_like_type(password_input, password)

                # 查找登录按钮
                time.sleep(random.uniform(1, 2))

                login_button_selectors = [
                    'button[type="submit"]',
                    'button:contains("登录")',
                    'div.login-button',
                    'a.login-btn'
                ]

                login_button = None
                for selector in login_button_selectors:
                    try:
                        login_button = driver.find_element(By.CSS_SELECTOR, selector)
                        if login_button.is_displayed() and login_button.is_enabled():
                            break
                    except:
                        continue

                if not login_button:
                    print(f"{Fore.YELLOW}未找到登录按钮，尝试回车提交...")
                    password_input.send_keys('\n')
                else:
                    print(f"{Fore.YELLOW}点击登录按钮...")
                    self.human_like_click(driver, login_button)

                # 等待登录结果
                time.sleep(3)

                # 检查是否需要验证码
                if "验证" in driver.page_source or "滑动" in driver.page_source:
                    print(f"{Fore.YELLOW}需要人工处理验证码，等待30秒...")
                    time.sleep(30)

                # 检查是否登录成功
                current_url = driver.current_url
                if "mms.pinduoduo.com" in current_url and "login" not in current_url.lower():
                    print(f"{Fore.GREEN}✓ 登录成功!")
                    return True
                else:
                    print(f"{Fore.RED}✗ 登录失败")
                    return False

            except Exception as e:
                print(f"{Fore.RED}登录过程出错: {e}")
                return False

        except Exception as e:
            print(f"{Fore.RED}登录异常: {e}")
            import traceback
            traceback.print_exc()
            return False

    def batch_login(self, accounts: list, delay: float = 5.0) -> Dict:
        """
        批量自动登录

        Args:
            accounts: 账号列表 [{'user_id': 'xxx', 'username': 'xxx', 'password': 'xxx'}, ...]
            delay: 每次登录的延迟（秒）

        Returns:
            登录结果统计
        """
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.CYAN}开始批量自动登录")
        print(f"{Fore.CYAN}{'=' * 60}\n")

        success_count = 0
        failed_count = 0
        results = []

        for i, account in enumerate(accounts, 1):
            user_id = account.get('user_id')
            username = account.get('username')
            password = account.get('password')

            print(f"\n{Fore.CYAN}[{i}/{len(accounts)}] 处理账号: {username}")

            driver = None
            try:
                # 连接浏览器
                driver = self.connect_to_browser(user_id)
                if not driver:
                    print(f"{Fore.RED}连接浏览器失败")
                    failed_count += 1
                    results.append({
                        'username': username,
                        'success': False,
                        'error': '连接浏览器失败'
                    })
                    continue

                # 执行登录
                success = self.login_pinduoduo(driver, username, password)

                if success:
                    success_count += 1
                    results.append({
                        'username': username,
                        'success': True
                    })
                    print(f"{Fore.GREEN}✓ 账号 {username} 登录成功")
                else:
                    failed_count += 1
                    results.append({
                        'username': username,
                        'success': False,
                        'error': '登录失败'
                    })
                    print(f"{Fore.RED}✗ 账号 {username} 登录失败")

                # 保持浏览器打开，不关闭
                # 用户可以手动检查登录状态

            except Exception as e:
                failed_count += 1
                results.append({
                    'username': username,
                    'success': False,
                    'error': str(e)
                })
                print(f"{Fore.RED}✗ 账号 {username} 登录异常: {e}")

            finally:
                # 不关闭浏览器，让用户保持登录状态
                pass

            # 延迟到下一个账号
            if i < len(accounts):
                print(f"{Fore.YELLOW}等待 {delay} 秒...")
                time.sleep(delay)

        # 打印统计
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.CYAN}批量登录完成")
        print(f"{Fore.CYAN}{'=' * 60}")
        print(f"{Fore.GREEN}成功: {success_count} 个")
        print(f"{Fore.RED}失败: {failed_count} 个")
        print(f"{Fore.WHITE}总计: {len(accounts)} 个")
        print(f"{Fore.CYAN}{'=' * 60}\n")

        return {
            'success': success_count,
            'failed': failed_count,
            'total': len(accounts),
            'results': results
        }

    def save_cookies(self, driver, user_id: str, platform: str = "pinduoduo"):
        """
        保存浏览器Cookie

        Args:
            driver: WebDriver实例
            user_id: 浏览器ID
            platform: 平台名称
        """
        try:
            cookies = driver.get_cookies()
            cookie_file = f"cookies_{platform}_{user_id}.json"

            import json
            with open(cookie_file, 'w', encoding='utf-8') as f:
                json.dump(cookies, f, indent=2)

            print(f"{Fore.GREEN}Cookie已保存到: {cookie_file}")

        except Exception as e:
            print(f"{Fore.RED}保存Cookie失败: {e}")

    def load_cookies(self, driver, user_id: str, platform: str = "pinduoduo"):
        """
        加载浏览器Cookie

        Args:
            driver: WebDriver实例
            user_id: 浏览器ID
            platform: 平台名称
        """
        try:
            cookie_file = f"cookies_{platform}_{user_id}.json"

            if not os.path.exists(cookie_file):
                print(f"{Fore.YELLOW}Cookie文件不存在")
                return False

            import json
            with open(cookie_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)

            for cookie in cookies:
                driver.add_cookie(cookie)

            print(f"{Fore.GREEN}Cookie已加载")
            return True

        except Exception as e:
            print(f"{Fore.RED}加载Cookie失败: {e}")
            return False


if __name__ == "__main__":
    # 测试代码
    print("自动登录管理器测试\n")

    manager = AutoLoginManager()

    # 测试连接浏览器
    # driver = manager.connect_to_browser("your_user_id_here")
    # if driver:
    #     print("浏览器连接成功！")

import time
import random
from typing import Optional, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class PinduoduoAutoLogin:
    """拼多多自动登录模块"""

    def __init__(self, driver_path: Optional[str] = None):
        """
        初始化自动登录模块

        Args:
            driver_path: ChromeDriver路径
        """
        self.driver_path = driver_path
        self.driver = None
        self.wait = None

    def connect_to_adspower(self, debugger_address: str) -> bool:
        """
        连接到AdsPower浏览器

        Args:
            debugger_address: 调试地址，如 127.0.0.1:12345

        Returns:
            是否连接成功
        """
        try:
            options = webdriver.ChromeOptions()
            options.debugger_address = debugger_address

            if self.driver_path:
                self.driver = webdriver.Chrome(
                    executable_path=self.driver_path,
                    options=options
                )
            else:
                self.driver = webdriver.Chrome(options=options)

            self.wait = WebDriverWait(self.driver, 20)
            return True
        except Exception as e:
            print(f"连接浏览器失败: {e}")
            return False

    def login(self, username: str, password: str, verification_handler=None) -> Dict:
        """
        执行自动登录

        Args:
            username: 用户名/手机号
            password: 密码
            verification_handler: 验证码处理器（可选）

        Returns:
            登录结果字典
        """
        result = {
            "success": False,
            "message": "",
            "need_verification": False,
            "cookies": None
        }

        try:
            # 访问登录页面
            self.driver.get("https://mobile.pinduoduo.com/login.html")
            time.sleep(2)

            # 检测登录方式
            try:
                # 切换到账号密码登录
                password_login_btn = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), '账号密码登录')]"))
                )
                password_login_btn.click()
                time.sleep(1)
            except:
                pass

            # 输入账号
            username_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder='请输入手机号/用户名']"))
            )
            self._slow_type(username_input, username)
            time.sleep(0.5)

            # 输入密码
            password_input = self.driver.find_element(By.XPATH, "//input[@type='password']")
            self._slow_type(password_input, password)
            time.sleep(0.5)

            # 勾选协议（如果有）
            try:
                agreement_checkbox = self.driver.find_element(By.XPATH, "//input[@type='checkbox']")
                if not agreement_checkbox.is_selected():
                    agreement_checkbox.click()
            except:
                pass

            # 点击登录按钮
            login_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '登录')]")
            login_btn.click()

            # 等待登录结果
            time.sleep(3)

            # 检查是否需要验证码
            if self._check_verification_needed():
                result["need_verification"] = True

                if verification_handler:
                    # 调用验证码处理器
                    verification_code = verification_handler()
                    if verification_code:
                        self._handle_verification(verification_code)
                else:
                    result["message"] = "需要验证码"
                    return result

            # 检查登录是否成功
            if self._check_login_success():
                result["success"] = True
                result["message"] = "登录成功"
                result["cookies"] = self.driver.get_cookies()
            else:
                result["message"] = "登录失败，请检查账号密码"

        except TimeoutException:
            result["message"] = "登录超时"
        except Exception as e:
            result["message"] = f"登录异常: {str(e)}"

        return result

    def _slow_type(self, element, text: str):
        """
        模拟人工输入

        Args:
            element: 输入框元素
            text: 要输入的文本
        """
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))

    def _check_verification_needed(self) -> bool:
        """检查是否需要验证码"""
        try:
            # 检查是否有验证码相关元素
            verification_elements = [
                "//div[contains(@class, 'verification')]",
                "//div[contains(@class, 'captcha')]",
                "//div[contains(text(), '请完成验证')]",
                "//div[contains(text(), '滑动验证')]"
            ]

            for xpath in verification_elements:
                try:
                    self.driver.find_element(By.XPATH, xpath)
                    return True
                except:
                    continue

            return False
        except:
            return False

    def _handle_verification(self, verification_code: str):
        """
        处理验证码

        Args:
            verification_code: 验证码
        """
        try:
            # 输入验证码
            verification_input = self.driver.find_element(
                By.XPATH, "//input[@placeholder='请输入验证码']"
            )
            self._slow_type(verification_input, verification_code)

            # 提交验证码
            submit_btn = self.driver.find_element(
                By.XPATH, "//button[contains(text(), '确定')]"
            )
            submit_btn.click()

            time.sleep(2)
        except Exception as e:
            print(f"处理验证码失败: {e}")

    def _check_login_success(self) -> bool:
        """检查是否登录成功"""
        try:
            # 检查URL变化
            current_url = self.driver.current_url
            if "personal" in current_url or "home" in current_url:
                return True

            # 检查登录后才有的元素
            success_indicators = [
                "//div[contains(@class, 'user-info')]",
                "//div[contains(@class, 'personal')]",
                "//a[contains(text(), '退出')]"
            ]

            for xpath in success_indicators:
                try:
                    self.driver.find_element(By.XPATH, xpath)
                    return True
                except:
                    continue

            return False
        except:
            return False

    def handle_slider_verification(self):
        """处理滑块验证码"""
        try:
            # 等待滑块出现
            slider = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//div[@class='slider-button']"))
            )

            # 获取滑块和轨道的位置
            track = self.driver.find_element(By.XPATH, "//div[@class='slider-track']")
            track_width = track.size['width']

            # 模拟人工滑动
            action = ActionChains(self.driver)
            action.click_and_hold(slider)

            # 生成滑动轨迹
            distance = track_width - slider.size['width']
            tracks = self._generate_tracks(distance)

            for track in tracks:
                action.move_by_offset(track, 0)
                action.pause(random.uniform(0.01, 0.02))

            action.release().perform()

            time.sleep(2)
            return True

        except Exception as e:
            print(f"处理滑块验证失败: {e}")
            return False

    def _generate_tracks(self, distance: int) -> list:
        """
        生成滑动轨迹

        Args:
            distance: 滑动距离

        Returns:
            轨迹列表
        """
        tracks = []
        current = 0
        mid = distance * 0.6
        t = 0.2
        v = 0

        while current < distance:
            if current < mid:
                # 加速
                a = random.uniform(2, 4)
            else:
                # 减速
                a = -random.uniform(1, 3)

            v0 = v
            v = v0 + a * t
            move = v0 * t + 0.5 * a * t * t
            current += move
            tracks.append(round(move))

        # 修正最后的偏差
        tracks[-1] = tracks[-1] + distance - sum(tracks)

        return tracks

    def save_cookies(self, filepath: str):
        """
        保存Cookies到文件

        Args:
            filepath: 保存路径
        """
        try:
            import json
            cookies = self.driver.get_cookies()
            with open(filepath, 'w') as f:
                json.dump(cookies, f)
            return True
        except Exception as e:
            print(f"保存Cookies失败: {e}")
            return False

    def load_cookies(self, filepath: str):
        """
        从文件加载Cookies

        Args:
            filepath: Cookies文件路径
        """
        try:
            import json
            with open(filepath, 'r') as f:
                cookies = json.load(f)

            for cookie in cookies:
                self.driver.add_cookie(cookie)

            return True
        except Exception as e:
            print(f"加载Cookies失败: {e}")
            return False

    def check_login_status(self) -> bool:
        """检查当前登录状态"""
        try:
            self.driver.get("https://mobile.pinduoduo.com/personal.html")
            time.sleep(2)

            # 如果能访问个人中心，说明已登录
            if "personal" in self.driver.current_url:
                return True

            return False
        except:
            return False

    def close(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()


class BatchAutoLogin:
    """批量自动登录管理器"""

    def __init__(self, api_client):
        """
        初始化批量登录管理器

        Args:
            api_client: AdsPowerAPI客户端
        """
        self.api = api_client
        self.login_results = []

    def login_batch(self, accounts: list, max_concurrent: int = 5,
                   verification_handler=None) -> list:
        """
        批量登录账号

        Args:
            accounts: 账号列表
            max_concurrent: 最大并发数
            verification_handler: 验证码处理器

        Returns:
            登录结果列表
        """
        results = []

        for account in accounts:
            print(f"正在登录: {account.username}")

            # 打开浏览器
            browser_info = self.api.open_browser(account.browser_id)

            if browser_info.get("code") != 0:
                results.append({
                    "username": account.username,
                    "success": False,
                    "message": "无法打开浏览器"
                })
                continue

            # 获取调试地址
            debug_port = browser_info.get("data", {}).get("debug_port")
            debugger_address = f"127.0.0.1:{debug_port}"

            # 执行自动登录
            auto_login = PinduoduoAutoLogin()

            if auto_login.connect_to_adspower(debugger_address):
                result = auto_login.login(
                    account.username,
                    account.password,
                    verification_handler
                )

                results.append({
                    "username": account.username,
                    "success": result["success"],
                    "message": result["message"],
                    "cookies": result.get("cookies")
                })

                # 保存Cookies
                if result["success"] and result.get("cookies"):
                    cookie_file = f"cookies_{account.username}.json"
                    auto_login.save_cookies(cookie_file)
            else:
                results.append({
                    "username": account.username,
                    "success": False,
                    "message": "无法连接到浏览器"
                })

            # 延迟，避免过快
            time.sleep(random.uniform(3, 5))

        return results

    def check_all_status(self, accounts: list) -> dict:
        """
        检查所有账号登录状态

        Args:
            accounts: 账号列表

        Returns:
            状态字典
        """
        status_dict = {}

        for account in accounts:
            if not account.browser_id:
                status_dict[account.username] = "未配置"
                continue

            # 打开浏览器
            browser_info = self.api.open_browser(account.browser_id)

            if browser_info.get("code") != 0:
                status_dict[account.username] = "浏览器异常"
                continue

            # 获取调试地址
            debug_port = browser_info.get("data", {}).get("debug_port")
            debugger_address = f"127.0.0.1:{debug_port}"

            # 检查登录状态
            auto_login = PinduoduoAutoLogin()

            if auto_login.connect_to_adspower(debugger_address):
                is_logged_in = auto_login.check_login_status()
                status_dict[account.username] = "已登录" if is_logged_in else "未登录"
                auto_login.close()
            else:
                status_dict[account.username] = "连接失败"

            time.sleep(1)

        return status_dict


if __name__ == "__main__":
    # 测试代码
    login = PinduoduoAutoLogin()

    # 测试连接到AdsPower浏览器
    if login.connect_to_adspower("127.0.0.1:12345"):
        result = login.login("test_user", "test_password")
        print(f"登录结果: {result}")

        if result["success"]:
            login.save_cookies("test_cookies.json")
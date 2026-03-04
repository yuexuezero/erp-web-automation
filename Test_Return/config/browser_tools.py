# 导入selenium相关依赖
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# 注意：当从项目根目录运行时，需要使用完整的包路径
from config.config import IMPLICIT_WAIT, TEST_URL, TEST_USERNAME, TEST_PASSWORD

# 为 test_login.py 提供 WAIT_TIME 别名
WAIT_TIME = IMPLICIT_WAIT

# ====================== 封装：浏览器操作 ======================
def open_browser():
    """
    封装打开Edge浏览器的操作
    返回值：初始化好的浏览器driver对象
    """
    # 使用本地Edge驱动路径
    driver_path = r"D:\drivers\Edge\edgedriver_win64\msedgedriver.exe"
    # 开启浏览器日志记录 (用于捕获 Console Error)
    options = webdriver.EdgeOptions()
    # 忽略证书错误和不安全内容的提示
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--allow-running-insecure-content')
    # 设置日志级别为 ALL，以便捕获所有日志
    options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    # 开启远程调试端口，以便 MCP 工具连接
    options.add_argument('--remote-debugging-port=9222')
    
    driver = webdriver.Edge(service=Service(driver_path), options=options)
    # 通用配置
    # driver.maximize_window()  # 浏览器最大化 (已禁用)
    # 设置指定窗口大小 (1024x768) 并移动到左上角，避免遮挡终端
    driver.set_window_size(1024, 768)
    driver.set_window_position(0, 0)
    
    driver.implicitly_wait(10)  # 隐式等待10秒
    
    print("✅ 浏览器已成功打开 (窗口模式: 1024x768)")
    return driver

def close_browser(driver):
    """
    封装关闭浏览器的操作
    参数：driver - 已初始化的浏览器对象
    """
    if driver:
        driver.quit()  # 彻底关闭浏览器
        print("✅ 浏览器已成功关闭")

# ====================== 封装：显式等待工具函数 ======================

def wait_element(driver, locator, timeout=10):
    """
    等待元素可见
    :param driver: WebDriver对象
    :param locator: 元素定位符，如 (By.ID, "id")
    :param timeout: 超时时间（秒）
    :return: WebElement对象
    """
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located(locator)
    )

def wait_elements(driver, locator, timeout=10):
    """
    等待至少一个元素存在
    :param driver: WebDriver对象
    :param locator: 元素定位符
    :param timeout: 超时时间
    :return: WebElement列表
    """
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_all_elements_located(locator)
    )

def wait_clickable(driver, locator, timeout=10):
    """
    等待元素可点击
    :param driver: WebDriver对象
    :param locator: 元素定位符
    :param timeout: 超时时间
    :return: WebElement对象
    """
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable(locator)
    )

def wait_and_click(driver, locator, timeout=10):
    """
    等待元素可点击并执行点击
    :param driver: WebDriver对象
    :param locator: 元素定位符
    :param timeout: 超时时间
    """
    elem = wait_clickable(driver, locator, timeout)
    elem.click()
    return elem

def wait_loading_invisible(driver, timeout=10):
    """
    等待加载动画消失
    :param driver: WebDriver对象
    :param timeout: 超时时间
    """
    try:
        # 常见的 Element UI 加载遮罩类名
        loading_locator = (By.CLASS_NAME, "el-loading-mask")
        WebDriverWait(driver, timeout).until(
            EC.invisibility_of_element_located(loading_locator)
        )
    except:
        # 如果没有加载动画或超时，继续执行
        pass

# ====================== 封装：业务操作 ======================

def login(driver, username=TEST_USERNAME, password=TEST_PASSWORD):
    """
    封装通用的登录操作
    """
    try:
        driver.get(TEST_URL)
        
        # 使用封装的 wait_and_click
        wait_and_click(driver, (By.XPATH, "//span[text()='密码登录']"))
        
        # 使用封装的 wait_element
        username_input = wait_element(driver, (By.ID, "username"))
        username_input.clear()
        username_input.send_keys(username)
        
        driver.find_element(By.ID, "password").clear()
        driver.find_element(By.ID, "password").send_keys(password)
        
        wait_and_click(driver, (By.XPATH, "//button[contains(@class, 'loginBtn')]"))
        
        # 等待登录成功
        wait_element(driver, (By.XPATH, f"//span[text()='淇骏管理员']"))
        print(f"✅ 用户 {username} 登录操作已执行")
        
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        raise e

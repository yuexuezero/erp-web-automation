# test_cases/test_login.py
import sys
import os
import pytest
from selenium.webdriver.common.by import By

# 将项目根目录添加到 python 路径，以便能导入 config 包
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config.browser_tools import open_browser, close_browser, login, TEST_USERNAME

def test_login_success():
    """
    测试用例：验证正常登录功能
    """
    driver = None
    try:
        # 1. 打开浏览器
        driver = open_browser()
        
        # 2. 调用封装好的登录函数
        login(driver)
        
        # 3. 验证登录是否成功
        # 定位登录后显示的用户名元素
        # 注意：这里假设登录后页面会显示用户名，根据之前的代码
        username_display = driver.find_element(By.XPATH, f"//span[text()='淇骏管理员']").text
        
        # 4. 断言
        assert username_display == "淇骏管理员", "❌ 登录失败！页面未显示正确用户名"
        print("✅ 登录验证通过！")
        
    except Exception as e:
        pytest.fail(f"❌ 测试执行失败：{str(e)}")
        
    finally:
        # 5. 关闭浏览器
        close_browser(driver)

if __name__ == "__main__":
    # 允许直接运行此脚本
    # -v: 详细输出
    # -s: 禁用输出捕获，让 print 信息直接显示在控制台
    pytest.main(["-v", "-s", __file__])

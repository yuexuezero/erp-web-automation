import sys
import os
import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

# 将项目根目录添加到 python 路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 引入封装好的等待函数
from config.browser_tools import (
    open_browser, close_browser, login,
    wait_element, wait_elements, wait_clickable,
    wait_loading_invisible
)

class TestMenuTraversal:
    """
    测试类：遍历 ERP 系统三级菜单并检查控制台报错
    层级结构：
    - 一级菜单：左侧窄条图标（营销管理、财务管理等）
    - 二级菜单：左侧展开面板中的折叠项（组织管理等）
    - 三级菜单：二级菜单下的具体页面（单位信息等）
    """
    
    def setup_method(self):
        """打开浏览器并登录"""
        self.driver = open_browser()
        login(self.driver)
        # 等待页面初始加载完成
        wait_element(self.driver, (By.CLASS_NAME, "left_sidebar_list"), timeout=15)
        
    def teardown_method(self):
        """关闭浏览器"""
        if hasattr(self, 'driver'):
            close_browser(self.driver)

    def get_console_errors(self):
        """获取当前页面的 Error 级别日志"""
        try:
            logs = self.driver.get_log('browser')
            # 过滤出 SEVERE (Error) 级别的日志
            return [log for log in logs if log['level'] == 'SEVERE']
        except Exception as e:
            print(f"获取日志失败: {e}")
            return []

    def save_screenshot(self, name):
        """保存截图到 screenshots 目录"""
        screenshot_dir = os.path.join(os.path.dirname(__file__), 'screenshots')
        if not os.path.exists(screenshot_dir):
            os.makedirs(screenshot_dir)
        filename = f"{name}_{int(time.time())}.png"
        filepath = os.path.join(screenshot_dir, filename)
        self.driver.save_screenshot(filepath)
        print(f"   📷 已截图: {filename}")

    def test_traverse_menus(self):
        """
        核心测试逻辑：
        1. 识别一级菜单（左侧窄条）
        2. 识别二级菜单（中间面板折叠项）
        3. 识别三级菜单（具体页面）
        4. 验证点击与报错
        """
        driver = self.driver
        # 移除本地 wait 变量，使用封装函数
        
        print("\n🚀 开始执行三级菜单遍历测试...")
        
        # === 第一步：获取一级菜单列表 ===
        # 定位左侧窄条中的所有菜单项
        l1_xpath = "//div[contains(@class, 'left_sidebar_list')]/div[contains(@class, 'sysmanage')]"
        try:
            # 使用封装的 wait_elements
            l1_elements = wait_elements(driver, (By.XPATH, l1_xpath))
        except TimeoutException:
            print("❌ 未找到一级菜单元素，请检查页面是否加载成功")
            return

        l1_count = len(l1_elements)
        print(f"✅ 发现 {l1_count} 个一级菜单项")
        
        error_report = {}
        
        # 遍历一级菜单
        for i in range(l1_count):
            try:
                # 重新获取一级菜单元素，防止 StaleElementReferenceException
                l1_items = driver.find_elements(By.XPATH, l1_xpath)
                if i >= len(l1_items):
                    break
                current_l1 = l1_items[i]
                
                # 获取一级菜单名称 (尝试获取 title 属性或内部文本)
                l1_text = current_l1.get_attribute("title")
                if not l1_text:
                    l1_text = current_l1.text.strip()
                if not l1_text:
                    l1_text = f"一级菜单_{i+1}"
                
                print(f"\n👉 [一级] 进入: {l1_text}")
                
                # 点击一级菜单
                driver.execute_script("arguments[0].click();", current_l1)
                
                # 等待二级菜单容器出现（替代原来的 time.sleep）
                # 注意：这里我们等待的是 ul[@role='menubar'] 容器变为可见
                l2_container_xpath = "//ul[@role='menubar']"
                try:
                    # 使用封装的 wait_element
                    wait_element(driver, (By.XPATH, l2_container_xpath))
                except TimeoutException:
                    print(f"   ⚠️ {l1_text} 下未发现二级菜单容器，跳过")
                    continue
                
                # 获取所有二级菜单项 (el-submenu)
                l2_items_xpath = f"{l2_container_xpath}/li[contains(@class, 'el-submenu')]"
                l2_items = driver.find_elements(By.XPATH, l2_items_xpath)
                
                if not l2_items:
                    # 尝试查找直接的菜单项（没有子菜单的情况）
                    direct_items_xpath = f"{l2_container_xpath}/li[contains(@class, 'el-menu-item')]"
                    direct_items = driver.find_elements(By.XPATH, direct_items_xpath)
                    
                    if direct_items:
                        print(f"   ℹ️ 发现 {len(direct_items)} 个直接菜单项（无三级菜单）")
                        
                        # 遍历直接菜单项
                        for j in range(len(direct_items)):
                            try:
                                # 重新获取，防止 stale
                                direct_items = driver.find_elements(By.XPATH, direct_items_xpath)
                                if j >= len(direct_items):
                                    break
                                    
                                current_item = direct_items[j]
                                item_text = current_item.text.strip()
                                
                                full_path = f"{l1_text} > {item_text}"
                                print(f"     👉 [二级-直接] 点击: {item_text}")
                                
                                # 显式等待可点击 (封装函数)
                                wait_clickable(driver, (By.XPATH, f"({direct_items_xpath})[{j+1}]"))
                                driver.execute_script("arguments[0].click();", current_item)
                                
                                # 等待页面加载（替代 time.sleep）
                                wait_loading_invisible(driver)
                                
                                # 检查报错
                                errors = self.get_console_errors()
                                if errors:
                                    print(f"     ❌ 发现报错: {len(errors)} 条")
                                    error_report[full_path] = [e['message'] for e in errors]
                                    self.save_screenshot(f"error_{l1_text}_{item_text}")
                                else:
                                    print("     ✅ 页面正常")
                                    
                            except StaleElementReferenceException:
                                print(f"     ⚠️ 元素失效，跳过当前项")
                            except Exception as e:
                                print(f"     ⚠️ 操作异常: {e}")
                                error_report[f"{l1_text} > index_{j}"] = [str(e)]
                                
                    else:
                        print(f"   ⚠️ {l1_text} 下无任何菜单项")
                    continue
                
                print(f"   ✅ 发现 {len(l2_items)} 个二级菜单")
                
                # 遍历二级菜单
                for j in range(len(l2_items)):
                    # 重新获取二级菜单列表
                    l2_items = driver.find_elements(By.XPATH, l2_items_xpath)
                    if j >= len(l2_items):
                        break
                    current_l2 = l2_items[j]
                    
                    # 获取二级菜单名称
                    try:
                        l2_title_elem = current_l2.find_element(By.XPATH, ".//div[contains(@class, 'el-submenu__title')]//span")
                        l2_text = l2_title_elem.text.strip()
                    except:
                        l2_text = current_l2.text.split('\n')[0].strip()
                    
                    print(f"     📂 [二级] 展开: {l2_text}")
                    
                    # 检查是否已展开，未展开则点击
                    if "is-opened" not in current_l2.get_attribute("class"):
                        try:
                            title_xpath = ".//div[contains(@class, 'el-submenu__title')]"
                            click_target = current_l2.find_element(By.XPATH, title_xpath)
                            click_target.click()
                            
                            # 等待子菜单容器可见（替代 sleep）
                            # 等待当前 el-submenu 下的 ul[@role='menu'] 变为可见
                            try:
                                wait_element(driver, (By.XPATH, f"({l2_items_xpath})[{j+1}]//ul[@role='menu']"), timeout=2)
                            except TimeoutException:
                                pass # 可能已经展开或无动画
                        except Exception as e:
                            print(f"       ⚠️ 无法展开二级菜单: {e}")
                            continue

                    # === 第三步：获取三级菜单列表 ===
                    # 三级菜单在当前 el-submenu 下的 ul/li
                    l3_items_xpath = ".//ul[@role='menu']//li[contains(@class, 'el-menu-item')]"
                    l3_items = current_l2.find_elements(By.XPATH, l3_items_xpath)
                    
                    if not l3_items:
                        print(f"       ⚠️ {l2_text} 下无三级菜单")
                        continue
                        
                    print(f"       ✅ 发现 {len(l3_items)} 个三级菜单")
                    
                    # 遍历三级菜单
                    for k in range(len(l3_items)):
                        # 注意：点击三级菜单可能会刷新页面或跳转，导致 DOM 变化
                        # 因此需要重新定位一级 -> 二级 -> 三级
                        try:
                            # 1. 确保一级菜单选中（通常不需要重新点击，但为了保险）
                            # 2. 确保二级菜单展开
                            # 重新查找当前二级菜单
                            current_l2_ref = driver.find_elements(By.XPATH, l2_items_xpath)[j]
                            if "is-opened" not in current_l2_ref.get_attribute("class"):
                                current_l2_ref.find_element(By.XPATH, ".//div[contains(@class, 'el-submenu__title')]").click()
                                # 等待展开
                                try:
                                    wait_element(driver, (By.XPATH, f"({l2_items_xpath})[{j+1}]//ul[@role='menu']"), timeout=2)
                                except: pass
                            
                            # 3. 重新查找当前三级菜单
                            current_l3 = current_l2_ref.find_elements(By.XPATH, l3_items_xpath)[k]
                            
                            # 尝试更健壮地获取文本
                            l3_text = current_l3.get_attribute("textContent").strip()
                            if not l3_text:
                                l3_text = current_l3.text.strip()
                            if not l3_text:
                                # 尝试查找内部的 span
                                try:
                                    l3_text = current_l3.find_element(By.XPATH, ".//span").text.strip()
                                except: pass
                            if not l3_text:
                                l3_text = f"未命名菜单_{k+1}"
                                
                            full_path = f"{l1_text} > {l2_text} > {l3_text}"
                            print(f"         👉 [三级] 点击: {l3_text}")
                            
                            # 显式等待可点击 (封装函数)
                            # 由于 current_l3 可能会 stale，这里虽然传入了 element，但 wait_clickable 原理如果是 element 的话
                            # 其实 wait_clickable 接受 locator，这里如果传 element 会报错
                            # 所以我们需要构造一个 locator 或者直接用 element
                            # 既然我们已经有了 element，直接检查 is_enabled/is_displayed 即可，或者用 EC.element_to_be_clickable(element)
                            
                            # 为了使用封装的 wait_clickable(locator)，我们需要构造 locator
                            # 但这里是动态遍历，构造绝对 xpath 比较麻烦。
                            # 实际上 WebDriverWait(driver).until(EC.element_to_be_clickable(element)) 也是支持的
                            # 所以我们可以重载一下 wait_clickable 或者直接用 WebDriverWait
                            
                            WebDriverWait(driver, 10).until(EC.element_to_be_clickable(current_l3))
                            driver.execute_script("arguments[0].click();", current_l3)
                            
                            # 等待页面加载（替代 time.sleep）
                            wait_loading_invisible(driver)
                            
                            # 检查报错
                            errors = self.get_console_errors()
                            if errors:
                                print(f"         ❌ 发现报错: {len(errors)} 条")
                                error_report[full_path] = [e['message'] for e in errors]
                                self.save_screenshot(f"error_{l1_text}_{l3_text}")
                            else:
                                print("         ✅ 页面正常")
                                
                        except StaleElementReferenceException:
                            print(f"         ⚠️ 元素失效，跳过当前项")
                        except Exception as e:
                            print(f"         ⚠️ 操作异常: {e}")
                            error_report[f"{l1_text} > {l2_text} > index_{k}"] = [str(e)]

            except Exception as e:
                print(f"⚠️ 处理一级菜单 {i+1} 时出错: {e}")
                import traceback
                traceback.print_exc()

        # === 第四步：输出最终报告 ===
        print("\n" + "="*60)
        print("📄 最终测试报告")
        print("="*60)
        if not error_report:
            print("🎉 恭喜！所有遍历的页面均未发现控制台报错。")
        else:
            print(f"⚠️ 发现以下页面存在问题 ({len(error_report)} 个):")
            for page, errors in error_report.items():
                print(f"\n[页面] {page}")
                for err in errors:
                    print(f"  - {err}")
        
        # 验证是否至少遍历了一个菜单
        assert l1_count > 0, "未发现任何一级菜单，测试可能失败"
        print("="*60)

if __name__ == "__main__":
    pytest.main(["-v", "-s", __file__])

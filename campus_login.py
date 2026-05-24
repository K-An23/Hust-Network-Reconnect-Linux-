import time
import logging
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import os
from selenium.webdriver.chrome.service import Service

# === 配置区域 ===

USERNAME = ""       # 你的学号
PASSWORD = ""     # 你的密码 (注意：这里用了 Windows 代码里的密码，请确认是否正确)

# 建议先试基础 URL，让服务器自动识别 Linux 的 IP/MAC
# 如果基础 URL 不行，再从 Linux 浏览器 F12 抓包获取带参数的完整 URL
LOGIN_URL = "" # 登录页面 URL。注意这里的url一定要自己在浏览器试一下，是不是真的会跳转到校园网登录界面

TEST_URL = "https://www.baidu.com"
# =================

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def setup_driver():
    """配置无头 Chrome 浏览器 (使用本地固定驱动，支持离线启动)"""
    chrome_options = Options()
    chrome_options.add_argument('--headless=new') 
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-infobars')
    chrome_options.add_argument('--disable-extensions')
    chrome_options.add_argument('--disable-software-rasterizer')
    chrome_options.add_argument('--remote-debugging-port=0')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])

    # === 关键修改：指定本地驱动路径 ===
    # 请将下面的路径替换为你实际找到的 chromedriver 路径
    driver_path = f"/home/{USERNAME}/chromedriver"
    
    # 确保驱动文件有执行权限
    if not os.access(driver_path, os.X_OK):
        os.chmod(driver_path, 0o755)
        
    service = Service(executable_path=driver_path)
    
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(10)
        return driver
    except Exception as e:
        logging.error(f"Failed to initialize Chrome WebDriver: {e}")
        raise

def is_connected():
    """检查网络是否连通"""
    try:
        requests.get(TEST_URL, timeout=3)
        return True
    except:
        return False

def login_campus_network():
    """执行 Chrome Selenium 登录"""
    logging.info("Starting Chrome to login...")
    driver = None
    try:
        driver = setup_driver()
        driver.get(LOGIN_URL)
        
        # === 关键：使用 Windows 验证过的 ID ===
        # 等待用户名输入框出现
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "username"))
        )
        
        # 1. 填入用户名 (JS 注入，更稳定)
        driver.execute_script("document.getElementById('username').value = arguments[0];", USERNAME)
        
        # 2. 填入密码 (JS 注入, ID 为 'pwd')
        driver.execute_script("""
            var p = document.getElementById('pwd');
            if (p) { 
                p.style.display = 'block'; 
                p.value = arguments[0]; 
            }
        """, PASSWORD)
        
        # 3. 点击登录按钮 (ID 为 'loginLink')
        login_link = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "loginLink"))
        )
        login_link.click()
        
        logging.info("Login button clicked. Waiting for response...")
        time.sleep(3) # 等待服务器响应
        
        logging.info("Login action completed.")
        return True

    except Exception as e:
        logging.error(f"Login failed via Chrome Selenium: {e}")
        # 保存错误页面以便调试
        if driver:
            try:
                with open("/tmp/login_error_chrome.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                logging.info("Error page saved to /tmp/login_error_chrome.html")
            except: pass
        return False
    finally:
        if driver:
            driver.quit()

def main():
    logging.info("Campus Network Auto-Login (Chrome) Started.")
    while True:
        if not is_connected():
            logging.warning("Network disconnected. Trying to login via Chrome...")
            login_campus_network()
            time.sleep(5)
        else:
            logging.info("Network is connected.")
            time.sleep(60)
    

if __name__ == "__main__":
    main()
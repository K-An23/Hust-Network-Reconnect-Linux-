import os
import shutil
import logging
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# === 配置区域 ===
# 这是我们将驱动固定存放的位置，以后代码里都引用这个路径

USERNAME = ""    # 替换为你的实际 Linux 用户名
FIXED_DRIVER_PATH = f"/home/{USERNAME}/chromedriver"
# =================

def init_and_fix_driver():
    logging.info("Starting ChromeDriver initialization...")
    
    try:
        # 1. 使用 webdriver-manager 自动下载匹配当前 Chrome 版本的驱动
        # 这会返回下载后的驱动绝对路径
        driver_path = ChromeDriverManager().install()
        logging.info(f"Driver downloaded to cache: {driver_path}")
        
        # 2. 确保目标目录存在
        target_dir = os.path.dirname(FIXED_DRIVER_PATH)
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)
            
        # 3. 复制驱动到固定位置
        logging.info(f"Copying driver to fixed location: {FIXED_DRIVER_PATH}")
        shutil.copy(driver_path, FIXED_DRIVER_PATH)
        
        # 4. 赋予执行权限
        os.chmod(FIXED_DRIVER_PATH, 0o755)
        
        # 5. 验证
        if os.path.exists(FIXED_DRIVER_PATH) and os.access(FIXED_DRIVER_PATH, os.X_OK):
            logging.info(f"✅ SUCCESS! ChromeDriver is ready at {FIXED_DRIVER_PATH}")
            logging.info("You can now use this path in your main script.")
        else:
            logging.error("❌ FAILED! Could not verify the copied driver.")
            
    except Exception as e:
        logging.error(f"❌ ERROR during initialization: {e}")
        logging.error("Please ensure you have internet connection and Google Chrome installed.")

if __name__ == "__main__":
    init_and_fix_driver()
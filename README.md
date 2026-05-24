# Campus Network Auto-Login (HUST)

本项目用于在 Ubuntu Server 环境下，通过 Selenium + Chrome 实现华中科技大学（HUST）校园网的自动认证与断线重连。本项目仅适用于 Linux 环境， Windows环境的自动重连可参见 https://github.com/K-An23/Hust-Network-Reconnect

## ⚠️ 重要提示：配置前请阅读

本文档中的代码包含**占位符**，在部署前请务必根据你的实际环境进行替换：

1.  **用户名**：将代码中的 `<YOUR_USERNAME>` 替换为你的 Linux 登录用户名（可通过 `whoami` 查看）。
2.  **Python 路径**：将启动命令中的 `<PATH_TO_PYTHON>` 替换为你实际的 Python 解释器绝对路径。
    *   如果使用系统 Python，通常为 `/usr/bin/python3`。
    *   如果使用 Conda/Venv，请激活环境后运行 `which python` 获取路径。
3.  **账号密码**：请在 `campus_login.py` 中填入真实的学号和密码。

---

## 📂 项目结构

建议将所有脚本放在 `/opt/scripts/` 目录下，以保持系统整洁：

```text
/opt/scripts/
├── init_driver.py       # 驱动初始化脚本 (仅首次或更新 Chrome 时运行)
├── campus_login.py      # 核心自动登录脚本
└── README.md            # 本文档
```

驱动文件将存放在你的家目录下，避免权限问题：
`/home/<YOUR_USERNAME>/chromedriver`

---

## 🚀 快速开始

### 1. 安装系统依赖

首先安装 Google Chrome 浏览器及其所需的图形库依赖：

```bash
# 更新源
sudo apt update

# 安装 Chrome
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install ./google-chrome-stable_current_amd64.deb -y

# 验证安装是否成功。如果看到版本号输出（如 Google Chrome 120.0...），说明安装成功。
google-chrome --version

# 安装必要的图形库依赖 (防止 Chrome 在无头模式下崩溃)
sudo apt install -y \
libgtk-3-0 libdbus-glib-1-2 libxt6 libxrender1 libxcomposite1 \
libxcursor1 libxi6 libasound2t64 libpango-1.0-0 libpangocairo-1.0-0 \
libgdk-pixbuf2.0-0 libcairo2 libatk1.0-0t64 libatk-bridge2.0-0t64 \
libnss3 libnspr4 libdrm2 libgbm1 libxkbcommon0 libwayland-client0 \
libwayland-cursor0 libwayland-egl1 libxshmfence1 libglu1-mesa \
libfontconfig1 libfreetype6
```

### 2. 安装 Python 依赖

在你的 Python 环境中安装所需库：

```bash
# 如果你使用虚拟环境或 Conda，请先激活它
# conda activate <your_env_name>
# source <your_venv>/bin/activate

pip install selenium webdriver-manager requests
```

### 3. 初始化驱动 (首次部署必做)

将 init_driver.py 的第13行中的 USERNAME 替换为你的实际 Linux 用户名

**注意：** 此步骤需要联网，且使用你实际的 Python 解释器。

```bash
cd /opt/scripts

# 请将 <PATH_TO_PYTHON> 替换为你实际的 Python 路径
# 例如: /usr/bin/python3 或 /home/user/miniconda3/envs/myenv/bin/python
<PATH_TO_PYTHON> init_driver.py

# 测试驱动是否能正常运行，如果输出了版本号（如 ChromeDriver 148.0...），说明驱动已经完美就绪！
/home/<USERNAME>/chromedriver_temp --version
```

看到 `✅ SUCCESS!` 即表示驱动已准备好。



### 4. 测试运行

修改 campus_login.py 中的学号和密码后，再运行：

```bash
# 同样使用实际的 Python 路径
<PATH_TO_PYTHON> campus_login.py
```

如果看到 `Login action completed.` 且 `ping www.baidu.com` 通畅，说明成功。按 `Ctrl+C` 停止。

推荐断网后再尝试一下。

### 5. 部署为 Systemd 服务

创建 `/etc/systemd/system/campus-network.service`：

```ini
[Unit]
Description=Campus Network Auto-Login via Selenium Chrome
After=network.target

[Service]
Type=simple
# 将 <USERNAME> 替换为你的实际用户名
User=<USERNAME>
Group=<USERNAME>
WorkingDirectory=/opt/scripts

# 【重要】将 <PATH_TO_PYTHON> 替换为你实际的 Python 解释器绝对路径
ExecStart=<PATH_TO_PYTHON> /opt/scripts/campus_login.py

Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

启用并启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable campus-network
sudo systemctl start campus-network
sudo systemctl status campus-network
```

## 🔍 维护指南

### 查看日志
```bash
sudo journalctl -u campus-network -f
```

### 常见问题
1. **Permission denied**: 确保 `chromedriver` 文件位于你的家目录 (`/home/<user>/`) 且有执行权限 (`chmod +x`)。
2. **SessionNotCreatedException**: 通常是因为 Chrome 版本与驱动版本不匹配，请重新运行 `init_driver.py`。这里需要说明，如果 Chrome 自动更新了，那么自动重连将会因为本地驱动和浏览器版本不匹配而失败，因此建议直接停止 Chrome 的更新。
```
sudo apt-mark hold google-chrome-stable
```

3. **Login Failed**: 检查网页元素 ID (`username`, `pwd`, `loginLink`) 是否与学校当前页面一致。

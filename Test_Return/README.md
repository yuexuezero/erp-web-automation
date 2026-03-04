# ERP Automated Testing Framework

> 基于 Selenium + Pytest 构建的 ERP 系统自动化测试框架，专注于回归测试与页面健康度巡检。

## 📋 功能特性

- **全自动登录**: 封装标准登录流程，支持多环境配置。
- **智能菜单遍历**: 自动识别系统左侧导航栏结构（支持一级、二级、三级嵌套菜单及无子级菜单场景）。
- **异常捕获**: 实时监控浏览器控制台（Console），自动捕获 `SEVERE` 级别报错。
- **证据留存**: 发现报错时自动截图，文件名包含精确的菜单路径与时间戳。
- **高性能执行**: 采用显式等待（Explicit Wait）与 Loading 遮罩检测技术，替代低效的强制等待，执行效率提升 30% 以上。

## 🛠️ 系统要求

- **操作系统**: Windows / macOS / Linux
- **Python**: 3.8+ (推荐 3.12+)
- **浏览器**: Microsoft Edge (需与 WebDriver 版本匹配)
- **依赖库**: 见 `requirements.txt`

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone <repository_url>
cd Test_Return
```

### 2. 安装依赖
建议使用虚拟环境管理依赖：
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. 配置环境
检查并修改 `config/config.py` 中的配置项：
```python
# 测试地址
TEST_URL = "http://61.49.194.114:18085/task_web/#/login"
# 测试账号
TEST_USERNAME = "your_username"
TEST_PASSWORD = "your_password"
```

### 4. 配置 WebDriver
下载与您 Edge 浏览器版本匹配的 `msedgedriver`，并确保其路径在 `config/browser_tools.py` 中正确配置，或将其加入系统环境变量。
> 当前默认路径: `D:\drivers\Edge\edgedriver_win64\msedgedriver.exe`

## 📂 目录结构

```text
Test_Return/
├── config/                 # [配置层]
│   ├── config.py           # 全局配置（URL、账号、等待时间）
│   └── browser_tools.py    # 浏览器操作封装（启动、登录、智能等待）
├── test_cases/             # [测试层]
│   ├── test_login.py       # 登录功能冒烟测试
│   ├── test_menu_traversal.py # 核心：全站菜单遍历巡检
│   └── screenshots/        # [产物] 自动保存的错误截图
├── requirements.txt        # 项目依赖列表
└── README.md               # 项目说明文档
```

## ⚙️ 核心配置说明

| 文件路径 | 配置项 | 说明 |
| :--- | :--- | :--- |
| `config/config.py` | `TEST_URL` | ERP 系统登录页地址 |
| `config/config.py` | `IMPLICIT_WAIT` | 全局隐式等待时间（秒） |
| `config/browser_tools.py` | `driver_path` | WebDriver 可执行文件路径 |
| `config/browser_tools.py` | `wait_loading_invisible` | 核心等待函数，检测 `el-loading-mask` 消失 |

## 🏃‍♂️ 运行测试

### 运行所有测试
```bash
pytest -v -s
```

### 运行特定测试脚本
**1. 登录功能验证**
```bash
pytest test_cases/test_login.py -v -s
```

**2. 全站菜单遍历巡检**
```bash
pytest test_cases/test_menu_traversal.py -v -s
```

### 生成测试报告
如果安装了 `pytest-html`：
```bash
pytest --html=report.html
```

## 🧩 API 简要文档

**`browser_tools.wait_element(driver, locator, timeout=10)`**
> 等待元素在 DOM 中出现并可见。

**`browser_tools.wait_clickable(driver, locator, timeout=10)`**
> 等待元素可见且可点击。

**`browser_tools.wait_loading_invisible(driver, timeout=10)`**
> 智能等待 Element UI 的加载遮罩层（`el-loading-mask`）消失，用于替代 `time.sleep`。

## 🤝 贡献指南

1.  Fork 本仓库
2.  新建分支: `git checkout -b feature/AmazingFeature`
3.  提交更改: `git commit -m 'Add some AmazingFeature'`
4.  推送到分支: `git push origin feature/AmazingFeature`
5.  提交 Pull Request

## ❓ 常见问题

**Q: 启动时报错 `Message: 'msedgedriver' executable needs to be in PATH`**
A: 请检查 `config/browser_tools.py` 中的 `driver_path` 是否指向了正确的驱动文件路径，或将驱动所在目录添加到系统环境变量 Path 中。

**Q: 菜单点击失败或找不到元素**
A: 可能是页面加载过慢导致。系统已内置智能等待，但如果网络极差，可尝试在 `config/config.py` 中增加 `IMPLICIT_WAIT` 的值。



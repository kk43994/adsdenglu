# AdsPower 批量配置系统 v2.0

专业的 AdsPower 浏览器环境批量管理工具

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动程序

```bash
python 启动.py
```

或直接运行命令行版本：

```bash
python main.py
```

### 3. 确保 AdsPower 运行

- 启动 AdsPower 浏览器
- 开启本地API服务（自动化 -> API -> 开启本地API）
- 默认端口：50325

## 主要功能

### 基础功能
- ✅ 批量创建100个或自定义数量的浏览器环境
- ✅ 导入账号信息（支持Excel/CSV/JSON/TXT）
- ✅ 导入代理列表
- ✅ 账号统计查看

### v2.0 新增功能
- ✅ **代理健康检查** - 批量测试代理可用性和响应速度
- ✅ **配置模板管理** - 内置拼多多、淘宝、亚马逊等平台模板
- ✅ **账号状态监控** - 实时监控浏览器运行状态
- ✅ **批量操作增强** - 批量开关/更新/删除浏览器
- ✅ **导入导出优化** - 支持多格式导入和数据备份
- ✅ **自动登录功能** - 基于Selenium的智能自动登录

## 文件结构

```
adsdenglu/
├── main.py                    # 主程序（增强版）
├── 启动.py                    # 启动器
├── proxy_checker.py           # 代理健康检查
├── config_templates.py        # 配置模板管理
├── status_monitor.py          # 状态监控
├── batch_operations.py        # 批量操作
├── import_export.py           # 导入导出
├── auto_login_enhanced.py     # 自动登录
├── adspower_api.py            # API封装
├── batch_creator.py           # 批量创建
├── account_manager.py         # 账号管理
├── modern_gui.py              # 图形界面
├── requirements.txt           # 依赖列表
├── README.md                  # 本文档
└── 更新说明_v2.0.md          # 详细更新说明
```

## 使用示例

### 创建100个浏览器环境
1. 主菜单 -> 选择 1
2. 等待自动创建完成
3. 查看创建报告

### 检查代理可用性
1. 准备代理文件（每行一个代理）
2. 主菜单 -> 6. 代理健康检查
3. 输入文件路径
4. 查看检查结果

### 批量自动登录
1. 主菜单 -> 11. 自动登录功能
2. 选择批量登录
3. 输入要登录的账号数量
4. 等待自动登录完成

### 数据备份
1. 主菜单 -> 12. 数据备份与恢复
2. 选择创建备份
3. 备份文件保存在 backups/ 目录

## 代理格式

支持以下格式：
```
http://username:password@host:port
socks5://username:password@host:port
host:port:username:password
host:port
```

## 账号文件格式

### Excel/CSV
必需列：
- username（账号）
- password（密码）

可选列：
- phone（手机号）
- nickname（昵称）
- proxy_host（代理地址）
- proxy_port（代理端口）
- proxy_username（代理用户名）
- proxy_password（代理密码）

### JSON
```json
[
  {
    "username": "account1",
    "password": "password1",
    "phone": "13800138000",
    "proxy_host": "proxy.example.com",
    "proxy_port": 8080
  }
]
```

### TXT
每行一个账号，逗号或制表符分隔：
```
account1,password1,13800138000,昵称1
account2,password2,13800138001,昵称2
```

## 注意事项

1. **API连接**
   - 确保AdsPower已启动
   - 确保API服务已开启

2. **代理使用**
   - 建议使用高质量住宅代理
   - 避免频繁切换IP

3. **批量操作**
   - 建议分批操作
   - 控制并发数量
   - 设置合理延迟

4. **数据安全**
   - 定期备份数据
   - 妥善保管账号信息

5. **自动登录**
   - 遇到验证码会等待30秒
   - 浏览器保持打开状态
   - 建议间隔5秒以上

## 常见问题

**Q: 程序启动失败？**
A: 运行 `pip install -r requirements.txt` 安装依赖

**Q: API连接失败？**
A: 检查AdsPower是否运行，API服务是否开启

**Q: 代理检查全部失败？**
A: 检查代理格式和可用性

**Q: 自动登录连接失败？**
A: 确保浏览器ID正确，浏览器已创建

## 系统要求

- Python 3.7+
- Windows / macOS / Linux
- AdsPower 浏览器（最新版本）

## 依赖包

```
requests>=2.28.0
pandas>=1.5.0
openpyxl>=3.0.0
PyQt5>=5.15.0
selenium>=4.0.0
colorama>=0.4.0
faker>=18.0.0
pydantic>=2.0.0
python-dotenv>=1.0.0
schedule>=1.2.0
```

## 更新日志

### v2.0 (2025-10-20)
- 新增6个功能模块
- 重构主程序架构
- 优化用户体验

### v1.0 (2025-10-20)
- 初始版本发布

## 许可

本项目仅供学习和研究使用

## 致谢

感谢使用 AdsPower 批量配置系统！

详细文档请查看：[更新说明_v2.0.md](./更新说明_v2.0.md)

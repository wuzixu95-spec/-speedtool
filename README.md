# SpeedTool - Win11 实时网速监控

一个轻量级的 Windows 11 桌面网速监控工具，以悬浮窗形式显示实时上传/下载速度。

## 功能

- 实时显示上传和下载网速
- 悬浮窗置顶显示，支持拖动
- 深色主题，半透明背景
- 速度单位自动适配（B/s → KB/s → MB/s → GB/s）
- 系统托盘图标，支持最小化和退出
- 双击悬浮窗可隐藏到托盘

## 文件结构

```
speedtool/
├── speed_monitor.py    # 主程序
├── 启动网速监控.bat    # 双击启动
├── requirements.txt    # Python 依赖
└── README.md           # 本文档
```

## 环境要求

- Windows 11
- Python 3.8+

## 安装依赖

```bash
pip install -r requirements.txt
```

依赖列表：
- `psutil` - 获取网络流量数据
- `pystray` - 系统托盘图标
- `Pillow` - 生成托盘图标图像

## 使用方式

**方式一：** 双击 `启动网速监控.bat`

**方式二：** 命令行运行

```bash
python speed_monitor.py
```

## 操作说明

| 操作 | 效果 |
|------|------|
| 拖动悬浮窗 | 移动位置 |
| 双击悬浮窗 | 隐藏到系统托盘 |
| 右键托盘图标 | 显示菜单（显示/隐藏、退出） |
| 左键单击托盘图标 | 切换悬浮窗显示/隐藏 |

## 打包为 exe（可选）

使用 PyInstaller 打包为单个可执行文件：

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole speed_monitor.py
```

打包后的文件在 `dist/` 目录下。

## 自定义配置

修改 `speed_monitor.py` 中 `SpeedOverlay` 类的常量：

| 常量 | 默认值 | 说明 |
|------|--------|------|
| `BG_COLOR` | `#1e1e2e` | 背景颜色 |
| `DOWN_COLOR` | `#89b4fa` | 下载速度颜色（蓝色） |
| `UP_COLOR` | `#f38ba8` | 上传速度颜色（红色） |
| `FONT_FAMILY` | `Consolas` | 字体 |
| `FONT_SIZE` | `8` | 字体大小 |

窗口大小和位置在 `_setup_window` 方法中调整（默认 96x38，屏幕右上角）。

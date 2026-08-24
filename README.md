# 抖音收藏表情包下载 + QQ 表情转换工具

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Playwright](https://img.shields.io/badge/Playwright-1.40%2B-green)

一个半自动化的 **抖音网页版收藏表情包下载工具**,附带动图/静态图自动分类、QQ 自定义表情格式转换(WebP → GIF/PNG)一站式工具链。

## ✨ 功能特性

| 工具 | 功能 |
|------|------|
| `douyin_emoji_downloader.py` | 半自动打开浏览器 → 扫码登录 → 提取收藏表情 URL → 批量下载 |
| `整理表情文件.py` | 对已下载文件做**内容级检测**,自动区分动画/静态并重命名 |
| `转换QQ表情.py` | 动画 WebP → **GIF**,静态 WebP → **PNG**,自动缩放/抽帧/降色,适配 QQ 表情大小限制 |

### 核心亮点

- **精准提取**:只抓取 URL 含 `emoticon`/`emotion` 特征的图片,不误抓头像或普通图片
- **穿透 iframe**:自动遍历页面所有框架(聊天窗口嵌套 iframe 也能找到)
- **动图识别**:直接解析文件字节(WebP 动画标记 ANIM/ANMF、GIF 多帧),不依赖文件名
- **QQ 适配**:自动压缩到 160px、动图 ≤40 帧、128 色,控制在 QQ 表情大小限制内

## 📁 目录结构

```
douyin-emoji-downloader/
├── douyin_emoji_downloader.py   # 主脚本:下载抖音收藏表情
├── 整理表情文件.py               # 分类整理:动图/静态图 重命名
├── 转换QQ表情.py                 # 格式转换:WebP → GIF/PNG(QQ 可用)
├── requirements.txt              # 依赖清单
├── README.md                     # 使用说明(本文件)
├── 抖音收藏表情包/               # 下载的原始文件(WebP,已分类命名)
└── QQ表情包/                     # 转换后可直接导入 QQ 的 GIF/PNG
```

## 🛠️ 环境准备

1. **Python 3.8+** 已安装(推荐 3.10+,Windows 下若 `python` 命令无效,用 `py -3.x`)

2. 安装依赖:

```bash
pip install -r requirements.txt
```

3. **可选**:若 Playwright 无法调用系统浏览器,安装浏览器内核:

```bash
playwright install chromium
```

> 系统装有 Chrome/Edge 时,脚本会自动优先使用 Chrome,无需此步。

## 🚀 使用流程

### 第 1 步:下载表情

```bash
python douyin_emoji_downloader.py
```

1. 脚本自动弹出 Chrome 并打开抖音首页
2. **扫码登录** → 点击「消息」→ 进入任意私信窗口
3. 点击「😊」表情按钮 → 切换到「自定义表情」标签页
4. **手动向下滚动**表情面板,让所有表情加载出来
5. 回到终端按 **Enter** → 脚本自动抓取并下载

下载结果自动保存到 `抖音收藏表情包/`,并按内容自动命名:

```
emoji_0001_静态图.webp   ← 静态图片
emoji_0002_动图.webp     ← 动态表情
```

### 第 2 步:(可选)整理已有文件

如果之前下载的文件夹没有分类命名,运行:

```bash
python 整理表情文件.py
```

脚本会逐个检测文件内容,自动重命名,可重复运行(已分类的自动跳过)。

### 第 3 步:转换为 QQ 表情格式

```bash
python 转换QQ表情.py
```

转换规则:

- 动画 WebP → **GIF**(缩放到 160px、抽帧至 ≤40 帧、128 色)
- 静态 WebP → **PNG**(缩放到 160px)

输出到 `QQ表情包/`,全部控制在 400KB 左右,可直接导入 QQ。转换完成后脚本会提示是否有文件过大。

## 📱 导入 QQ

### 电脑版 QQ

1. 打开任意聊天窗口 → 点击**表情图标**
2. 表情面板 → **齿轮设置**(或「自定义表情」标签页)
3. 点击「**添加**」→ 进入 `QQ表情包` 文件夹 → **Ctrl 多选** GIF/PNG
4. 添加后表情出现在「自定义」分类

### 手机版 QQ

1. 通过 **QQ 文件传输助手** / 微信文件传输助手 / 网盘,把 `QQ表情包` 文件夹传到手机
2. 聊天窗口 → 表情图标 → 面板底部「**➕**」→「**添加表情**」
3. 从相册/文件选择图片(GIF 动图同样支持,可多选批量添加)

## ⚠️ 常见问题

| 问题 | 解决 |
|------|------|
| Windows 上 `python` 命令无效 | 微软商店占位程序导致,改用 `py -3.13` 或安装官方 Python |
| 脚本运行后无反应/不弹浏览器 | 确认脚本末尾有 `if __name__ == "__main__": main()`,且未强制设置 `WindowsSelectorEventLoopPolicy`(本项目已修复) |
| 无法启动浏览器驱动 | `playwright install chromium`,或确认 Chrome/Edge 已安装 |
| 下载的都是 `.webp` | 正常,这是抖音服务器原始格式;用 `转换QQ表情.py` 转成 GIF/PNG |
| GIF 太大无法导入 QQ | QQ 表情一般限制 500KB 左右;脚本已自动压缩,若仍超限可手动降低 `MAX_FRAMES`/`GIF_COLORS` |

## 📝 说明

- 表情图片为用户个人收藏内容,仓库内文件仅作为工具演示附带
- 动图转换 GIF 采用 256→128 色调色板,颜色略有损失,属 GIF 格式固有特性
- 请合理使用,遵守平台相关规定

## 📄 License

MIT License
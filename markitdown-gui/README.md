<div align="center">

# MarkItDown GUI

**将 PDF、Word、Excel、PPT、图片等文件一键转换为 Markdown**

基于微软开源项目 [MarkItDown](https://github.com/microsoft/markitdown) 开发的图形化界面工具

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Windows-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## ✨ 功能特性

- 🖱️ **图形界面** — 无需命令行，点击或拖放即可操作
- 📁 **文件夹批量转换** — 选择文件夹，自动递归扫描并批量处理所有支持文件
- 📄 **格式广泛** — 支持 PDF、Word、Excel、PPT、图片、HTML、CSV、JSON、EPUB 等
- 🔍 **OCR 识别** — 自动检测扫描版 PDF，支持中文简繁、英文、日文识别
- 💾 **两种输出模式** — 合并为单个文件，或每个文件单独保存到原目录
- 📋 **一键复制 / 保存** — 转换结果直接复制或导出为 `.md` 文件
- 🌙 **深色主题** — 护眼深色 UI 设计
- 🖥️ **跨平台** — macOS 与 Windows 双版本

## 📦 支持格式

| 类型 | 格式 |
|------|------|
| 文档 | PDF、DOCX、DOC、PPTX、PPT、XLSX、XLS |
| 网页 | HTML、HTM |
| 数据 | CSV、JSON、XML |
| 图片 | JPG、PNG、GIF、WEBP |
| 其他 | EPUB、ZIP、MP3、WAV |

---

## 🚀 快速开始

### macOS

```bash
# 1. 安装依赖
pip install "markitdown[all]" -i https://pypi.org/simple/

# 2. 给启动脚本添加权限（只需一次）
chmod +x 启动_macOS.command

# 3. 双击 启动_macOS.command 运行
# 或命令行运行：
python main_mac.py
```

### Windows

```bat
:: 双击 启动_Windows.bat 即可（首次自动安装依赖）
:: 或手动安装后运行：
pip install "markitdown[all]"
python main_windows.py
```

---

## 📁 文件夹批量转换

1. 点击「📁 选择文件夹」按钮，或将文件夹**直接拖入**窗口
2. 工具会自动递归扫描文件夹内所有支持格式的文件
3. 选择输出方式：
   - **合并为一个文件** — 所有内容合并到右侧编辑框，可整体保存
   - **每个文件单独保存** — 每个文件就地生成同名 `.md` 文件，保存在原文件夹中

---

## 🔍 OCR 扫描版 PDF 支持

### macOS

```bash
brew install tesseract tesseract-lang poppler
pip install pytesseract pdf2image pillow -i https://pypi.org/simple/
```

### Windows

1. 下载安装 [Tesseract for Windows](https://github.com/UB-Mannheim/tesseract/wiki)（安装时勾选中文语言包）
2. 下载 [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases)，解压到 `C:\Program Files\poppler\`
3. 安装 Python 依赖：`pip install pytesseract pdf2image pillow`

安装完成后重启工具，OCR 状态显示「✅ 已就绪」即可使用。

---

## 🛠️ 常见问题

**Q: pip 安装失败，提示找不到包？**
```bash
pip install "markitdown[all]" -i https://pypi.org/simple/
```

**Q: macOS 双击 .command 文件打开了文本编辑器？**
```bash
chmod +x 启动_macOS.command
xattr -d com.apple.quarantine 启动_macOS.command
```

**Q: OCR 报错 poppler not found？**
- macOS：`brew install poppler`
- Windows：参考上方 OCR 安装说明

---

## 致谢

- [microsoft/markitdown](https://github.com/microsoft/markitdown) — 核心转换引擎
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) — OCR 识别引擎

## 许可证

[MIT License](LICENSE)

# 批量图片水印工具

一个基于 Python 的命令行工具，用于批量给图片添加文字水印。

## 功能特点

- ✅ **批量处理**：自动遍历目录下所有图片文件
- ✅ **智能过滤**：只处理图片文件，自动跳过非图片文件
- ✅ **自定义水印**：支持设置水印文字、透明度、位置、字号
- ✅ **错误处理**：处理失败的图片会记录详细错误信息，但不中断其他图片处理
- ✅ **保持结构**：输出目录保持与输入目录相同的子目录结构

## 支持的图片格式

- JPG/JPEG
- PNG
- GIF
- BMP
- WebP

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python watermark_tool.py -i ./输入目录 -o ./输出目录 -t "水印文字"
```

### 完整参数说明

| 参数 | 简写 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `--input` | `-i` | 是 | - | 输入目录路径 |
| `--output` | `-o` | 是 | - | 输出目录路径 |
| `--text` | `-t` | 是 | - | 水印文字 |
| `--opacity` | - | 否 | 0.3 | 透明度 (0.0 - 1.0) |
| `--position` | - | 否 | bottom-right | 水印位置 |
| `--font-size` | - | 否 | 24 | 字体大小 |
| `--font` | - | 否 | 系统默认 | 字体文件路径 |
| `--log` | - | 否 | failed_images.log | 错误日志文件路径 |

### 位置选项

| 位置值 | 说明 |
|--------|------|
| `top-left` | 左上角 |
| `top-center` | 顶部居中 |
| `top-right` | 右上角 |
| `center` | 居中 |
| `bottom-left` | 左下角 |
| `bottom-center` | 底部居中 |
| `bottom-right` | 右下角（默认） |

### 完整示例

```bash
python watermark_tool.py \
  -i ./photos \
  -o ./watermarked_photos \
  -t "版权所有 2026" \
  --opacity 0.5 \
  --position center \
  --font-size 36 \
  --font "C:/Windows/Fonts/simhei.ttf"
```

---

## 完整测试流程

### 步骤 1：生成测试图片

首先运行测试图片生成脚本，创建测试环境：

```bash
python generate_test_images.py
```

这会在 `test_input` 目录下创建：
- `image1.jpg` - JPG 格式测试图片
- `image2.png` - PNG 格式测试图片
- `image3.bmp` - BMP 格式测试图片
- `readme.txt` - 非图片文件（用于测试是否被跳过）

### 步骤 2：添加损坏图片（测试错误处理）

创建一个伪装成图片但实际无效的文件：

```bash
# Windows PowerShell
echo "This is not a valid image" > test_input/corrupted.jpg
```

或者手动创建一个文本文件并命名为 `corrupted.jpg`。

### 步骤 3：运行水印工具

运行不同参数的水印命令来测试各种功能：

**测试 1：默认参数（右下角）**
```bash
python watermark_tool.py -i test_input -o test_output -t "TEST WATERMARK" --opacity 0.4 --font-size 30
```

**测试 2：居中位置**
```bash
python watermark_tool.py -i test_input -o test_output_center -t "CENTER" --opacity 0.8 --position center --font-size 60
```

**测试 3：左上角位置**
```bash
python watermark_tool.py -i test_input -o test_output_topleft -t "TOPLEFT" --opacity 0.2 --position top-left --font-size 16
```

### 步骤 4：查看错误日志

查看处理失败的图片记录：

```bash
type failed_images.log
```

**预期输出示例：**
```
[2026-05-02 19:12:02] test_input\corrupted.jpg: cannot identify image file 'test_input\\corrupted.jpg'
```

注意：现在日志会记录**具体的异常原因**，而不只是"处理失败"。

### 步骤 5：验证输出

运行验证脚本来自动检查所有输出：

```bash
python verify_outputs.py
```

**验证脚本会检查：**
1. ✅ 输出目录结构正确（没有 txt 文件、没有 corrupted.jpg）
2. ✅ 输出图片能被 Pillow 正常打开
3. ✅ 输出图片尺寸与原图一致
4. ✅ 水印已应用（与原图有像素差异）
5. ✅ 错误日志包含具体的异常信息

---

## 项目结构

```
batch_image_watermark_tool/
├── watermark_tool.py       # 主程序 - 批量水印工具
├── generate_test_images.py # 测试图片生成脚本
├── verify_outputs.py       # 输出验证脚本
├── requirements.txt        # Python 依赖
├── README.md              # 本文档
├── test_input/            # 测试输入目录（运行 generate_test_images.py 后生成）
│   ├── image1.jpg
│   ├── image2.png
│   ├── image3.bmp
│   ├── readme.txt
│   └── corrupted.jpg     # 手动添加的损坏图片
├── test_output/           # 测试输出目录
├── test_output_center/    # 居中位置测试输出
├── test_output_topleft/   # 左上角测试输出
└── failed_images.log      # 错误日志
```

---

## 常见问题

### Q: 为什么有些图片处理失败？
A: 请检查 `failed_images.log` 文件，里面会记录具体的错误原因，常见原因包括：
- 图片文件损坏
- 不支持的图片格式
- 文件权限问题

### Q: 支持中文水印吗？
A: 支持。如果中文显示为方框，请确保使用支持中文的字体，例如：
```bash
python watermark_tool.py -i ./input -o ./output -t "中文水印" --font "C:/Windows/Fonts/simhei.ttf"
```

### Q: 输出目录中的图片和输入目录完全一样？
A: 请运行验证脚本 `python verify_outputs.py` 来检查。如果水印透明度设置得太低（比如 0.1），可能肉眼难以察觉，但像素差异检查会显示差异。

---

## 许可证

MIT License

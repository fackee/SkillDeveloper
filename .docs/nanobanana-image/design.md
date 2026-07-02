# nanobanana-image Skill 设计文档

## 背景

基于 Google Gemini 原生图像生成能力（Nano Banana），开发一个支持**文本生成图片**和**图片编辑**的 skill。

## Skill 名称

`nanobanana-image`

## 功能范围

### 核心能力

| 能力 | 说明 |
|------|------|
| 文本生成图片（Text-to-Image） | 根据文本描述生成图片 |
| 图片编辑（Image Editing） | 提供参考图，用文本描述修改图片内容、风格、元素 |
| 多图合成（Multi-Image） | 最多 14 张参考图合成新图（角色一致性、产品合成等） |
| Google Search 联网生成 | 基于实时搜索信息生成图片（天气图、新闻图等） |
| 视频帧生成图片（3.1 Flash 独有） | 从 YouTube 视频或本地视频提取视觉主题生成图片 |

### 模型选择

| 模型 | Model ID | 适用场景 |
|------|----------|----------|
| Nano Banana 2（推荐） | `gemini-3.1-flash-image` | 综合性能最佳，速度快，支持 512/1K/2K/4K、Image Search、视频输入 |
| Nano Banana Pro | `gemini-3-pro-image` | 专业资产生产，复杂指令，最高质量 |
| Nano Banana | `gemini-2.5-flash-image` | 高并发低延迟，仅输出 1K 分辨率 |

### 长宽比

- `gemini-3.1-flash-image` / `gemini-3-pro-image`：`1:1` `2:3` `3:2` `3:4` `4:3` `4:5` `5:4` `9:16` `16:9` `21:9`（3.1 Flash 额外支持 `1:4` `4:1` `1:8` `8:1`）
- `gemini-2.5-flash-image`：同上（不含极端比例）

### 分辨率（image_size）

- `gemini-3.1-flash-image`：`512`（0.5K）、`1K`（默认）、`2K`、`4K`
- `gemini-3-pro-image`：`1K`（默认）、`2K`、`4K`
- `gemini-2.5-flash-image`：固定 ~1024px，不支持 image_size 参数

### 思考模式（Thinking）

- `gemini-3-pro-image`：默认开启，不可关闭
- `gemini-3.1-flash-image`：默认 `minimal`，可设为 `high`，可通过 `include_thoughts=True` 查看中间思考图

## 目录结构

```
nanobanana-image/
├── SKILL.md
├── scripts/
│   └── generate.py       # 统一的图片生成/编辑脚本
└── references/
    └── models-and-params.md  # 模型参数速查
```

## 脚本接口设计

### generate.py

```
认证：
  环境变量 GEMINI_API_KEY（必须设置）

基础参数：
  --prompt TEXT          文本提示（必填）
  --model MODEL          模型 ID（默认：gemini-3.1-flash-image）
  --output FILE          输出文件路径（默认：output.png）
  --image-only           仅输出图片，不输出文本（默认：TEXT+IMAGE）

输出控制：
  --aspect-ratio RATIO   长宽比（如 16:9，默认：1:1）
  --image-size SIZE      分辨率（512/1K/2K/4K，仅 Gemini 3 系列）

图片输入（编辑/参考）：
  --images FILE [...]    参考图文件路径列表（最多 14 张）
  --video URL            YouTube 视频 URL（仅 gemini-3.1-flash-image）

联网搜索：
  --search               启用 Google Web Search grounding
  --image-search         启用 Google Image Search（仅 gemini-3.1-flash-image）

思考模式（仅 gemini-3.1-flash-image）：
  --thinking high|minimal  思考级别（默认 minimal）
  --show-thoughts          显示中间思考图（保存为 thought_N.png）
```

## 关键设计决策

### 1. 统一单脚本

图片生成和图片编辑的 API 调用模式完全一样（都是 `generate_content`），区别仅在于 contents 中是否包含图片 part。因此用一个脚本覆盖所有场景，用 `--images` 参数区分是否为编辑模式。

### 2. 认证方式

使用环境变量 `GEMINI_API_KEY`，与 Google Gen AI SDK 规范一致，不需要在命令行传递密钥。

### 3. 多图输出

API 可能在一次调用中返回多张图片（interleaved text+image）。脚本自动按序保存为 `output_1.png`, `output_2.png` 等，如果只有一张则保存为 `--output` 指定的文件名。

### 4. Thought signatures

SDK 在 chat 模式下自动管理 thought signatures。脚本使用 `generate_content`（单次调用）时不需要处理 thought signatures。

### 5. 分辨率参数差异

- `gemini-2.5-flash-image` 使用 `response_format.image.aspect_ratio`（无 image_size）
- `gemini-3.1-flash-image` / `gemini-3-pro-image` 使用 `response_format.image.aspect_ratio` + `image_size`
脚本根据 model ID 前缀自动选择正确的配置方式。

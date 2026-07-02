# Seedance 2.0 视频生成 Skill 设计文档

## 背景

基于火山引擎 Doubao Seedance 2.0 系列模型开发一个视频生成 skill，帮助 Agent 通过自然语言描述，
调用 Seedance 2.0 API 完成视频生成、编辑、延长等任务。

## Skill 名称

`seedance2-gen-video`

## 功能范围

### 核心能力

| 能力 | 说明 |
|------|------|
| 多模态参考生视频 | 输入文本 + 可选图片/视频/音频，生成新视频 |
| 文生视频 | 仅输入文本提示词生成视频 |
| 图生视频（首帧） | 指定首帧图片生成视频 |
| 图生视频（首尾帧） | 指定首尾帧图片生成视频 |
| 编辑视频 | 基于参考视频和提示词编辑视频内容 |
| 延长视频 | 延长单段视频，或拼接多段视频 |
| 有声视频 | 生成带音轨的视频 |
| 联网搜索 | 开启联网搜索提升生成时效性 |

### 模型

- `doubao-seedance-2-0-260128`（最高品质）
- `doubao-seedance-2-0-fast-260128`（更快速、低成本）

### 输出规格

- 分辨率：480p / 720p / 1080p（Fast 仅 480p/720p）
- 宽高比：21:9, 16:9, 4:3, 1:1, 3:4, 9:16，或 `adaptive`（跟随输入图片）
- 时长：4~15 秒
- 格式：mp4

## 目录结构

```
seedance2-gen-video/
├── SKILL.md                    # Skill 入口，包含元数据和核心指令
├── scripts/
│   └── gen_video.py            # Python 调用脚本（异步任务+轮询）
└── references/
    └── api-guide.md            # API 参数详细参考
```

## 设计决策

### 异步任务模式

Seedance 2.0 采用异步任务模式：
1. 调用 `create` 接口创建任务，返回 `task_id`
2. 轮询 `get` 接口，直到状态为 `succeeded` 或 `failed`
3. 从结果中取出视频 URL

### Content 数组构建规则

- 文本提示词必须放在 content 数组第一位（type=text）
- 图片用 `type=image_url`，role 为：`reference_image` / `first_frame` / `last_frame`
- 视频用 `type=video_url`，role 为：`reference_video`
- 音频用 `type=audio_url`，role 为：`reference_audio`
- 提示词中通过"图片N"、"视频N"、"音频N"引用素材（N 为同类素材的序号，从1开始）
- 虚拟人像/授权真人素材通过 `asset://<asset_id>` 格式传入 URL

### 输入限制（不支持组合）

- 不支持"文本+音频"组合
- 不支持"纯音频"输入
- 图片最多 9 张，视频最多 3 个，音频最多 3 个

### 人脸政策

- 不支持直接上传含真人人脸的素材
- 可使用：本账号近30天内 Seedance 2.0 生成的含人脸视频/尾帧、Seedream 5.0 lite 生成的含人脸图片
- 可使用：平台预置虚拟人像（`asset://asset-xxx`）
- 可使用：已完成认证授权的真人素材（`asset://asset-xxx`）

## SKILL.md 核心内容规划

1. **触发场景**：用户提到视频生成、视频编辑、视频延长、Seedance 时触发
2. **参数收集**：提示词、模型选择、宽高比、时长、是否生成音频、是否加水印
3. **素材处理**：引导用户提供公网可访问的图片/视频/音频 URL
4. **脚本执行**：调用 `scripts/gen_video.py` 完成任务创建和轮询
5. **结果展示**：输出视频 URL 供用户下载或播放

## scripts/gen_video.py 设计

命令行参数：
- `--model`：模型ID（默认 doubao-seedance-2-0-260128）
- `--prompt`：文本提示词
- `--ratio`：宽高比（默认 16:9）
- `--duration`：时长秒数（默认 5）
- `--generate-audio`：是否生成音频（flag）
- `--watermark`：是否加水印（flag）
- `--images`：参考图片 URL 列表（可多个）
- `--image-roles`：图片角色列表（reference_image/first_frame/last_frame）
- `--videos`：参考视频 URL 列表（可多个）
- `--audios`：参考音频 URL 列表（可多个）
- `--web-search`：是否启用联网搜索（flag）
- `--poll-interval`：轮询间隔秒数（默认 30）

输出：成功时打印视频 URL；失败时打印错误信息。

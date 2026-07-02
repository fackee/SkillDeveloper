# doubao-tts Skill 设计文档

## 背景

基于火山引擎豆包大模型语音合成 V3 接口，开发一个支持**文本转语音（TTS）**和**声音克隆**的 skill。

## Skill 名称

`doubao-tts`

## 功能范围

### 两大核心能力

| 能力 | 说明 |
|------|------|
| 声音克隆（Voice Clone） | 上传音频样本，训练复刻音色，获取音色 ID |
| 语音合成（TTS） | 用指定音色（公版或复刻）将文本合成为音频文件 |

### 涉及接口

| 接口 | 路径 | 用途 |
|------|------|------|
| 声音复刻训练 | `POST /api/v3/tts/voice_clone` | 上传音频，训练克隆音色 |
| 音色状态查询 | `POST /api/v3/tts/get_voice` | 轮询克隆训练状态 |
| TTS 任务提交 | `POST /api/v3/tts/submit` | 提交长文本合成任务 |
| TTS 任务查询 | `POST /api/v3/tts/query` | 轮询合成结果，获取音频 URL |

### 鉴权方式

- **新版控制台（推荐）**：仅需 `X-Api-Key`
- **旧版控制台**：需要 `X-Api-App-Id` + `X-Api-Access-Key`（TTS 接口）或 `X-Api-App-Key` + `X-Api-Access-Key`（克隆接口）

### 资源 ID（X-Api-Resource-Id）对应关系

| 场景 | Resource ID |
|------|------------|
| 豆包语音合成 1.0 | `seed-tts-1.0` |
| 豆包语音合成 2.0 | `seed-tts-2.0` |
| 声音复刻 1.0 | `seed-icl-1.0` |
| 声音复刻 2.0 | `seed-icl-2.0` |

## 目录结构

```
doubao-tts/
├── SKILL.md                      # Skill 元数据 + 操作指引
├── scripts/
│   ├── clone_voice.py            # 声音克隆：上传音频 + 轮询训练状态
│   └── tts.py                    # 文本转语音：提交任务 + 轮询结果 + 下载音频
└── references/
    └── api-params.md             # API 参数速查（音色列表、情感值、语种等）
```

## 脚本接口设计

### clone_voice.py
```
认证（三选一）：
  --api-key KEY              新版控制台 API Key（推荐）
  --app-key KEY --access-key KEY   旧版控制台

训练参数：
  --speaker-id ID            预付费音色 ID（如 S_xxxxx）
  --custom-speaker-id ID     后付费自定义音色 ID（与 --speaker-id 互斥）
  --audio FILE               音频文件路径（wav/mp3/ogg/m4a/aac）
  --language NUM             语种：0=中文(默认) 1=英文 2=日语 3=西班牙 4=印尼 5=葡萄牙 8=韩语
  --denoise                  开启降噪（音频噪声大时建议开启）
  --demo-text TEXT           试听文本（4~300字，可选）
  --poll                     训练完成前持续轮询状态（默认：提交后立即查询一次）
  --poll-interval SECS       轮询间隔（默认：10）
```

### tts.py
```
认证（二选一）：
  --api-key KEY              新版控制台 API Key（推荐）
  --app-id ID --access-key KEY   旧版控制台

合成参数：
  --text TEXT                合成文本（与 --text-file 二选一）
  --text-file FILE           从文件读取文本
  --speaker SPEAKER          音色 ID（公版或复刻音色均可）
  --resource-id ID           资源 ID（默认：seed-tts-1.0）
  --format FORMAT            音频格式：mp3/ogg_opus/pcm/wav（默认：mp3）
  --sample-rate RATE         采样率：8000/16000/22050/24000/32000/44100/48000（默认：24000）
  --speech-rate RATE         语速：-50~100（默认：0）
  --loudness RATE            音量：-50~100（默认：0）
  --emotion EMOTION          情感（如 happy/sad/angry，部分音色支持）
  --language LANG            明确语种（zh-cn/en/crosslingual 等）
  --timestamps               返回字幕时间戳
  --output FILE              输出音频文件路径（默认：output.mp3）
  --download                 自动下载音频到本地（默认开启）
  --poll-interval SECS       轮询间隔（默认：5）
```

## 关键设计决策

### 1. 异步任务模型

TTS 接口为异步：submit 提交 → 轮询 query → 获取 URL → 下载。
音频 URL 有效期仅 1 小时，脚本自动下载到本地。

### 2. 认证抽象

支持新旧两种控制台鉴权，在 `_build_headers()` 函数中统一处理。

### 3. 克隆状态轮询

克隆训练通常需要数十秒~数分钟。
- 默认模式：提交后立即查询一次，打印当前状态
- `--poll` 模式：持续轮询直到 status=2（Success）或 status=3（Failed）

### 4. base64 音频编码

克隆接口要求音频以 base64 编码传输，脚本自动读取本地文件并编码。

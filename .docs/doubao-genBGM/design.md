# doubao-genBGM Skill 设计文档

## 背景

基于火山引擎豆包音乐生成 API，开发支持**人声歌曲生成**和**纯音乐 BGM 生成**的 skill。

## Skill 名称

`doubao-genBGM`

## 功能范围

### 两类核心能力

| 能力 | Action | 说明 |
|------|--------|------|
| 人声歌曲生成 | GenSongV4（预付费）/ GenSongForTime（后付费） | 通过提示词或歌词生成带人声的歌曲 |
| 纯音乐 BGM 生成 | GenBGM（预付费）/ GenBGMForTime（后付费） | 通过文字描述生成纯背景音乐 |

### API 信息

- 端点：`https://open.volcengineapi.com`
- Version：`2024-08-12`
- 鉴权：火山引擎标准 HMAC-SHA256 签名（X-Date + X-Content-Sha256 + Authorization）
- 响应模式：**异步任务**，提交后返回 TaskID，需轮询查询结果

### 鉴权实现

火山引擎签名算法（参考官方文档）：
1. 构造 CanonicalRequest = Method + \n + URI + \n + QueryString + \n + Headers + \n + SignedHeaders + \n + SHA256(Body)
2. CredentialScope = Date + /region/service/request
3. StringToSign = "HMAC-SHA256" + \n + XDate + \n + CredentialScope + \n + SHA256(CanonicalRequest)
4. SigningKey = HMAC(HMAC(HMAC(HMAC(SecretKey, Date), Region), Service), "request")
5. Authorization = "HMAC-SHA256 Credential=AK/scope, SignedHeaders=..., Signature=..."

需要的凭证：AccessKeyId + SecretAccessKey

## 目录结构

```
doubao-genBGM/
├── SKILL.md
├── scripts/
│   └── gen_music.py      # 统一脚本，支持 song/bgm 两种模式
├── references/
│   └── params.md         # 参数枚举速查
└── .env.example
```

## 脚本接口设计

### gen_music.py

```
认证（.env 优先）：
  环境变量 VOLC_ACCESS_KEY + VOLC_SECRET_KEY

模式选择：
  --mode bgm|song          生成模式（默认：bgm）
  --billing prepaid|postpaid  计费方式（默认：postpaid）

BGM 参数（--mode bgm）：
  --text TEXT              BGM 描述（必填）
  --duration INT           时长秒数，v5.0 范围 [30,120]（默认：60）
  --version VERSION        模型版本（默认：v5.0）
  --rewrite                启用 prompt 改写
  --segments JSON          结构化段落（JSON 字符串，仅 v5.0）

人声歌曲参数（--mode song）：
  --prompt TEXT            提示词（与 --lyrics 二选一）
  --lyrics TEXT            歌词文本（与 --prompt 二选一）
  --lyrics-file FILE       从文件读取歌词
  --model-version VERSION  模型版本（v4.0/v4.3/v5.0，默认：v4.3）
  --genre TEXT             主曲风
  --genre-extra TEXT       次级曲风（v4.3）
  --mood TEXT              情绪
  --gender Male|Female     性别音色
  --timbre TEXT            音色
  --duration INT           时长秒数 [30,240]
  --lang TEXT              语言（Chinese/English/Cantonese 等）
  --format wav|mp3         输出格式（默认：mp3）
  --key TEXT               调性（v4.3）
  --kmode Major|Minor      调式（v4.3）
  --tempo TEXT             节拍（v4.3）
  --instrument TEXT        乐器（逗号分隔，v4.3）
  --scene TEXT             场景（逗号分隔，v4.3）

通用参数：
  --output FILE            输出音频文件路径（默认：output.mp3）
  --poll-interval INT      轮询间隔秒数（默认：5）
  --callback URL           回调地址（可选）
```

## 关键设计决策

### 1. 签名算法自实现
火山引擎 API 使用 HMAC-SHA256 签名，Python 标准库（hmac、hashlib）即可实现，无需额外 SDK，保持零外部依赖（只需 requests）。

### 2. 异步轮询
两类 API 均为异步，提交返回 TaskID 后需轮询查询接口（GetTaskInfo）获取结果。

### 3. 统一脚本
BGM 和歌曲生成模式差异主要在请求参数，统一入口通过 `--mode` 区分，复用签名和轮询逻辑。

### 4. .env 优先
AccessKeyId / SecretAccessKey 从 .env 读取，CLI 无对应参数（凭证不应出现在命令行历史记录中）。

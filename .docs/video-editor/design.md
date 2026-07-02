# video-editor Skill 设计文档

## 背景

用户需要一个视频剪辑 skill，覆盖核心剪辑与时间轴控制、视听元素强化两大类功能，要求支持多轨时间轴、转场、字幕、音频处理、色彩校正、画中画与关键帧动画。

## Skill 名称

`video-editor`

## 技术选型

**核心引擎：FFmpeg**

FFmpeg 能覆盖所有需求功能的 ~85%，具体映射如下：

| 需求 | FFmpeg 实现 | 备注 |
|------|------------|------|
| 多轨时间轴 / 拼接 | `concat` filter + `filter_complex` | 无 GUI，用描述性配置 JSON 驱动 |
| 切割/分割/删除 | `trim` + `atrim` + `-ss`/`-t` | 通过时间段列表实现 |
| 转场：溶解/黑场/白场 | `xfade` filter | 支持 40+ 效果 |
| 文字/字幕 | `drawtext` / `subtitles` (SRT/ASS) | |
| 音频分离 | `-map` `-vn` / `-an` | |
| 多轨混音 | `amix` filter | |
| 音量关键帧/淡入淡出 | `volume` + `afade` | |
| 底噪消除 | `afftdn` filter | |
| 色彩校正 | `eq` + `curves` + `colortemperature` | |
| 滤镜预设 | `lut3d` + 内置 `curves` 预设 | |
| 画中画 | `overlay` filter | |
| 关键帧动画 | overlay/scale 时间表达式 | 位置/缩放/透明度 |

**Python 包装层：ffmpeg-python**

- 将 FFmpeg filter graph 封装为 Python API，避免手写复杂命令
- 每个功能模块对应独立脚本，Agent 按需调用

## 目录结构

```
video-editor/
├── SKILL.md                        # Skill 元数据 + 操作指引
├── scripts/
│   ├── cut.py                      # 切割/拼接/删除片段
│   ├── transition.py               # 添加转场效果
│   ├── subtitle.py                 # 添加文字/字幕
│   ├── audio.py                    # 音频处理（分离/混音/降噪/淡入淡出）
│   ├── color.py                    # 色彩校正与滤镜预设
│   └── pip.py                      # 画中画与关键帧动画
└── references/
    └── ffmpeg-filters.md           # FFmpeg filter 参数速查
```

## 核心设计决策

### 1. 以 JSON/参数驱动代替 GUI 时间轴

Agent 无法操作 GUI，因此所有"时间轴"操作通过结构化参数描述：
- 拼接序列：`[{file, start, end}, ...]`（有序列表即为时间轴顺序）
- 关键帧：`[{time, x, y, scale, alpha}, ...]`（线性插值）

### 2. 每个脚本独立、可组合

每个脚本处理一个专项能力，Agent 可以链式调用（先 cut，再 color，再 subtitle），也可以通过 `filter_complex` 在单次 ffmpeg 调用中完成多项操作。

### 3. 关键帧动画实现策略

FFmpeg 时间表达式实现两点关键帧之间的线性插值：
```
x='lerp(x1, x2, (t - t1) / (t2 - t1))'
```
多关键帧通过嵌套三元运算符实现分段插值。pip.py 脚本负责将用户提供的关键帧列表转换为这类表达式。

### 4. 内置滤镜预设

color.py 内置常用视觉预设（对应 FFmpeg curves preset 或 LUT）：
- `vintage`、`cinematic`、`warm`、`cool`、`bw`（黑白）等
- 用户也可以提供自定义 `.cube` LUT 文件路径

## 脚本接口设计

### cut.py
```
--input INPUT        输入视频
--segments JSON      片段列表: '[{"start":0,"end":5},{"start":10,"end":20}]'
--output OUTPUT      输出视频
```

### transition.py
```
--inputs A B [C...]  按顺序输入视频文件（≥2个）
--type TYPE          转场类型: fade/fadeblack/fadewhite/dissolve/wipeleft...
--duration SECS      转场时长（秒，默认1.0）
--output OUTPUT
```

### subtitle.py
```
--input INPUT
--text TEXT          静态或动态文字（支持 {time} 变量）
--srt SRT            SRT 字幕文件路径（与 --text 二选一）
--start SECS         文字出现时间（--text 模式）
--end SECS           文字消失时间（--text 模式）
--font FONT          字体文件路径
--size SIZE          字号（默认 48）
--color COLOR        颜色（默认 white）
--x X --y Y          位置（支持 center/bottom/top 关键字）
--output OUTPUT
```

### audio.py
```
--input INPUT           主视频
--bgm BGM               背景音乐文件（可选）
--bgm-volume FLOAT      背景音乐音量比（默认 0.3）
--main-volume FLOAT     主音量比（默认 1.0）
--detach                分离音频（输出无声视频 + 音频文件）
--denoise               开启底噪消除
--fade-in SECS          音频淡入时长
--fade-out SECS         音频淡出时长
--output OUTPUT
```

### color.py
```
--input INPUT
--brightness FLOAT      亮度调节 [-1.0, 1.0]（默认 0）
--contrast FLOAT        对比度 [0.0, 2.0]（默认 1.0）
--saturation FLOAT      饱和度 [0.0, 3.0]（默认 1.0）
--temperature INT       色温偏移 [-100, 100]（正值偏暖，负值偏冷）
--preset NAME           预设名（vintage/cinematic/warm/cool/bw）
--lut FILE              自定义 .cube LUT 文件
--output OUTPUT
```

### pip.py
```
--background BG         背景视频
--overlay OVL           叠加视频/图片
--x EXPR                X 坐标（数值或表达式，默认 10）
--y EXPR                Y 坐标（数值或表达式，默认 10）
--scale FLOAT           叠加素材缩放比例（默认 0.25）
--alpha FLOAT           透明度 [0.0, 1.0]（默认 1.0）
--keyframes JSON        关键帧列表: '[{"t":0,"x":10,"y":10,"scale":0.25,"alpha":1.0}, ...]'
--start SECS            叠加开始时间（默认 0）
--end SECS              叠加结束时间（默认全程）
--output OUTPUT
```

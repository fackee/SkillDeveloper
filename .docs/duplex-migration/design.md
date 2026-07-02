# duplex-migration Skill 设计文档

## 概述

将 duplexMigration 项目封装为 Agent Skill，用于将 Duplex 1.0 会话数据迁移到 Duplex 2.0。

## 原项目分析

### 核心功能
- 从 Duplex 1.0 HTTP API 读取 session 和 message 数据
- 通过 Agent API 获取 Agent 信息
- 将 1.0 数据模型转换为 2.0 数据模型
- 调用 2.0 Migration Write API 写入转换后的数据

### 关键文件
| 文件 | 职责 |
|------|------|
| migrate.py | CLI 入口，参数解析，迁移流程编排 |
| db_reader.py | 1.0 API 数据读取 |
| api_client.py | Agent API 和 2.0 写入 API 客户端 |
| transformer.py | 核心转换逻辑（字段映射、React 分组、payload 构造） |
| models.py | 数据模型定义（V1/V2 数据类） |
| config.py | 配置常量（端点、API Key、批处理参数） |
| progress_tracker.py | JSON 文件持久化的进度追踪（支持断点续传） |

### 依赖
- Python 3.13+
- requests>=2.28.0

## Skill 设计

### 目录结构

```
duplex-migration/
├── SKILL.md                    # 技能元数据 + 使用指令
├── scripts/
│   ├── migrate.py              # 主迁移脚本（自包含，PEP 723 声明依赖）
│   ├── config.py               # 配置模块
│   ├── models.py               # 数据模型
│   ├── db_reader.py            # 1.0 数据读取
│   ├── api_client.py           # API 客户端
│   ├── transformer.py          # 转换逻辑
│   └── progress_tracker.py     # 进度追踪
├── references/
│   ├── api-spec.md             # API 端点规范
│   └── field-mapping.md        # 字段映射规则
└── assets/
    └── config-template.json    # 配置文件模板
```

### SKILL.md 设计

#### Frontmatter
- name: `duplex-migration`
- description: 描述迁移能力和使用场景
- compatibility: `Requires Python 3.10+ and uv`
- metadata: author, version

#### Body 内容
1. 使用场景说明
2. 快速开始
3. CLI 参数说明
4. 工作流步骤
5. 常见问题 (Gotchas)

### 脚本设计

主脚本 `scripts/migrate.py` 使用 PEP 723 内联声明依赖 `requests`，通过 `uv run` 执行。

其余模块保持原样，作为 migrate.py 的同目录模块被导入。

### 参考文档

- `references/api-spec.md`: 各 API 端点的详细规范
- `references/field-mapping.md`: 1.0 到 2.0 的字段映射规则

### 配置模板

`assets/config-template.json` 提供自定义配置的模板，用户可根据需要创建本地配置文件覆盖默认配置。

## 关键设计决策

1. **不硬编码敏感信息**: config.py 中的 API Key 保留为示例值，实际使用时应通过环境变量或配置文件覆盖
2. **模块拆分**: 保持原有的模块拆分方式，便于维护和理解
3. **PEP 723 依赖声明**: 使脚本自包含，uv run 可自动安装依赖
4. **渐进式文档**: SKILL.md 保持简洁，详细规范放在 references/ 中按需加载

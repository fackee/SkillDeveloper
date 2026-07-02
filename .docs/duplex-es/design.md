# duplex-es 技能设计文档

## 概述

duplex-es 是一个用于双工（duplex）稳定性数据分析的 Agent Skill，通过读取 Elasticsearch 数据，对双工稳定性数据进行统计分析。

## 数据源

- **ES 集群**：wpt_sfai_default
- **索引**：session、react、message

## 核心分析维度

### 稳定性统计

对 react 表按不同维度统计，基于 status、errorCode、errorDetail 进行分析：

- **status 状态枚举**：init / pending / processing / interrupted / complete / error / merged
- **errorCode**：错误码，status=error 时填写
- **errorDetail**：阻断错误详情，包含 code、name、detail 子字段

## 技能架构设计

参考 smartflow-es 的实现模式：

### 目录结构

```
duplex-es/
├── SKILL.md                    # 元数据 + 指令
├── history/                    # 归档历史报表
└── templates/
    ├── stability-stats.json    # React 级别稳定性统计模板（核心模板）
    ├── aggregation.json        # 聚合查询基础模板
    ├── term-query.json         # 精确匹配查询基础模板
    ├── time-range.json         # 时间范围查询基础模板
    └── report_template.md     # 报表输出模板
```

### 核心模板：stability-stats.json

包含以下查询：

1. **totalReacts** - 总 React 数（含分业务 bizId 统计）
   - 索引：react
   - 按 sessionId 去重统计（cardinality），并按 bizId 分组

2. **reactByStatus** - 按状态分布统计
   - 索引：react
   - 按 status 字段 terms 聚合，统计各状态的 React 数量
   - 并按 bizId 分组，获取各业务的状态分布

3. **errorReacts** - 错误 React 详情
   - 索引：react
   - 筛选 status=error 的记录
   - 按 errorCode 聚合，按 errorDetail.name 聚合
   - 按 bizId 分组

4. **interruptedReacts** - 被中断的 React 统计
   - 索引：react
   - 筛选 status=interrupted 的记录
   - 按 bizId 分组统计

5. **errorDetailAnalysis** - 错误详情深度分析
   - 索引：react
   - 筛选 status=error，查询具体 errorDetail 内容
   - 返回 doc_level 数据用于分析

6. **sessionStats** - 会话维度统计
   - 索引：session
   - 按 bizId 分组统计会话数
   - 按 status 统计会话状态

### 统计口径

```
总 React 数 = count(distinct id) where react 表

错误率 = error React 数 / 总 React 数
中断率 = interrupted React 数 / 总 React 数
成功率 = complete React 数 / 总 React 数
```

### 排除逻辑

- 排除 isDelete=1 的记录
- 暂不排除特定 bizId（与 smartflow-es 不同，duplex 暂无明确排除列表）

### 报表输出格式

类似 smartflow-es 的 report_template.md，包含：
- 总体概况表（总 React 数、各状态分布、错误率、中断率、成功率）
- 分业务异常率表
- 错误码分布表
- 错误详情分布表
- 环比分析（依赖 history 目录归档数据）

### CLI 工具

复用 smartflow-skills CLI 工具，通过 `--template` 指定 duplex 专属模板：

```bash
smartflow-skills es-query generate --template stability-stats --time <expr> --query <name>
smartflow-skills es-query query --file /tmp/es-query.json --mis <mis>
```

## 实现步骤

1. 创建 `duplex-es/SKILL.md` - 技能元数据和完整指令
2. 创建 `duplex-es/templates/stability-stats.json` - 核心统计模板
3. 创建 `duplex-es/templates/aggregation.json` - 聚合查询基础模板
4. 创建 `duplex-es/templates/term-query.json` - 精确匹配查询基础模板
5. 创建 `duplex-es/templates/time-range.json` - 时间范围查询基础模板
6. 创建 `duplex-es/templates/report_template.md` - 报表输出模板
7. 创建 `duplex-es/history/` - 历史归档目录

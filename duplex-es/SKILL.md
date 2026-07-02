---
name: duplex-es
description: "Duplex 双工稳定性数据分析工具。通过 Eagle CLI 直连 Elasticsearch 查询 duplex_react、duplex_session、duplex_message 索引数据，统计双工稳定性指标，包括错误率、中断率、成功率，支持按业务、状态、错误码等维度下钻分析。当用户提到双工稳定性、duplex统计、React异常率、中断分析、错误码分析、稳定性报表时激活。"
metadata:
  openclaw:
    priority: 0
    conflict_strategy: override
    emoji: "📊"
    requires:
      bins: ["node", "npx", "eagle"]
---

# Duplex 双工稳定性数据分析

通过 Eagle CLI 直连 Elasticsearch 集群 `wpt_sfai_default`，查询 duplex 专属索引数据，对双工稳定性进行统计分析。

## 前置检查

### 1. 确保 Eagle CLI 是最新版本

```bash
npm install -g @mtfe/eagle-cli --registry=http://r.npm.sankuai.com
```

### 2. 登录 Eagle

```bash
eagle sso login --mis <mis>
```

### 3. 确认集群

```bash
eagle cluster describe wpt_sfai_default
```

---

## 核心概念

### React

一次 React 代表用户发起的一次对话，开启一次大模型 react 处理流程。React 记录在 `duplex_react` 索引中。

### status 状态枚举

| 状态 | 说明 |
|------|------|
| INIT | 初始化 |
| PENDING | 等待处理 |
| PROCESSING | 处理中 |
| INTERRUPTED | 被中断 |
| COMPLETE | 正常完成 |
| ERROR | 错误 |
| MERGED | 被合并 |

### errorDetail 结构

当 status=ERROR 时，errorDetail 包含：

| 字段 | 说明 |
|------|------|
| code | 错误码（long 类型） |
| name | 错误名称（如 SYSTEM_ERROR） |
| detail | 错误详情描述 |

---

## 稳定性统计口径

```
总 React 数 = count(distinct id) from duplex_react

错误率 = ERROR React 数 / 总 React 数
中断率 = INTERRUPTED React 数 / 总 React 数
成功率 = COMPLETE React 数 / 总 React 数
异常率 = (ERROR React 数 + INTERRUPTED React 数) / 总 React 数
```

**注意**：排除 `isDelete=1` 的记录。

---

## 查询方式

使用 `eagle search expert` 直连 ES 集群执行 DSL 查询：

```bash
eagle search expert '<dsl-json>' -c wpt_sfai_default -i <index>
```

也可将 DSL 写入文件后使用 `-f` 参数：

```bash
eagle search expert -c wpt_sfai_default -i <index> -f /tmp/query.json
```

### 时间戳计算

```bash
# 计算时间范围
node -e "
const now = new Date();
const lte = now.getTime();
const gte = now.getTime() - 7 * 24 * 60 * 60 * 1000;
console.log('gte:', gte, 'lte:', lte);
"
```

---

## 稳定性统计流程

**步骤1**：查询总 React 数 + 状态分布

```bash
eagle search expert '{
  "size": 0,
  "query": {
    "bool": {
      "must": [{"range": {"createdAt": {"gte": {{gte}}, "lte": {{lte}}}}}],
      "must_not": [{"term": {"isDelete": 1}}]
    }
  },
  "aggs": {
    "total_reacts": {"cardinality": {"field": "id", "precision_threshold": 10000}},
    "by_status": {"terms": {"field": "status", "size": 20}},
    "by_bizId": {
      "terms": {"field": "bizId", "size": 50},
      "aggs": {
        "by_status": {"terms": {"field": "status", "size": 20}}
      }
    }
  }
}' -c wpt_sfai_default -i duplex_react
```

**步骤2**：查询错误 React 详情

```bash
eagle search expert '{
  "size": 0,
  "query": {
    "bool": {
      "must": [
        {"term": {"status": "ERROR"}},
        {"range": {"createdAt": {"gte": {{gte}}, "lte": {{lte}}}}}
      ],
      "must_not": [{"term": {"isDelete": 1}}]
    }
  },
  "aggs": {
    "by_error_code": {
      "terms": {"field": "errorCode", "size": 50, "missing": -1},
      "aggs": {
        "by_error_name": {"terms": {"field": "errorDetail.name.keyword", "size": 20, "missing": "unknown"}}
      }
    },
    "by_error_name": {"terms": {"field": "errorDetail.name.keyword", "size": 50, "missing": "unknown"}},
    "by_bizId": {
      "terms": {"field": "bizId", "size": 50},
      "aggs": {
        "by_error_code": {"terms": {"field": "errorCode", "size": 20, "missing": -1}}
      }
    }
  }
}' -c wpt_sfai_default -i duplex_react
```

**步骤3**：查询中断 React 统计

```bash
eagle search expert '{
  "size": 0,
  "query": {
    "bool": {
      "must": [
        {"term": {"status": "INTERRUPTED"}},
        {"range": {"createdAt": {"gte": {{gte}}, "lte": {{lte}}}}}
      ],
      "must_not": [{"term": {"isDelete": 1}}]
    }
  },
  "aggs": {
    "by_bizId": {"terms": {"field": "bizId", "size": 50}}
  }
}' -c wpt_sfai_default -i duplex_react
```

**步骤4**：错误详情深度分析（如存在 ERROR 记录）

```bash
eagle search expert '{
  "size": 50,
  "query": {
    "bool": {
      "must": [
        {"term": {"status": "ERROR"}},
        {"range": {"createdAt": {"gte": {{gte}}, "lte": {{lte}}}}}
      ],
      "must_not": [{"term": {"isDelete": 1}}]
    }
  },
  "_source": ["id", "sessionId", "bizId", "errorCode", "errorDetail", "status", "summary", "traceId", "createdAt"]
}' -c wpt_sfai_default -i duplex_react
```

**步骤5**：会话维度统计

```bash
eagle search expert '{
  "size": 0,
  "query": {
    "bool": {
      "must": [{"range": {"createdAt": {"gte": {{gte}}, "lte": {{lte}}}}}],
      "must_not": [{"term": {"isDelete": 1}}]
    }
  },
  "aggs": {
    "total_sessions": {"cardinality": {"field": "id", "precision_threshold": 10000}},
    "by_bizId": {
      "terms": {"field": "bizId", "size": 50},
      "aggs": {
        "session_count": {"cardinality": {"field": "id", "precision_threshold": 1000}}
      }
    },
    "by_status": {"terms": {"field": "status", "size": 20}}
  }
}' -c wpt_sfai_default -i duplex_session
```

**步骤6**：汇总计算

```
1. 从步骤1获取总 React 数和各状态分布
2. 计算核心指标：
   错误率 = ERROR 数 / 总 React 数
   中断率 = INTERRUPTED 数 / 总 React 数
   成功率 = COMPLETE 数 / 总 React 数
   异常率 = (ERROR 数 + INTERRUPTED 数) / 总 React 数
3. 从步骤2获取错误码和错误名称分布
4. 从步骤3获取中断 React 的分业务统计
5. 从步骤4分析错误详情的实际原因
```

---

## 下钻分析

### 分业务稳定性

从步骤1的 `by_bizId` 聚合获取各业务的 React 数和状态分布，计算各业务的错误率、中断率和成功率。

### 分状态统计

从步骤1的 `by_status` 聚合获取各状态的 React 数，计算占比。

### 分错误码统计

从步骤2的 `by_error_code` 聚合获取各错误码的 React 数，分析高频错误码。

### 分错误名称统计

从步骤2的 `by_error_name` 聚合获取各错误名称的 React 数，定位错误根因。

### 错误详情深度分析

对于高频错误，查询步骤4获取具体的 errorDetail.detail 内容，分析实际原因。

---

## 索引信息

**集群**：`wpt_sfai_default`

| 索引名 | 文档数 | 用途 |
|--------|--------|------|
| duplex_react | React 记录 | 稳定性统计核心索引 |
| duplex_session | 会话记录 | 会话维度统计 |
| duplex_message | 消息记录 | 消息维度统计 |

### duplex_react 索引字段

| 字段 | 类型 | 说明 |
|------|------|------|
| id | keyword | React 唯一标识 |
| sessionId | keyword | 会话 ID |
| bizId | keyword | 业务标识 |
| status | keyword | 状态（INIT/PENDING/PROCESSING/INTERRUPTED/COMPLETE/ERROR/MERGED） |
| errorCode | long | 错误码（status=ERROR 时填写） |
| errorDetail.code | long | 错误详情-错误码 |
| errorDetail.name | text+keyword | 错误详情-错误名称 |
| errorDetail.detail | text+keyword | 错误详情-错误描述 |
| summary | text | 摘要 |
| heartbeat | long | 心跳时间 |
| host | keyword | 主机 |
| traceId | keyword | 链路追踪 ID |
| sessionCreator | keyword | 会话创建者 |
| isDelete | long | 是否删除（0=正常, 1=已删除） |
| createdAt | long | 创建时间（毫秒时间戳） |
| updatedAt | long | 更新时间（毫秒时间戳） |

### duplex_session 索引字段

| 字段 | 类型 | 说明 |
|------|------|------|
| id | keyword | 会话唯一标识 |
| sessionId | keyword | 会话 ID |
| bizId | keyword | 业务标识 |
| content | text | 内容 |
| status | keyword | 状态 |
| errorCode | long | 错误码 |
| errorDetail.code | long | 错误详情-错误码 |
| errorDetail.name | text+keyword | 错误详情-错误名称 |
| errorDetail.detail | text+keyword | 错误详情-错误描述 |
| sender | keyword | 发送者 |
| senderRole | keyword | 发送者角色 |
| receiver | keyword | 接收者 |
| receiverRole | keyword | 接收者角色 |
| seq | long | 序号 |
| sessionCreator | keyword | 会话创建者 |
| traceId | keyword | 链路追踪 ID |
| isDelete | long | 是否删除 |
| context | object | 上下文信息（含 bizId、clientId、clientType、model_name 等） |
| createdAt | long | 创建时间（毫秒时间戳） |
| updatedAt | long | 更新时间（毫秒时间戳） |

### duplex_message 索引字段

| 字段 | 类型 | 说明 |
|------|------|------|
| id | keyword | 消息唯一标识 |
| msgId | keyword | 消息 ID |
| sessionId | keyword | 会话 ID |
| reactId | keyword | React ID |
| bizId | keyword | 业务标识 |
| content | text | 消息内容 |
| status | keyword | 状态 |
| errorCode | long | 错误码 |
| errorDetail.code | long | 错误详情-错误码 |
| errorDetail.name | text+keyword | 错误详情-错误名称 |
| errorDetail.detail | text+keyword | 错误详情-错误描述 |
| sender | keyword | 发送者 |
| senderRole | keyword | 发送者角色 |
| receiver | keyword | 接收者 |
| receiverRole | keyword | 接收者角色 |
| seq | long | 序号 |
| processingTime | long | 处理时间 |
| sessionCreator | keyword | 会话创建者 |
| traceId | keyword | 链路追踪 ID |
| isDelete | long | 是否删除 |
| context | object | 上下文信息（含 bizId、clientId、clientType、model_name 等） |
| createdAt | long | 创建时间（毫秒时间戳） |
| updatedAt | long | 更新时间（毫秒时间戳） |

---

## 约束

- **使用 eagle search expert 直连查询**，不受白名单限制
- **稳定性统计核心索引为 duplex_react**
- 不要将原始 JSON 直接展示给用户，需总结分析
- 输出格式：按照 `templates/report_template.md` 模版，产出一致的报表
- 归档：在进行环比计算时，查询 history 中是否有归档过的数据，避免重复查询。每次产出报表后，询问用户，待用户确认后，对报表进行归档，归档格式文件 `{startDate}-{endDate}.md`

# 过去七天（{startDate} 至 {endDate}）双工稳定性统计

## 总体概况

| 指标 | 数值 | 环比 |
|------|------|------|
| 总 React 数 | {totalReacts} | {totalReactsDiff} |
| 错误 React 数 | {errorReacts} | {errorReactsDiff} |
| 中断 React 数 | {interruptedReacts} | {interruptedReactsDiff} |
| 完成 React 数 | {completeReacts} | {completeReactsDiff} |

## 核心指标

| 指标 | 数值 |
|------|------|
| 错误率 | {errorRate} |
| 中断率 | {interruptedRate} |
| 成功率 | {completeRate} |
| 异常率 | {abnormalRate} |

## 状态分布

| 状态 | 数量 | 占比 |
|------|------|------|
| init | {initCount} | {initRate} |
| pending | {pendingCount} | {pendingRate} |
| processing | {processingCount} | {processingRate} |
| interrupted | {interruptedCount} | {interruptedRate} |
| complete | {completeCount} | {completeRate} |
| error | {errorCount} | {errorRate} |
| merged | {mergedCount} | {mergedRate} |

## 分业务异常率

| 业务 | 总 React 数 | 错误数 | 中断数 | 异常率 |
|------|------------|--------|--------|--------|
| {bizId} | {bizTotal} | {bizError} | {bizInterrupted} | {bizAbnormalRate} |

## 错误码分布

| 错误码 | 错误名称 | 数量 | 占比 |
|--------|----------|------|------|
| {errorCode} | {errorName} | {errorCount} | {errorRate} |

## 错误名称分布

| 错误名称 | 数量 | 占比 |
|----------|------|------|
| {errorName} | {nameCount} | {nameRate} |

### 错误详情分析

| 错误码 | 错误名称 | 错误详情 | bizId |
|--------|----------|----------|-------|
| {errorCode} | {errorName} | {errorDetail} | {bizId} |

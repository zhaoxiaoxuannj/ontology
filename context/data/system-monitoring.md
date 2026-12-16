---
capability_id: system-monitoring
data_stores: mysql, redis
key_table_count: 3
last_updated: 2026-12-15
---

# 数据画像：系统监控与仪表盘

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology_db | MySQL 8.0 | 监控指标、告警记录、LLM调用记录的持久化存储 | Redis 前置缓存(key前缀 monitor:) |
| ontology_cache | Redis 6.2 | 仪表盘配置缓存和分布式锁 | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| t_service_metric | ontology | 服务健康指标采集记录表，每30秒为每个服务保存一条指标 | 10^6 |
| t_llm_call_record | ontology | 大模型调用记录表，每次LLM调用产生一条记录 | 10^5 |
| t_alert | ontology | 告警记录表，服务异常时创建告警 | 10^4 |

> 表来源：backend/app/models/monitor.py（SQLAlchemy ORM模型定义）

## 3. 关键字段语义

### t_service_metric

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | Integer | 主键 | 自增 |
| service_name | String(50) | 服务名称 | 如 backend-api、database、neo4j、llm-gateway、minio、redis |
| status | String(20) | 服务状态 | healthy=健康、warning=警告、unhealthy=不可用 |
| response_ms | Float | 响应时间（毫秒） | 可为null，表示服务不可达时无响应时间 |
| cpu_percent | Float | CPU使用率百分比 | 主机资源指标，可为null |
| memory_percent | Float | 内存使用率百分比 | 主机资源指标，可为null |
| disk_percent | Float | 磁盘使用率百分比 | 主机资源指标，可为null |
| collected_at | DateTime | 指标采集时间 | 默认当前UTC时间，有索引 ix_service_metric_collected_at |

### t_llm_call_record

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | Integer | 主键 | 自增 |
| caller_module | String(50) | 调用模块 | copilot、agent、builder、rule_engine等 |
| model_name | String(100) | 大模型名称 | 如 gpt-4、gpt-3.5-turbo、claude-2等，可为null |
| prompt_tokens | Integer | prompt token数量 | 输入token数，可为null |
| completion_tokens | Integer | completion token数量 | 输出token数，可为null |
| latency_ms | Float | 调用延迟（毫秒） | 从发起请求到收到响应的总耗时，可为null |
| success | Boolean | 调用是否成功 | true=成功、false=失败，默认true |
| created_at | DateTime | 调用时间 | 默认当前UTC时间，有索引 ix_llm_call_created_at |

### t_alert

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | Integer | 主键 | 自增 |
| level | String(20) | 告警级别 | critical=严重、warning=警告、info=提示 |
| service_name | String(50) | 触发告警的服务名称 | 如 backend-api、database等 |
| message | Text | 告警消息描述 | 详细描述告警原因，如"Neo4j服务不可达" |
| resolved | Boolean | 是否已解决 | false=未解决、true=已解决，默认false，有索引 ix_alert_resolved |
| created_at | DateTime | 告警创建时间 | 默认当前UTC时间，有索引 ix_alert_created_at |
| resolved_at | DateTime | 告警解决时间 | 可为null，表示尚未解决 |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| 无外键约束 | — | — | 三张表相互独立，无外键关联 |

> 关系来源：从ORM模型定义分析，三张表各自独立，通过业务逻辑关联而非数据库外键

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| t_service_metric | 后台采集任务每30秒批量插入指标 | SQLAlchemy会话自动提交，无显式锁 | 高频率写入可能导致数据库连接池耗尽 |
| t_alert | 多个采集周期同时检测到服务异常可能重复创建告警 | 业务层去重：创建前查询是否存在同服务同级别的未解决告警 | 若去重查询与创建非原子操作，极端情况下仍可能产生重复告警 |
| Redis monitor:config | 多用户同时修改仪表盘配置 | SET命令覆盖，无分布式锁 | 最后写入者获胜，可能丢失并发修改 |
| t_llm_call_record | 多个模块并发调用LLM并记录 | SQLAlchemy会话自动提交，无显式锁 | 高频调用场景下写入压力大，建议批量插入优化 |

## 6. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- 〔未知〕MySQL数据库的具体版本号和连接池配置（最大连接数、超时时间等），需从application.yml或数据库配置文件确认
- 〔未知〕Redis缓存的具体key命名规范和TTL策略，需从缓存层代码确认
- 〔高风险·需人工补充〕t_alert表的告警去重逻辑在并发场景下的安全性，需确认是否需要数据库唯一索引或事务保护
- 〔未知〕历史数据清理策略的具体执行时间和保留周期，collector.py中cleanup_old_metrics(days=7)和cleanup_old_alerts(days=30)的参数是否可配置

---
capability_id: data-ingestion
data_stores: sqlite, redis
key_table_count: 6
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 SQL/MySQL/Spring 示例为主示例；非 Java/MySQL 项目请替换为等价物（如 Django models、Prisma schema、Go struct tag、SQL 迁移文件）。 -->

# 数据画像：数据接入与管理

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology.db | SQLite 3.x | 连接(Connection)、资产(Asset)、对象绑定(ObjectBinding)、质量规则(QualityRule)、血缘边(LineageEdge)等核心元数据的持久存储 | 进程内 LRU 缓存（execute_service.py，无 Redis 依赖） |
| localhost:6379 | Redis 6.x | 系统健康检查探针使用（monitor/collector.py），非本 capability 核心依赖 | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| connections | public | 数据源物理连接定义表，承载 endpoint/database/driver/params 及凭据加密引用 | 10^1-10^2 |
| assets | public | 资产注册表，区分结构化(table/sql_view)和非结构化(document)两种形态，存元数据/契约/统计 | 10^2-10^4 |
| object_bindings | public | 本体对象与资产的强类型映射表，区分 primary/enrichment/document_evidence 三种角色 | 10^2-10^3 |
| quality_rules | public | 数据质量规则表，实现 Palantir Foundry 风格的质量契约模型（freshness/row_count/null_ratio/pk_uniqueness/schema_stable） | 10^1-10^3 |
| health_statuses | public | 质量规则评估结果留痕表，每次评估写入一条记录，最新一条代表当前状态 | 10^3-10^5 |
| lineage_edges | public | 本体侧血缘边表，维护 Asset → ObjectType → Action 的血缘关系 | 10^2-10^4 |

> 表来源：backend/app/models/connection.py, backend/app/models/asset.py, backend/app/models/object_binding.py, backend/app/models/quality_rule.py, backend/app/models/lineage_edge.py

## 3. 关键字段语义

### connections

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | varchar(36) | 主键 | UUID v4 格式 |
| name | varchar(120) | 连接名称 | 唯一约束，不可为空 |
| category | varchar(30) | 连接类别 | database\|object_storage\|file_transfer\|message_queue\|api |
| type | varchar(30) | 具体类型 | database: mysql/postgresql/oracle/sqlserver/hive/clickhouse/neo4j; object_storage: s3/oss/cos/obs/minio; file_transfer: ftp/sftp/hdfs; message_queue: kafka/pulsar/rocketmq/rabbitmq; api: rest |
| host | varchar(200) | 主机地址 | DB 类专用，其它 category 留默认值 "" |
| port | int | 端口号 | DB 类专用，默认 0 |
| database | varchar(120) | 数据库名 | DB 类专用，默认 "" |
| params | json | 扩展参数 | database: {charset, ssl_ca, schema, sid, jdbc_extra}; object_storage: {endpoint, region, bucket, path_style}; file_transfer: {root_path, passive, use_tls}; message_queue: {brokers, security_protocol, sasl_mechanism}; api: {base_url, auth_type, headers} |
| credential_ref | text | 凭据加密引用 | plain://<base64_json> 格式，明文不入库 |
| credential_type | varchar(30) | 凭据类型 | 默认 "plain" |
| writable | boolean | 是否可写 | 默认 false |
| pool_size | int | 连接池容量 | 默认 4 |
| rate_limit_qps | int | QPS 限流阈值 | 默认 20 |
| description | text | 描述 | 无注释 |
| status | varchar(20) | 连接状态 | active\|inactive\|error，默认 "active" |
| enabled | boolean | 是否启用 | 默认 true |
| last_test_at | datetime | 最后测试时间 | 无注释 |
| last_test_ok | boolean | 最后测试是否成功 | 默认 false |
| last_test_message | varchar(500) | 最后测试消息 | 无注释 |
| created_at | datetime | 创建时间 | 默认 utcnow() |
| updated_at | datetime | 更新时间 | 默认 utcnow()，onupdate=utcnow() |
| created_by | varchar(36) | 创建人 ID | 无注释 |

### assets

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | varchar(36) | 主键 | UUID v4 格式 |
| name | varchar(200) | 资产名称 | 不可为空 |
| alias | varchar(120) | 短别名 | 唯一约束，跨模块引用使用（如 domain.asset_metric） |
| description | text | 描述 | 无注释 |
| kind | varchar(20) | 资产类型 | table\|sql_view\|document |
| connection_id | varchar(36) | 关联连接 ID | 外键→connections.id (RESTRICT)，table/sql_view 必填，document 当 source_type 是 file/directory 时可空 |
| locator | json | 定位器 | table: {"table": "..."}; sql_view: {"base_asset_id": "...", "sql": "...", "required_params": [...], "dependencies": [...]}; document: {"source_type": "file\|oss\|directory\|api\|mq", ...} |
| schema_snapshot | json | Schema 快照 | [{"name":"user_id","type":"string","nullable":false,"is_pk":true,"comment":"..."}, ...] |
| schema_synced_at | datetime | Schema 同步时间 | 无注释 |
| primary_key | json | 主键列名列表 | 默认 [] |
| profile | json | 统计元数据 | 行数、最近更新时间、空值率和采样时间等 |
| document_source_type | varchar(20) | 文档来源类型 | file\|oss\|directory\|api\|mq，与 locator.source_type 同步 |
| parsed_summary | text | 文档摘要/抽样 | 限 50KB |
| embedding_index_ref | varchar(300) | 向量索引指针 | 外部向量库引用 |
| refresh_policy | varchar(20) | 刷新策略 | on_demand\|hourly\|daily，默认 "on_demand" |
| cache_ttl_seconds | int | 缓存 TTL | 默认 0 |
| sensitivity_tags | json | 列级敏感度标签 | {"phone":"pii","id_card":"pii","amount":"sensitive"}，默认 {} |
| domain | varchar(60) | 业务域 | 有索引 |
| tags | json | 标签列表 | 默认 [] |
| owner | varchar(120) | 负责人 | 无注释 |
| status | varchar(20) | 资产状态 | active\|deprecated\|broken，默认 "active" |
| legacy_datasource_id | varchar(36) | 旧版数据源 ID | 兼容反查，迁移期用（M4 删除），有索引 |
| legacy_business_document_id | varchar(36) | 旧版业务文档 ID | 兼容反查，迁移期用（M4 删除），有索引 |
| created_at | datetime | 创建时间 | 默认 utcnow() |
| updated_at | datetime | 更新时间 | 默认 utcnow()，onupdate=utcnow() |
| created_by | varchar(36) | 创建人 ID | 无注释 |

### object_bindings

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | varchar(36) | 主键 | UUID v4 格式 |
| object_type_id | varchar(36) | 本体对象类型 ID | 外键→ontology_entities.id (CASCADE)，不可为空，有索引 |
| asset_id | varchar(36) | 资产 ID | 外键→assets.id (RESTRICT)，不可为空，有索引 |
| role | varchar(30) | 绑定角色 | primary\|enrichment\|document_evidence |
| field_mappings | json | 字段映射列表 | [{"attribute_id":"...","source_column":"user_id","transform":null}, ...]，默认 [] |
| id_column | varchar(120) | 主键列名 | 来自 asset.schema_snapshot |
| filter_expr | text | 过滤表达式 | 可选：限定该 Object 仅取此 Asset 中满足条件的行（参数化 WHERE 片段） |
| primary_source_column | varchar(120) | 主数据源列 | 显式一对一左关联，不从源主键推断 |
| enrichment_source_column | varchar(120) | 补充数据源列 | 显式一对一左关联，不从源主键推断 |
| status | varchar(20) | 绑定状态 | active\|needs_review（schema 漂移触发）\|deprecated，默认 "active" |
| review_reason | text | 审查原因 | 无注释 |
| active_primary_key | varchar(36) | 活跃主键 | 唯一约束，role="primary" 且 status in (None, "active") 时等于 object_type_id，否则 NULL |
| created_at | datetime | 创建时间 | 默认 utcnow() |
| updated_at | datetime | 更新时间 | 默认 utcnow()，onupdate=utcnow() |
| created_by | varchar(36) | 创建人 ID | 无注释 |

### quality_rules

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | varchar(36) | 主键 | UUID v4 格式 |
| asset_id | varchar(36) | 资产 ID | 外键→assets.id (CASCADE)，不可为空，有索引 |
| name | varchar(200) | 规则名称 | 不可为空 |
| kind | varchar(40) | 规则种类 | freshness\|row_count_min\|row_count_max\|null_ratio_max\|pk_uniqueness\|schema_stable |
| column_name | varchar(120) | 列名 | null_ratio_max/pk_uniqueness/freshness 等"列级规则"用 |
| params | json | 规则参数 | {threshold: 0.05} 等，默认 {} |
| severity | varchar(20) | 严重程度 | warning\|failure，触发阈值时的级别，默认 "warning" |
| enabled | boolean | 是否启用 | 默认 true |
| description | text | 描述 | 无注释 |
| created_at | datetime | 创建时间 | 默认 utcnow() |
| updated_at | datetime | 更新时间 | 默认 utcnow()，onupdate=utcnow() |
| created_by | varchar(36) | 创建人 ID | 无注释 |

### health_statuses

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | varchar(36) | 主键 | UUID v4 格式 |
| rule_id | varchar(36) | 规则 ID | 外键→quality_rules.id (CASCADE)，不可为空，有索引 |
| asset_id | varchar(36) | 资产 ID | 外键→assets.id (CASCADE)，不可为空，有索引 |
| status | varchar(20) | 评估状态 | healthy\|warning\|failure\|unknown |
| value_numeric | float | 数值结果 | 无注释 |
| message | text | 消息 | 无注释 |
| ran_at | datetime | 执行时间 | 默认 utcnow()，有索引 |

### lineage_edges

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | varchar(36) | 主键 | UUID v4 格式 |
| source_kind | varchar(40) | 源节点类型 | asset\|object_type\|action\|rule |
| source_id | varchar(36) | 源节点 ID | 不可为空 |
| target_kind | varchar(40) | 目标节点类型 | asset\|object_type\|action\|rule |
| target_id | varchar(36) | 目标节点 ID | 不可为空 |
| relation | varchar(40) | 关系类型 | binds_to\|reads\|writes\|derives_from |
| via_module | varchar(40) | 来源模块 | binding\|execute\|action\|builder |
| via_purpose | varchar(80) | 目的 | 来自 ExecutionLog.purpose，仅白名单 purpose 写 |
| weight | int | 调用频次权重 | 同一边重复 emit 时 +1，默认 1 |
| first_seen_at | datetime | 首次出现时间 | 默认 utcnow() |
| last_seen_at | datetime | 最后出现时间 | 默认 utcnow()，onupdate=utcnow() |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| assets.connection_id | connections.id | N:1 | RESTRICT（删除连接前必须先删除或迁移其下资产） |
| object_bindings.object_type_id | ontology_entities.id | N:1 | CASCADE（删除本体对象时自动删除其所有绑定） |
| object_bindings.asset_id | assets.id | N:1 | RESTRICT（删除资产前必须先解除其所有绑定） |
| quality_rules.asset_id | assets.id | N:1 | CASCADE（删除资产时自动删除其所有质量规则） |
| health_statuses.rule_id | quality_rules.id | N:1 | CASCADE（删除规则时自动删除其所有评估记录） |
| health_statuses.asset_id | assets.id | N:1 | CASCADE（删除资产时自动删除其所有健康状态记录） |

> 关系来源：FOREIGN KEY 约束

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| connections | 多用户并发测试连接 | 进程内 _ConnectionPool 线程锁（threading.Lock），LIFO 栈式连接池，空闲超时 300 秒 | 高并发下连接池竞争可能导致等待；连接空闲超时需要重连 |
| assets | 多用户并发注册/更新资产 Schema | SQLAlchemy Session 事务隔离（SQLite 默认 SERIALIZABLE），Schema 变更时同步失效绑定状态 | SQLite 写锁可能导致并发写入阻塞；需确保单写者模式或使用 WAL 模式 |
| object_bindings | 创建绑定时检查三元组唯一性 | UniqueConstraint(object_type_id, asset_id, role)，before_insert/before_update 事件钩子设置 active_primary_key | 高并发插入可能触发唯一约束冲突；需在应用层先查询再插入 |
| lineage_edges | 事件驱动异步写入血缘边 | UniqueConstraint(source_kind, source_id, target_kind, target_id, relation, via_module)，重复 emit 时 weight+1 | 高频事件可能导致 weight 无限增长，影响查询性能；无上限控制机制 〔高风险·需人工补充〕 |
| credential_ref | 凭据加密存储与解密读取 | vault.store() base64 编码，retrieve() 解码，明文仅在内存中短暂存在 | 当前使用 base64 而非真正加密（如 AES），安全性不足 〔高风险·需人工补充〕 |

## 6. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- **§5 第 4 行**：lineage_edges 表的 weight 字段无上限控制机制，高频事件可能导致 weight 无限增长，影响查询性能。需确认生产环境是否有定期清理或上限控制策略。
- **§5 第 5 行**：credential_ref 字段当前使用 base64 编码（plain:// 前缀）而非真正的加密算法（如 AES），即使数据库泄露也可能被轻易解码。需确认生产环境是否启用了更强的加密机制（如 CREDENTIAL_ENCRYPTION_KEY 配置项的实际用途）。

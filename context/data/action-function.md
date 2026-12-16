---
capability_id: action-function
data_stores: sqlite, redis
key_table_count: 4
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 SQL/MySQL/Spring 示例为主示例；非 Java/MySQL 项目请替换为等价物（如 Django models、Prisma schema、Go struct tag、SQL 迁移文件）。 -->

# 数据画像：Action & Function 执行引擎

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology.db | SQLite 3 | Action、Function 定义及执行记录的持久存储 | Redis 前置缓存（通过 function_runtime.registry 内存缓存） |
| localhost:6379 | Redis 6.2 | Function 注册表内存缓存的持久化后备、分布式锁 | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| entity_actions | ontology | Action 定义表，存储 Action 元数据、执行器配置和参数定义 | 10^2-10^3 |
| action_executions | ontology | Action 执行记录表，每次执行产生一条记录，包含幂等键和执行结果 | 10^4-10^6 |
| ontology_functions | ontology | Function 定义表，存储 Function 逻辑体、源码路径和执行统计 | 10^2-10^3 |
| audit_logs | ontology | 审计日志表，记录 Action/Function 的创建、更新、删除和执行操作 | 10^5-10^7 |

> 表来源：backend/app/models/action.py、backend/app/models/action_execution.py、backend/app/models/function.py、backend/app/models/audit.py

## 3. 关键字段语义

### entity_actions

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键 | UUID v4 格式 |
| entity_id | String(36) | 关联实体 ID，domain 类型必填 | 外键→ontology_entities.id，ON DELETE CASCADE |
| ontology_id | String(36) | 所属本体 ID | 外键→scenario_dict.id，索引 |
| name | String(200) | Action 名称 | 非空 |
| category | String(20) | 分类 | domain=领域行动，system=系统行动 |
| action_type | String(30) | 执行器类型 | api_call、sql_exec、modify_attribute、notification、call_function、custom_script |
| type_config | JSON | 执行器配置 | JSON 对象，结构取决于 action_type |
| description | Text | Action 描述 | 可为空 |
| status | String(20) | 状态 | active=激活，inactive=停用，draft=草稿 |
| impact_count | Integer | 累计影响次数 | 仅 dry_run=false 且执行成功时累加 |
| parameters_json | JSON | 参数定义列表 | JSON 数组，每个元素包含 name、type、required、description、entity_attribute_id |
| output_schema | JSON | 输出字段定义列表 | JSON 数组，每个元素包含 name、type、description |
| created_at | DateTime | 创建时间 | UTC 时间戳 |
| updated_at | DateTime | 更新时间 | UTC 时间戳，更新时自动填充 |

### action_executions

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键 | UUID v4 格式 |
| action_id | String(36) | 关联 Action ID | 外键→entity_actions.id，ON DELETE CASCADE |
| ontology_id | String(36) | 执行时的本体 ID | 快照，防止 Action 本体变更后历史混乱 |
| user_id | String(36) | 执行人 ID | 外键→users.id |
| idempotency_key | String(120) | 幂等键 | 最长 120 字符，同一用户下唯一 |
| request_hash | String(64) | 请求哈希 | SHA256 摘要，用于检测相同幂等键但不同参数的情况 |
| params | JSON | 执行参数 | JSON 对象，运行时传入的参数值 |
| dry_run | Boolean | 是否干跑模式 | true=不实际执行副作用 |
| state | String(20) | 执行状态 | pending=待执行，executing=执行中，succeeded=成功，failed=失败，unknown=未知 |
| message | Text | 执行结果消息 | 成功或失败的原因说明 |
| output | JSON | 执行输出 | JSON 对象，结构取决于执行器类型 |
| started_at | DateTime | 开始执行时间 | UTC 时间戳 |
| finished_at | DateTime | 完成时间 | UTC 时间戳 |
| created_at | DateTime | 创建时间 | UTC 时间戳 |

### ontology_functions

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键 | UUID v4 格式 |
| entity_id | String(36) | 主关联实体 ID | 外键→ontology_entities.id，ON DELETE SET NULL |
| ontology_id | String(36) | 所属本体 ID | 外键→scenario_dict.id，索引 |
| entity_ids | JSON | 关联实体 ID 列表 | JSON 数组，支持多实体关联 |
| name | String(200) | Function 名称 | 非空 |
| description | Text | Function 描述 | 默认空字符串 |
| return_type | String(50) | 返回值类型 | string、number、boolean、object、array |
| input_schema | JSON | 输入参数定义列表 | JSON 数组，每个元素包含 name、type、required、description、entity_id、attribute_id |
| logic_type | String(30) | 逻辑类型 | expression=表达式，sql=SQL 查询，python=Python 源码 |
| logic_body | Text | 逻辑体 | expression/sql 类型时为表达式或 SQL，python 类型时为空 |
| status | String(20) | 状态 | active=激活，inactive=停用，draft=草稿 |
| tags | JSON | 标签列表 | JSON 数组 |
| callable_name | String(100) | 可调用的函数名 | Python 函数的入口名称，必须为有效 Python 标识符 |
| is_derived_property | Boolean | 是否为派生属性 | 默认 false |
| execution_count | Integer | 累计执行次数 | 仅测试成功时累加 |
| last_executed | DateTime | 最后执行时间 | UTC 时间戳 |
| source_path | String(500) | 源码文件路径 | Python 类型时指向工作区 main.py |
| func_name | String(100) | 源码中的函数名 | 可能与 callable_name 不同 |
| checksum | String(64) | 源码校验和 | SHA256，用于检测文件变化 |
| registered_by | String(20) | 注册方式 | ui=UI 创建，watcher=文件监听器自动注册 |
| created_at | DateTime | 创建时间 | UTC 时间戳 |
| updated_at | DateTime | 更新时间 | UTC 时间戳 |

### audit_logs

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | Integer | 主键 | 自增 |
| user_id | String(36) | 操作用户 ID | 外键→users.id |
| user_name | String(100) | 操作用户名 | 快照，防止用户改名后历史混乱 |
| action | String(50) | 操作类型 | create、update、delete、execute、manual_reconciliation |
| target_type | String(50) | 目标类型 | action、function、notification |
| target_id | String(36) | 目标 ID | Action/Function ID |
| target_name | String(200) | 目标名称 | 快照 |
| changes | JSON | 变更详情 | update 操作时记录字段级变更，JSON 数组 |
| details | Text | 详细信息 | execute 操作时记录执行参数和结果 |
| status | String(20) | 操作状态 | success、failed、unknown |
| timestamp | DateTime | 操作时间 | UTC 时间戳，索引 |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| entity_actions.entity_id | ontology_entities.id | N:1 | ON DELETE CASCADE，删除实体时级联删除关联 Action |
| entity_actions.ontology_id | scenario_dict.id | N:1 | 无级联，删除本体时需手动清理 |
| action_executions.action_id | entity_actions.id | N:1 | ON DELETE CASCADE，删除 Action 时级联删除执行记录 |
| action_executions.user_id | users.id | N:1 | 无级联 |
| ontology_functions.entity_id | ontology_entities.id | N:1 | ON DELETE SET NULL，删除实体时置空 |
| ontology_functions.ontology_id | scenario_dict.id | N:1 | 无级联 |
| audit_logs.user_id | users.id | N:1 | 无级联 |

> 关系来源：SQLAlchemy ForeignKey 约束定义

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| entity_actions | 多用户同时更新同一 Action | SQLAlchemy 事务隔离（SQLite 默认 SERIALIZABLE） | SQLite 写锁可能导致并发写入阻塞 |
| action_executions | 多请求使用相同幂等键执行同一 Action | 原子 UPDATE ... WHERE state='pending' + IntegrityError 捕获 | 高并发下可能出现多个请求同时创建执行记录，通过唯一索引和异常处理保证幂等性 |
| ontology_functions | 文件监听器和 UI 同时修改 Function | FunctionRegistry.mutation_lock() RLock 序列化 | Watcher 线程和 UI 操作共享锁，防止竞态条件导致重复注册或删除后重建 |
| ontology_functions.callable_name + ontology_id | 创建同名 Function | 数据库唯一约束检查（应用层查询） | 应用层检查存在竞态窗口，需依赖数据库唯一索引兜底（当前未显式定义 UNIQUE 约束） |
| Redis function_registry cache | 多进程同时访问注册表缓存 | 无分布式锁，依赖单进程内存缓存 | 多实例部署时需确保每个实例独立维护缓存，或通过 Redis Pub/Sub 同步 |

## 6. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- 〔未知〕action_executions 表的唯一索引定义：代码中通过 IntegrityError 捕获处理幂等键冲突，但未在模型中显式定义 UNIQUE 约束，需确认数据库层面是否有唯一索引
- 〔未知〕ontology_functions.callable_name + ontology_id 的唯一性约束：代码中通过查询检查重复，但未在模型中定义 UNIQUE 约束，需确认是否需要添加数据库级唯一索引
- 〔高风险·需人工补充〕Redis 在多实例部署下的缓存一致性策略：当前设计为每个进程独立维护内存缓存，若部署多实例需确认是否需要 Redis Pub/Sub 或其他同步机制
- 〔未知〕audit_logs 表的索引策略：timestamp 字段有索引，但需确认是否需要对 target_type + target_id 组合建立复合索引以优化查询性能

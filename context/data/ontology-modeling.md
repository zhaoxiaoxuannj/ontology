---
capability_id: ontology-modeling
data_stores: sqlite, redis
key_table_count: 6
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 SQL/MySQL/Spring 示例为主示例；非 Java/MySQL 项目请替换为等价物（如 Django models、Prisma schema、Go struct tag、SQL 迁移文件）。 -->

# 数据画像：本体建模核心能力

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology.db | SQLite 3.x | 本体实体、属性、关系、版本快照、共享机制的持久存储 | — |
| Redis 6.2 | Redis 6.2 | 服务健康检查和监控数据采集 | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| ontology_entities | main | 本体实体定义表，存储实体名称、层级、状态和配置信息 | 10^2-10^3 |
| entity_attributes | main | 实体属性定义表，存储属性的类型、约束和数据源映射 | 10^3-10^4 |
| entity_relations | main | 实体间关系定义表，存储关系的基数、类型和方向 | 10^2-10^3 |
| ontology_versions | main | 本体版本管理表，存储版本的审批状态和发布时间 | 10^2-10^3 |
| ontology_version_entities | main | 版本实体快照表，冻结发布时的实体结构和绑定信息 | 10^3-10^4 |
| ontology_shared_refs | main | 跨本体共享引用表，记录实体在不同本体间的共享关系 | 10^2-10^3 |

> 表来源：backend/app/models/entity.py, backend/app/models/relation.py, backend/app/models/version.py, backend/app/models/shared_ref.py

## 3. 关键字段语义

### ontology_entities

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | VARCHAR(36) | 主键 | UUID格式 |
| name | VARCHAR(100) | 实体英文名称 | PascalCase命名，同ontology_id下唯一 |
| name_cn | VARCHAR(100) | 实体中文名称 | 无注释 |
| tier | INTEGER | 实体层级 | 1=核心层,2=领域层,3=场景层 |
| status | VARCHAR(20) | 实体状态 | active=活跃,published=已发布 |
| description | TEXT | 实体描述 | 无注释 |
| config_json | JSON | 配置信息 | 包含asset_id、table_name、primary_key等 |
| scenario_codes | JSON | 场景编码列表 | 用于多本体共享场景 |
| ontology_id | VARCHAR(36) | 所属本体ID | 外键→scenario_dict.id |
| created_at | DATETIME | 创建时间 | 默认当前时间 |
| updated_at | DATETIME | 更新时间 | 自动更新 |
| created_by | VARCHAR(36) | 创建者ID | 关联用户ID |
| publish_config | JSON | 发布配置 | 无注释 |

### entity_attributes

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | VARCHAR(36) | 主键 | UUID格式 |
| entity_id | VARCHAR(36) | 所属实体ID | 外键→ontology_entities.id，ON DELETE CASCADE |
| name | VARCHAR(100) | 属性名称 | snake_case命名，同entity_id下唯一 |
| type | VARCHAR(20) | 数据类型 | string/number/boolean/date/json/ref/computed |
| description | TEXT | 属性描述 | 无注释 |
| required | BOOLEAN | 是否必填 | true/false |
| example | VARCHAR(200) | 示例值 | 无注释 |
| constraints_json | JSON | 约束条件 | 如枚举值、正则表达式等 |
| source_table | VARCHAR(200) | 源表名 | 数据资产中的表名 |
| source_field | VARCHAR(200) | 源字段名 | 数据资产中的列名 |
| data_status | VARCHAR(20) | 数据状态 | 未确认来源/已确认 |
| shared_attribute_id | VARCHAR(36) | 共享属性ID | 外键→ontology_shared_attributes.id，ON DELETE SET NULL |

### entity_relations

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | VARCHAR(36) | 主键 | UUID格式 |
| from_entity_id | VARCHAR(36) | 源实体ID | 外键→ontology_entities.id，ON DELETE CASCADE |
| to_entity_id | VARCHAR(36) | 目标实体ID | 外键→ontology_entities.id，ON DELETE CASCADE |
| name | VARCHAR(100) | 关系名称 | 如has_order、belongs_to |
| rel_type | VARCHAR(30) | 关系类型 | has_one/has_many/belongs_to/many_to_many |
| cardinality | VARCHAR(10) | 基数 | 1:1/1:N/N:1/N:N |
| acyclic | BOOLEAN | 是否禁止循环 | true表示不允许形成环 |
| description | TEXT | 关系描述 | 无注释 |
| source_field | VARCHAR(100) | 源端字段 | 可选，关联的属性名 |
| target_field | VARCHAR(100) | 目标端字段 | 可选，关联的属性名 |
| created_at | DATETIME | 创建时间 | 默认当前时间 |

### ontology_versions

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | VARCHAR(36) | 主键 | UUID格式 |
| version_number | INTEGER | 版本号 | 同ontology_id下唯一，递增 |
| name | VARCHAR(200) | 版本名称 | 无注释 |
| ontology_id | VARCHAR(36) | 所属本体ID | 外键→scenario_dict.id |
| description | TEXT | 版本描述 | 无注释 |
| status | VARCHAR(20) | 版本状态 | draft=submitted/pending_approval=published=rejected |
| created_by | VARCHAR(36) | 创建者ID | 关联用户ID |
| approved_by | VARCHAR(36) | 审批者ID | 关联用户ID |
| created_at | DATETIME | 创建时间 | 默认当前时间 |
| submitted_at | DATETIME | 提交时间 | 提交审批时设置 |
| published_at | DATETIME | 发布时间 | 审批通过时设置 |
| rejected_at | DATETIME | 驳回时间 | 驳回时设置 |
| reject_reason | TEXT | 驳回原因 | 无注释 |
| rollback_from | INTEGER | 回滚来源版本号 | 指向被回滚的版本号 |
| is_active | BOOLEAN | 是否为活动版本 | true表示当前生效版本 |
| components_frozen | BOOLEAN | 组件是否已冻结 | 提交审批时冻结函数和动作快照 |

### ontology_version_entities

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | VARCHAR(36) | 主键 | UUID格式 |
| version_id | VARCHAR(36) | 所属版本ID | 外键→ontology_versions.id，ON DELETE CASCADE |
| source_entity_id | VARCHAR(36) | 源实体ID | 指向ontology_entities.id |
| name | VARCHAR(100) | 实体名称 | 快照时的名称 |
| name_cn | VARCHAR(100) | 实体中文名称 | 快照时的中文名 |
| tier | INTEGER | 实体层级 | 快照时的层级 |
| description | TEXT | 实体描述 | 快照时的描述 |
| config_json | JSON | 配置信息 | 快照时的配置 |
| publish_config | JSON | 发布配置 | 快照时的发布配置 |
| scenario_codes | JSON | 场景编码列表 | 快照时的场景编码 |
| binding_snapshot | JSON | 绑定快照 | 包含asset_id、field_mappings、enrichments等，确保发布后不可变 |

### ontology_shared_refs

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | VARCHAR(36) | 主键 | UUID格式 |
| source_ontology_id | VARCHAR(36) | 源本体ID | 外键→scenario_dict.id，被共享的本体 |
| target_ontology_id | VARCHAR(36) | 目标本体ID | 外键→scenario_dict.id，接收共享的本体 |
| entity_id | VARCHAR(36) | 实体ID | 外键→ontology_entities.id，ON DELETE CASCADE |
| shared_at | DATETIME | 共享时间 | 默认当前时间 |
| shared_by | VARCHAR(100) | 共享操作者 | 执行共享的用户ID |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| ontology_entities.id | entity_attributes.entity_id | 1:N | ON DELETE CASCADE，删除实体时级联删除所有属性 |
| ontology_entities.id | entity_relations.from_entity_id | 1:N | ON DELETE CASCADE，删除实体时级联删除相关关系 |
| ontology_entities.id | entity_relations.to_entity_id | 1:N | ON DELETE CASCADE，删除实体时级联删除相关关系 |
| ontology_entities.id | ontology_shared_refs.entity_id | 1:N | ON DELETE CASCADE，删除实体时级联删除共享引用 |
| ontology_versions.id | ontology_version_entities.version_id | 1:N | ON DELETE CASCADE，删除版本时级联删除所有快照实体 |
| ontology_version_entities.id | ontology_version_attributes.version_entity_id | 1:N | ON DELETE CASCADE，删除快照实体时级联删除属性 |
| ontology_version_entities.id | ontology_version_relations.from_version_entity_id | 1:N | ON DELETE CASCADE |
| ontology_version_entities.id | ontology_version_relations.to_version_entity_id | 1:N | ON DELETE CASCADE |
| entity_attributes.shared_attribute_id | ontology_shared_attributes.id | N:1 | ON DELETE SET NULL，删除共享属性时将引用设为NULL |

> 关系来源：FOREIGN KEY 约束

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| ontology_versions | 多管理员同时审批同一版本 | 无显式锁，使用简单UPDATE语句设置is_active | 〔高风险·需人工补充〕可能存在竞态条件，导致多个版本同时被标记为active |
| ontology_versions | 创建新版本时计算version_number | 查询MAX(version_number)+1，无事务保护 | 高并发下可能产生重复版本号 |
| ontology_entities | 多用户同时编辑同一本体下的实体 | 无显式锁，依赖数据库事务隔离 | 同名实体检查在创建时进行，但无防重入机制 |
| ontology_version_entities.binding_snapshot | 版本发布时冻结绑定信息 | 在提交审批时调用capture_binding()一次性快照 | 快照后修改draft状态的ObjectBinding不影响已发布版本 |

## 6. 需人工校验/补充

- 〔高风险·需人工补充〕第5节：ontology_versions表的并发审批场景，源码中未见分布式锁或SELECT FOR UPDATE机制，存在多个管理员同时审批导致多个版本同时active的风险
- 〔高风险·需人工补充〕第5节：创建新版本时version_number的计算逻辑（MAX+1）未加锁，高并发下可能产生版本号冲突
- 〔未知〕Redis的具体使用场景，config.py中定义了REDIS_URL但主要用于监控健康检查，未在本体建模核心流程中使用
- 〔未知〕SQLite数据库的具体版本号和连接池配置细节
- 〔未知〕binding_snapshot JSON结构的完整schema定义，仅从代码中推断包含asset_id、field_mappings、enrichments等字段

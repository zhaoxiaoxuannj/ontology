---
capability_id: skill-library
data_stores: sqlite, redis
key_table_count: 3
last_updated: 2026-12-15
---

# 数据画像：技能库管理

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology.db | SQLite 3 | 技能定义、版本快照、测试运行记录的持久存储 | — |
| localhost:6379 | Redis 6.2 | 〔未知〕可能用于分布式锁或会话缓存，但技能模块未直接使用 | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| skills | public | 技能主表，存储技能元数据、配置、Schema 和测试用例 | 10^2-10^3 |
| skill_versions | public | 不可变版本快照表，存储发布时的完整内容和指纹 | 10^2-10^3 |
| skill_test_runs | public | 测试运行记录表，每次测试产生一条记录 | 10^3-10^4 |
| skill_tools | public | 技能工具代码表（预留功能，当前未使用） | 10^0-10^2 |

> 表来源：backend/app/models/skill.py、backend/app/models/skill_version.py、backend/app/models/skill_tool.py（SQLAlchemy ORM 模型）

## 3. 关键字段语义

### skills

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键，技能唯一标识 | UUID v4 格式，由 gen_uuid() 生成 |
| name | String(100) | 技能名称 | 不能为空，最大 100 字符 |
| description | Text | 技能描述 | 默认空字符串 |
| skill_type | String(20) | 技能类型 | builtin（内置）或 instruction（指令式），默认为 builtin |
| config_json | JSON | 配置信息（包含可见性、团队等元数据） | 可为 null，存储 visibility、owner_team 等字段 |
| code_ref | String(100) | 代码引用 | 默认为空字符串，用于执行时查找技能 |
| status | String(20) | 技能状态 | draft（草稿）、active（活跃）、archived（已归档），默认为 active |
| current_version | Integer | 当前版本号 | 默认为 0，发布后递增 |
| input_schema | JSON | 输入 Schema（JSON Schema 格式） | 可为 null |
| output_schema | JSON | 输出 Schema（JSON Schema 格式） | 可为 null |
| prompt_template | Text | 提示词模板 | 最大 50000 字符，默认空字符串 |
| tools | JSON | 工具引用列表 | 可为 null，存储函数/动作 ID 列表 |
| test_cases | JSON | 测试用例列表 | 可为 null，最多 50 个用例 |
| asset_refs | JSON | 资产引用列表 | 可为 null，最多 100 个引用 |
| created_by | String(100) | 创建者用户 ID | 默认为空字符串 |
| reviewed_by | String(100) | 审核者用户 ID | 默认为空字符串，发布时设置 |
| created_at | DateTime | 创建时间 | 默认为当前 UTC 时间 |
| updated_at | DateTime | 更新时间 | 默认为当前 UTC 时间，更新时自动刷新 |

### skill_versions

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键，版本唯一标识 | UUID v4 格式 |
| skill_id | String(36) | 外键，关联技能 ID | 外键→skills.id，ON DELETE CASCADE |
| version | Integer | 版本号 | 与 skill_id 组合唯一（uq_skill_version_number 约束） |
| description | Text | 版本描述 | 最大 2000 字符，默认空字符串 |
| fingerprint | String(64) | 内容指纹（SHA256） | 用于检测内容变更，64 字符十六进制字符串 |
| snapshot_json | JSON | 完整的技能快照 | 包含发布时的所有字段和依赖关系，不可变 |
| created_by | String(36) | 创建者用户 ID | 发布技能的用户 |
| created_at | DateTime | 创建时间 | 默认为当前 UTC 时间 |

### skill_test_runs

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键，测试运行记录唯一标识 | UUID v4 格式 |
| skill_id | String(36) | 外键，关联技能 ID | 外键→skills.id，ON DELETE CASCADE |
| fingerprint | String(64) | 内容指纹（SHA256） | 索引字段，用于关联测试与技能版本 |
| validation_level | String(20) | 验证级别 | runtime（运行时真实测试）或 static（静态校验） |
| status | String(20) | 测试状态 | passed（通过）、failed（失败）、not_run（未运行） |
| passed | Boolean | 是否全部通过 | 默认为 false |
| case_results | JSON | 每个测试用例的结果 | 默认为空列表，包含 answer、errors、tool_runs 等字段 |
| errors | JSON | 整体错误列表 | 默认为空列表 |
| created_by | String(36) | 创建者用户 ID | 运行测试的用户 |
| created_at | DateTime | 创建时间 | 默认为当前 UTC 时间 |

### skill_tools

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键，工具唯一标识 | UUID v4 格式 |
| skill_id | String(36) | 外键，关联技能 ID | 外键→skills.id，无 ON DELETE CASCADE |
| name | String(100) | 工具名称 | 不能为空，最大 100 字符 |
| description | Text | 工具描述 | 默认空字符串 |
| parameters | JSON | 参数定义 | 可为 null |
| code | Text | 工具代码（Python） | 默认空字符串 |
| code_type | String(20) | 代码类型 | generated（生成型），默认为 generated |
| created_at | DateTime | 创建时间 | 默认为当前 UTC 时间 |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| skill_versions.skill_id | skills.id | N:1 | ON DELETE CASCADE，删除技能时级联删除所有版本 |
| skill_test_runs.skill_id | skills.id | N:1 | ON DELETE CASCADE，删除技能时级联删除所有测试记录 |
| skill_tools.skill_id | skills.id | N:1 | 无 CASCADE，删除技能时需手动清理（skill_service.py 第 497 行） |

> 关系来源：SQLAlchemy ForeignKey 约束 / skill_service.py 删除逻辑

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| skills | 多用户同时编辑同一技能草稿 | SQLAlchemy Session 事务隔离（默认 READ COMMITTED） | 高并发下可能出现覆盖写，需前端加乐观锁或版本控制 |
| skill_versions | 多用户同时发布同一技能的最新草稿 | 数据库唯一约束 uq_skill_version_number（skill_id + version） | 第二个发布者会收到 IntegrityError，后端返回 HTTP 409 "技能已被其他会话发布，请刷新后重试" |
| skill_test_runs | 多用户同时运行同一技能的测试 | 无显式锁，每次测试创建独立记录 | 测试记录互不干扰，但可能重复执行相同用例浪费资源 |

## 6. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- 〔未知〕§1 Redis 的实际用途：config.py 中定义了 REDIS_URL，但技能模块的代码中未直接使用 Redis。需确认 Redis 是否用于会话缓存、分布式锁或其他平台级功能。
- 〔未知〕§3 skills.status 的初始值：model 中 default="active"，但 create 方法中显式设置为 "draft"。需确认默认值的实际行为。
- 〔未知〕§3 skill_tools 表的实际用途：该表定义了结构但在 skill_service.py 中仅在删除时级联删除，未见创建或使用逻辑。需确认是预留功能还是已废弃。
- 〔高风险·需人工补充〕§5 并发编辑保护：当前仅依赖数据库事务隔离，未实现应用层乐观锁（如 version 字段）。在高并发编辑场景下可能出现数据覆盖，建议增加前端版本控制或后端冲突检测。
- 〔未知〕数据库迁移策略：项目使用 SQLAlchemy ORM，但未发现 Alembic 迁移文件。需确认数据库 schema 变更的管理方式。

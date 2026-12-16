---
capability_id: platform-infrastructure
data_stores: sqlite, redis
key_table_count: 3
last_updated: 2026-12-15
---

# 数据画像：平台共享基础设施

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology.db | SQLite 3 | 用户认证、系统配置、审计日志等核心数据的持久存储 | — |
| localhost:6379 | Redis 6+ | 分布式锁、会话管理、监控数据采集（可选） | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| user | ontology | 用户账号信息，包含用户名、密码哈希、角色、激活状态和Token版本号 | 10^1-10^2 |
| system_config | ontology | 系统全局配置键值对，支持分组管理和敏感字段脱敏 | 10^1-10^2 |
| auth_challenge | ontology | SSO单点登录的一次性票据和OIDC授权流程的状态跟踪 | 10^2-10^3 |

> 表来源：backend/app/models/user.py、backend/app/models/system_config.py、backend/app/models/auth_challenge.py

## 3. 关键字段语义

### user

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 主键，UUID格式的用户唯一标识 | 由SQLAlchemy自动生成 |
| username | String(100) | 用户名，用于登录，必须唯一 | UNIQUE约束 |
| password_hash | String(255) | bcrypt哈希后的密码 | 使用bcrypt算法，cost=12 |
| name | String(100) | 用户显示名称 | 可为空 |
| email | String(200) | 邮箱地址 | UNIQUE约束，可为空 |
| role | String(50) | 用户角色 | 可选值：admin、viewer、operator，默认viewer |
| is_active | Boolean | 账号是否激活 | 默认True，禁用后所有token失效 |
| token_version | Integer | Token版本号，用于吊销机制 | 每次修改密码或角色时递增，默认1 |
| last_login_at | DateTime | 最后登录时间 | UTC时间戳，可为空 |
| created_at | DateTime | 创建时间 | UTC时间戳，自动填充 |
| updated_at | DateTime | 更新时间 | UTC时间戳，更新时自动填充 |

### system_config

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | Integer | 主键，自增ID | 由SQLite自动生成 |
| group | String(50) | 配置分组 | 可选值：basic、auth、ai、notification、storage |
| key | String(100) | 配置键名 | 在组内唯一 |
| value | Text | 配置值 | 可存储JSON字符串，如AI模型列表 |
| description | Text | 配置描述 | 可为空 |
| updated_by | String(100) | 最后修改人用户名 | 记录审计追踪 |
| updated_at | DateTime | 最后修改时间 | UTC时间戳，自动更新 |

### auth_challenge

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(64) | 主键，SHA256哈希后的secret值 | 用于快速查找 |
| kind | String(20) | 挑战类型 | 可选值：oidc（OIDC授权流程）、ticket（一次性登录票据） |
| data | JSON | 关联数据 | OIDC类型存储{nonce, verifier, redirect}；ticket类型存储{user_id} |
| state | String(20) | 状态 | 可选值：pending（待使用）、consumed（已使用） |
| expires_at | DateTime | 过期时间 | UTC时间戳，OIDC为10分钟，ticket为120秒 |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| system_config.updated_by | user.username | N:1 | 无CASCADE，删除用户时保留配置记录 |
| auth_challenge.data.user_id (ticket类型) | user.id | N:1 | 无CASCADE，从JSON中提取，非外键约束 |

> 关系来源：从列名推断

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| user.token_version | 多管理员同时修改同一用户的角色或密码 | SQLAlchemy事务隔离，UPDATE语句原子递增 | 高并发下可能出现version冲突，但SQLite的串行化特性可避免丢失更新 |
| system_config | 多管理员同时修改不同配置项 | SQLAlchemy事务隔离，按key独立更新 | 若同时修改同一配置项，后提交者覆盖先提交者，需依赖前端乐观锁或业务逻辑控制 |
| auth_challenge | SSO回调并发处理同一state | SELECT后UPDATE state='consumed'，通过rowcount校验 | 若两个请求同时到达，第二个请求会因state已变为consumed而失败，符合单次使用设计 |
| Redis | 分布式锁获取（如监控采集器） | SET NX EX命令实现互斥锁 | 锁超时后可能重复执行，需在业务层做幂等性检查 |

## 6. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 无

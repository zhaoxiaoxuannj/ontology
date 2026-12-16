---
capability_id: ontology-builder
data_stores: sqlite, redis
key_table_count: 2
last_updated: 2026-12-15
---

# 数据画像：本体自动构建器

## 1. 数据存储概览

| 存储 | 类型 | 用途 | 是否有缓存层 |
|------|------|------|-------------|
| ontology.db | SQLite 3 | 本体构建会话、业务文档元数据的持久存储 | — |
| localhost:6379 | Redis 6.2 | 〔未知〕可能用于分布式锁或会话缓存，需人工确认具体用途 | — |

## 2. 核心表/结构清单

| 表名 | 所属 Schema | 用途一句话 | 预估行量级 |
|------|-----------|-----------|-----------|
| builder_document_sessions | main | 文档构建会话状态表，存储上传的文件列表、LLM 对话历史、当前本体状态和映射回执 | 10^2-10^3 |
| business_documents | main | 业务文档库表，存储文档元数据（名称、类型、路径、解析文本、摘要、领域标签） | 10^2-10^4 |

> 表来源：backend/app/models/builder_document_session.py、backend/app/models/business_document.py

## 3. 关键字段语义

### builder_document_sessions

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 会话 ID，主键 | UUID 格式，如 "doc_sess_abc123" |
| user_id | String(36) | 用户 ID，索引 | 关联到 users 表，可为空 |
| payload | JSON | 会话负载数据 | 包含 id、files（文件列表）、history（对话历史数组）、current_ontology（当前本体状态）、mapping_receipt（映射回执）等字段 |
| created_at | DateTime | 创建时间 | 默认当前 UTC 时间 |
| updated_at | DateTime | 更新时间 | 默认当前 UTC 时间，更新时自动刷新 |

### business_documents

| 字段 | 类型 | 含义 | 值域/备注 |
|------|------|------|----------|
| id | String(36) | 文档 ID，主键 | UUID 格式，由 gen_uuid() 生成 |
| name | String(200) | 文档名称 | 不能为空，最大 200 字符 |
| file_type | String(20) | 文件类型 | 如 "pdf"、"docx"、"xlsx"，默认空字符串 |
| file_path | String(500) | 文件存储路径 | 可为空，最大 500 字符 |
| parsed_text | Text | 解析后的纯文本内容 | 可为空，存储从文档提取的文本 |
| summary | Text | 文档摘要 | 可为空，LLM 生成的摘要 |
| domain_tags | JSON | 领域标签列表 | 可为空，如 ["客户管理", "订单处理"] |
| size_bytes | Integer | 文件大小（字节） | 默认 0 |
| uploaded_by | String(36) | 上传者用户 ID | 可为空 |
| uploaded_at | DateTime | 上传时间 | 默认当前 UTC 时间 |

## 4. 表间关系

| 源表.字段 | → 目标表.字段 | 关系 | 级联策略 |
|-----------|-------------|------|---------|
| builder_document_sessions.user_id | users.id | N:1 | 无外键约束（从列名推断），删除用户时需手动清理会话 |
| business_documents.uploaded_by | users.id | N:1 | 无外键约束（从列名推断），删除用户时需手动清理文档 |

> 关系来源：从列名推断

## 5. 并发&一致性

| 表/资源 | 并发场景 | 锁策略 | 风险提示 |
|---------|---------|--------|---------|
| builder_document_sessions | 多用户同时上传文档并创建会话 | SQLAlchemy 事务隔离（SQLite 默认 SERIALIZABLE），通过 session_id 唯一性保证 | 高并发下可能出现会话 ID 冲突，需前端保证 ID 唯一性 |
| business_documents | 多用户上传同名文档 | 无唯一约束，允许同名文档存在 | 可能导致文档混淆，建议按用户+时间戳命名 |
| builder finalize 流程 | 多个用户同时发布本体草稿到同一本体 | SQLAlchemy 事务 + IntegrityError 捕获，检测到并发冲突时返回 409 | 高并发下可能多次失败，需前端实现重试机制 |

## 6. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 〔未知〕第 1 节"Redis 用途"：config.py 中配置了 REDIS_URL，但代码中未明确看到 Redis 在本 capability 中的具体使用场景（可能是分布式锁、会话缓存或其他用途），需人工确认
- 本项目使用 SQLite 而非 MySQL，因此没有传统的 SQL schema 文件（.sql），所有表结构通过 SQLAlchemy ORM 模型定义并在启动时通过 Base.metadata.create_all() 自动创建
- 未发现显式的 FOREIGN KEY 约束定义，表间关系通过应用层逻辑维护，需在数据库层面添加外键约束以增强数据完整性

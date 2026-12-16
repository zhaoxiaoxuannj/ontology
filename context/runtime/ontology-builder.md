---
capability_id: ontology-builder
log_output: console
monitor_port: 8001
last_updated: 2026-12-15
---

# 运行画像：本体自动构建器

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout（容器标准输出） | FastAPI 应用日志，包含业务逻辑、LLM 调用、异常堆栈 | 由 k8s logrotate 或容器运行时管理 |

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| session_id | 构建会话 ID | doc_sess_abc123 |
| file_name | 正在处理的文档名 | 业务流程.docx |
| user_id | 操作用户 ID | user_123456 |
| phase | 水合验证阶段 | ingest/instantiate/match/strategy |

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO | 接口调用、文件解析开始/完成、LLM 抽取事件、水合验证阶段进度 |
| WARN | 文档解析失败但继续处理其他文件、LLM 返回格式需容错处理、资产不存在但继续处理其他资产 |
| ERROR | LLM 调用失败、数据库事务回滚、水合验证连接失败、finalize 发布冲突 |

典型日志示例：
- `logger.error("LLM 调用失败: %s", e)` — builder.py:90
- `logger.exception("extract failed")` — builder.py:206
- `logger.exception("hydrate failed")` — builder.py:742

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| 文档上传后无法解析 | "文档 XXX 无法解析" / "Invalid zip file" | 1.检查文件格式是否为支持的类型（.docx/.pdf/.xlsx/.csv/.md/.txt）<br>2.检查文件大小是否超过存储策略配置的 max_bytes<br>3.查看完整异常堆栈定位解析器错误 | 文件损坏、格式不支持、密码保护的 PDF/DOCX |
| LLM 抽取无结果 | "文档没有生成有效对象事件" / "模型未返回有效的资产推荐 JSON" | 1.检查 LLM 配置（LLM_BASE_URL、LLM_API_KEY、LLM_MODEL）是否正确<br>2.查看 LLM 响应原始内容，确认是否返回了有效 JSON<br>3.检查文档内容是否为空或无法识别为业务文档 | LLM API Key 失效、网络超时、文档内容为空或非业务文本 |
| 水合验证连接失败 | "连接 {asset.name} 失败" / "未找到可用数据资产" | 1.检查资产状态是否为 active<br>2.检查连接配置（ConnectionService.test）<br>3.查看资产 schema_snapshot 是否为空 | 数据源连接配置错误、资产未激活、schema 未同步 |
| finalize 发布冲突 | "构建内容发生并发冲突" / HTTP 409 | 1.重新读取当前本体状态<br>2.检查是否有其他用户同时发布到同一本体<br>3.实现前端重试机制 | 多用户并发发布、数据库唯一约束冲突 |
| 映射应用不一致 | "资产与当前映射结果不一致，请重新预览" / "实体不属于目标本体" | 1.确认是否先调用 preview 再调用 apply<br>2.检查 mapping_result 是否与 preview 返回一致<br>3.确认 entity_id 属于指定的 ontology_id | 用户在预览后修改了映射但未重新预览、跨本体操作 |

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| LLM_BASE_URL | https://coding.dashscope.aliyuncs.com/v1 | LLM API 端点，影响所有 AI 辅助功能（抽取、属性补全、关系推断、表推荐） | 修改为错误的 URL 会导致所有 LLM 调用失败 |
| LLM_API_KEY | 〔高风险·需人工补充〕 | LLM API 密钥，必须配置否则无法调用 LLM | 密钥泄露会导致未授权访问，需定期轮换 |
| LLM_MODEL | qwen3.5-plus | LLM 模型名称，影响抽取质量和响应速度 | 切换到不同模型可能导致输出格式变化，需调整 prompt |
| PORT | 8001 | FastAPI 服务监听端口 | 修改后需同步更新前端代理配置和负载均衡器 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 480 | JWT Token 有效期（分钟），影响用户会话时长 | 缩短会频繁要求重新登录，延长增加安全风险 |
| storage_policy.allowed | .owl,.rdf,.ttl,.csv,.xlsx,.xls,.json,.docx,.doc,.pptx,.ppt,.pdf,.txt,.md | 允许上传的文档类型 | 移除某种类型会导致该类型文档无法上传 |
| storage_policy.max_bytes | 〔未知〕从 SystemConfig 读取，默认可能为 50MB | 单文档最大上传大小 | 调大会增加内存消耗和解析时间，调小会限制大文档上传 |
| CODE_SERVER_PORT | 8443 | 内嵌 code-server 编辑器端口，用于 AI 代码生成功能 | 修改后需同步更新前端编辑器 URL 拼接逻辑 |
| WORKSPACE_ROOT | ./workspace | 函数运行时工作空间根目录 | 修改后需确保目录存在且有写权限 |

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| LLM API（DashScope/Qwen） | 90秒（抽取）、30秒（属性/关系建议） | 无降级，直接报错返回 502 | 所有 AI 辅助功能不可用（抽取、属性补全、关系推断、表推荐） |
| SQLite 数据库 | 无显式配置，使用 SQLAlchemy 默认 | 无降级，直接报错 | 全站不可用，无法读写会话、文档、本体数据 |
| Redis | 〔未知〕未在本 capability 中直接使用 | 无降级 | 可能影响分布式锁或会话缓存（需人工确认具体用途） |
| MinIO（可选） | 无显式配置 | 捕获异常并返回 warning，不影响主流程 | 无法列出未注册的 MinIO 文档，但已注册的文档资产仍可用 |
| 数据源连接（MySQL/PostgreSQL等） | 无显式配置，由 ConnectionService 管理 | 水合验证阶段标记为 error，继续处理其他资产 | 单个数据源失败不影响其他数据源验证，但会影响整体验证结果 |

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 〔高风险·需人工补充〕第 3 节"LLM_API_KEY"：LLM API 密钥存储在环境变量或 .env 文件中，需确认密钥轮换策略和访问控制措施
- 〔未知〕第 1 节"日志滚动策略"：项目使用 stdout 输出日志，但未找到 logback.xml 或 logging 配置文件，需确认生产环境的日志收集和管理策略（如 ELK、Loki 等）
- 〔未知〕第 3 节"storage_policy.max_bytes"：存储策略从 SystemConfig 表读取，但未找到默认值配置，需确认实际默认值
- 〔未知〕第 4 节"Redis 超时时间"：config.py 中配置了 REDIS_URL，但本 capability 未直接使用 Redis，需确认是否在底层框架或其他模块中使用
- 排障路径补充：建议添加监控告警，当 LLM 调用失败率超过阈值时自动通知运维人员
- 配置项文档：建议在系统配置界面添加 LLM 配置项的说明文档，指导用户正确配置 API Key 和模型参数

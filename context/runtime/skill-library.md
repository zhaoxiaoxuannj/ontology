---
capability_id: skill-library
log_output: console
monitor_port: 8001
last_updated: 2026-12-15
---

# 运行画像：技能库管理

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout（控制台） | FastAPI 应用标准输出，包含启动日志、业务日志和错误堆栈 | 由容器或进程管理器管理 |

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| timestamp | 日志时间戳 | 2026-12-15 14:03:46,123 |
| level | 日志级别 | INFO/WARNING/ERROR |
| module | 模块名称 | app.services.skill_service |
| message | 日志消息 | 系统配置初始化完成：新增 35 项 |

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO | 服务启动、配置初始化、关键业务流程（如技能创建、发布、测试运行） |
| WARNING | 依赖校验警告、LLM 调用失败但可恢复、非关键功能降级 |
| ERROR | 异常堆栈、数据库操作失败、第三方服务调用失败、技能执行异常 |

**注意**：skill_service.py 中未直接使用 logger，日志主要通过 FastAPI 框架和外部依赖（如 AgentService）输出。

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| 技能创建失败，返回 422 | "关联本体版本不存在" / "能力 xxx 的对象依赖不在技能对象范围内" | 1. 检查本体 ID 是否正确：SELECT * FROM scenario_dicts WHERE id='ont_xxx'。2. 检查版本状态：SELECT status FROM ontology_versions WHERE id='ver_xxx'。3. 检查工具所属本体：SELECT ontology_id FROM functions WHERE id='func_xxx' | 本体未发布、版本已归档、工具不属于指定本体范围 |
| 技能验证通过但测试失败 | "回答缺少预期关键词" / "工具 xxx 执行失败" | 1. 检查测试用例的预期关键词是否合理。2. 检查技能引用的工具是否可用：SELECT status FROM functions WHERE id='func_xxx'。3. 查看 AgentService 执行日志，确认智能体是否正确加载技能 | 提示词模板不清晰、工具执行异常、AgentService 配置问题 |
| 技能发布失败，返回 409 | "请先完成当前草稿及依赖指纹的全部真实测试" / "当前内容已发布，没有需要发布的新变更" | 1. 检查测试记录：SELECT * FROM skill_test_runs WHERE skill_id='skill_xxx' ORDER BY created_at DESC LIMIT 1。2. 检查指纹是否变更：对比当前技能内容与最新版本的 fingerprint | 未运行测试、测试未通过、内容未修改就尝试发布 |
| 并发发布冲突 | "技能已被其他会话发布，请刷新后重试" | 1. 检查最新版本号：SELECT MAX(version) FROM skill_versions WHERE skill_id='skill_xxx'。2. 刷新页面后重新获取技能详情 | 多个用户同时发布同一技能，数据库唯一约束触发 |
| 技能删除失败，返回 409 | "技能仍被智能体引用，请先移除引用或归档" | 1. 查询引用关系：GET /api/v1/skills/{skill_id}/references。2. 检查哪些智能体绑定了该技能 | 智能体 draft 或 published 绑定中使用了该技能 |
| 技能执行超时 | 前端 timeout: 600000（10 分钟）后报错 | 1. 检查 AgentService.ask() 的超时配置。2. 查看智能体执行日志，确认是否卡在某个工具调用 | LLM 响应慢、工具执行耗时过长、网络延迟 |

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| PORT | 8001 | 后端服务监听端口，前端通过该端口访问 API | 修改后需同步更新前端代理配置和 CORS_ORIGINS |
| DATABASE_URL | sqlite:///./ontology.db | 数据库连接地址，决定数据存储位置 | 改为 MySQL/PostgreSQL 需安装对应驱动并迁移数据 |
| SECRET_KEY | 〔高风险·需人工补充〕必须从 .env 文件读取 | JWT Token 签名密钥，影响认证安全性 | 泄露会导致 Token 伪造，必须保密 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 480 | JWT Token 有效期（8 小时），影响用户登录态保持时间 | 调小会增加登录频率，调大会降低安全性 |
| CORS_ORIGINS | http://localhost:5173 | 允许跨域访问的前端地址，开发环境使用 | 生产环境需改为实际域名，否则前端无法调用 API |
| LLM_BASE_URL | https://coding.dashscope.aliyuncs.com/v1 | LLM API 地址，影响智能体对话和测试执行 | 切换模型提供商需修改 base_url 和 api_key |
| LLM_MODEL | qwen3.5-plus | 默认使用的 LLM 模型，影响回答质量和速度 | 不同模型的 token 成本和响应速度差异较大 |
| CODE_SERVER_PORT | 8443 | 内嵌 code-server 编辑器端口，用于在线编写函数代码 | 修改后需同步更新前端编辑器 URL 拼接逻辑 |
| MONITOR_ENABLED | true | 是否启用监控采集器，影响系统指标收集 | 关闭后无法查看仪表盘统计数据 |

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| SQLite (ontology.db) | 无显式超时，依赖 SQLAlchemy 默认值 | 无降级，直接报错 | 全站不可用，所有 CRUD 操作失败 |
| Redis (localhost:6379) | 〔未知〕可能为默认超时 | 〔未知〕技能模块未直接使用 Redis | 若用于会话缓存则影响登录态，若未使用则无影响 |
| LLM API (DashScope) | 〔未知〕由 LLMResolver 内部控制 | 捕获异常后返回错误信息 | 技能测试和执行失败，智能体无法回答问题 |
| AgentService | 前端设置 600000ms（10 分钟） | 超时后返回错误，测试标记为 failed | 技能测试无法完成，无法发布新版本 |
| UnifiedSandbox | 〔未知〕由 function_runtime 模块控制 | 代码验证失败时抛出异常 | 生成型技能无法执行，内置技能不受影响 |

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- 〔高风险·需人工补充〕§3 SECRET_KEY：config.py 第 15 行定义了 SECRET_KEY，但未展示默认值，必须从 .env 文件读取。需确认：1）密钥长度和复杂度要求；2）是否支持轮换机制；3）生产环境的密钥管理策略。
- 〔未知〕§1 日志格式和结构化：main.py 仅导入了 logging 模块，但未配置具体的日志格式（如 JSON 格式、traceId 等）。需确认是否有统一的日志中间件或切面。
- 〔未知〕§2 技能执行超时的具体限制：前端设置了 10 分钟超时，但后端 AgentService.ask() 是否有内置超时机制不明确。需查看 agent/orchestrator.py 的实现。
- 〔未知〕§4 Redis 的实际用途和超时配置：config.py 定义了 REDIS_URL，但技能模块代码中未直接使用。需确认 Redis 在平台中的整体作用（会话缓存、分布式锁、消息队列等）。
- 〔未知〕§4 LLM API 的超时和重试策略：llm_resolver.py 中可能有超时配置，但未在技能模块中明确展示。需确认 LLM 调用失败时的重试次数和退避策略。
- 〔未知〕§4 UnifiedSandbox 的执行限制：sandbox.py 封装了沙箱环境，但未展示具体的超时时间、内存限制、允许的导入模块列表等安全策略。需查看 function_runtime/sandbox.py 的实现。
- 〔高风险·需人工补充〕§3 生产环境部署配置：当前配置适用于开发环境（SQLite、localhost），生产环境需确认：1）数据库类型和连接池配置；2）HTTPS 证书配置；3）负载均衡和健康检查策略；4）日志收集和告警机制。

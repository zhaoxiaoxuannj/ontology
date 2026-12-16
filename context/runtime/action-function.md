---
capability_id: action-function
log_output: console
monitor_port: 8001
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 logback/Spring/application.yml 示例为主示例；非 Java 项目请替换为等价物（如 Python logging、Go 配置、Node config/.env）。 -->

# 运行画像：Action & Function 执行引擎

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout (console) | FastAPI 应用标准输出，包含业务日志、错误堆栈和审计信息 | 由容器运行时或进程管理器管理（如 systemd/k8s logrotate） |

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| logger name | 日志记录器名称，标识日志来源模块 | app.services.function_executor |
| level | 日志级别 | WARNING |
| message | 日志消息内容 | Function 计算总价 execution failed: 缺少必填参数：price |
| exc_info | 异常堆栈信息（ERROR 级别时） | Traceback (most recent call last)... |

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO | Action/Function 创建、更新、删除操作，执行开始和结束，审计日志写入 |
| WARNING | Function 执行失败但可恢复，参数验证失败，幂等键冲突，源码语法错误 |
| ERROR | Action 执行器异常（SQL 执行失败、SSH 连接失败），数据库提交失败导致 unknown 状态，未捕获的异常堆栈 |

典型日志示例：
- `WARNING - Function 计算总价 execution failed: 缺少必填参数：price`（function_executor.py:114）
- `ERROR - SQL 执行失败: connection refused`（sql_exec.py:50）
- `INFO - 经人工核查确认为成功；原幂等键保留，不会重新执行`（actions.py:386）

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| Action 执行后状态为 unknown | "业务执行后结果记录失败"、"committed_unrecorded" | 1. 检查 audit_logs 表是否有对应记录。2. 查询 action_executions 表的 output.outcome 字段。3. 调用 /reconcile 接口进行人工核查 | 数据库事务在业务执行后提交失败（如磁盘空间不足、数据库连接断开），但外部系统已产生副作用 |
| Function 测试返回缺少必填参数 | "缺少必填参数：xxx" | 1. 检查 Function 的 input_schema 定义。2. 确认 params 中是否包含 required=true 的参数。3. 检查参数名拼写是否一致 | input_schema 中标记了 required=true 但调用时未传入对应参数 |
| 幂等键冲突 | "幂等键已用于不同的行动或参数" | 1. 调用 /executions/by-key 查询已有执行记录。2. 检查 request_hash 是否相同。3. 若参数不同则更换幂等键 | 客户端误用相同幂等键执行不同参数的请求，或服务端 request_hash 计算逻辑有误 |
| custom_script Action 工作区注册失败 | "工作区源码无法登记"、"行动工作区缺少已关联的入口" | 1. 检查工作区 main.py 文件是否存在语法错误。2. 确认文件中是否有 @Function 装饰的函数。3. 检查 callable_name 是否与数据库中一致 | 源码语法错误（如缺少括号）、函数名不匹配、装饰器格式错误 |
| Function callable_name 冲突 | "当前本体中 callable_name 已存在" | 1. 查询 ontology_functions 表确认是否有同名函数。2. 检查 ontology_id 是否相同。3. 修改 callable_name 或删除冲突函数 | 同一本体内创建了多个相同 callable_name 的 Function，违反了唯一性约束 |
| SSH 执行器认证失败 | "SSH 认证失败，请检查用户名/密码/私钥" | 1. 检查 Connection 模型的认证配置。2. 验证私钥文件格式或密码是否正确。3. 测试手动 SSH 连接 | Connection 配置的私钥路径错误、私钥密码错误、远程服务器拒绝认证 |
| SQL 执行器参数缺失 | "命令模板参数缺失: 'xxx'" | 1. 检查 type_config.sql 中的占位符。2. 确认 params 中是否包含对应键。3. 检查占位符格式是否为 $param 或 ${param} | SQL 模板中包含 $param 占位符但运行时 params 中缺少对应键 |
| Function 嵌套调用超时 | "调用链总超时"、"函数嵌套调用循环或超过最大深度" | 1. 检查 ExecContext 的 total_timeout_sec 配置。2. 确认 call_stack 中是否有循环。3. 检查 max_depth 限制（默认 10） | 函数 A 调用 B，B 又调用 A 形成循环；或嵌套层数超过 10 层 |

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| PORT | 8001 | API 服务监听端口 | 修改后需同步更新前端代理配置和负载均衡器 |
| CODE_SERVER_PORT | 8443 | code-server 编辑器监听端口，用于 Action/Function 工作区 | 修改后需同步更新前端拼接编辑器 URL 的逻辑 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 480 | JWT Token 有效期（分钟），影响用户会话时长 | 调小会增加用户重新登录频率，调大会降低安全性 |
| DATABASE_URL | sqlite:///./ontology.db | 数据库连接串，决定使用 SQLite 还是其他数据库 | 切换到 MySQL/PostgreSQL 需迁移数据并调整 SQLAlchemy 配置 |
| REDIS_URL | redis://localhost:6379/0 | Redis 连接串，用于 Function 注册表缓存 | Redis 不可用会导致 Function 注册表降级为纯数据库查询，性能下降 |
| WORKSPACE_ROOT | backend/../workspace | Action/Function 工作区根目录，存储 Python 源码文件 | 修改后需迁移现有工作区文件，否则无法找到已有源码 |
| CREDENTIAL_ENCRYPTION_KEY | 〔高风险·需人工补充〕 | Connection 凭证加密密钥，用于加密 SSH 私钥和密码 | 丢失此密钥将无法解密已有 Connection 的敏感信息 |

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| SQLite (ontology.db) | 无显式超时，依赖 SQLAlchemy 默认值 | 无降级，直接报错 | Action/Function 定义和执行记录无法读写，全站不可用 |
| Redis (localhost:6379) | 无显式超时，依赖 redis-py 默认值 | Function 注册表跳过缓存，直读数据库 | Function 查找性能下降约 2-5 倍，但不影响功能正确性 |
| 外部数据源（通过 connection_id） | 30000ms（SQL 执行器硬编码） | 无降级，返回执行失败 | Action 执行失败，返回错误消息给客户端 |
| SSH 远程服务器 | timeout_seconds（type_config 配置，默认无限制） | 无降级，返回认证失败或连接超时 | SSH Action 执行失败，需检查 Connection 配置和网络连通性 |
| LLM API (LLM_BASE_URL) | 无显式超时，依赖 httpx 默认值 | 无降级，AI 相关功能不可用 | AI Builder、Copilot 等功能不可用，但不影响 Action/Function 核心执行 |

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置（如排障路径、配置项文档、告警策略），供 CP6 人工校验。

- 〔高风险·需人工补充〕CREDENTIAL_ENCRYPTION_KEY 配置项：第 3 节提到用于加密 Connection 凭证，但具体的加密算法（如 AES-256-GCM）、密钥轮换策略需要从 app/services/data_plane/credential_vault.py 进一步确认
- 〔未知〕日志的具体格式配置：代码中使用 logging.getLogger() 但未看到详细的 formatter 配置（如是否包含 timestamp、thread ID 等），需检查是否有独立的 logging 配置文件
- 〔未知〕监控指标暴露方式：虽然 monitor_port 为 8001，但未看到 Prometheus metrics 端点或其他监控集成代码，需确认是否有 /metrics 端点
- 〔未知〕告警策略配置：当 Action 执行失败率超过阈值或 Function 执行耗时过长时，是否有自动告警机制，需检查监控系统配置

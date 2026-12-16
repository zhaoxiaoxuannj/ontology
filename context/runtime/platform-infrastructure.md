---
capability_id: platform-infrastructure
log_output: console
monitor_port: 8001
last_updated: 2026-12-15
---

# 运行画像：平台共享基础设施

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout (console) | FastAPI应用的标准输出，包含启动日志、请求日志、异常堆栈 | 由容器或进程管理器管理（如systemd、k8s） |

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| timestamp | 日志时间戳，ISO 8601格式 | 2024-12-15T14:30:00.123 |
| level | 日志级别 | INFO、WARNING、ERROR |
| message | 日志消息内容 | "系统配置初始化完成：新增 28 项" |
| module | 模块名称 | app.main、app.services.monitor.collector |

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO | 服务启动完成、组件初始化成功、配置加载、定时任务执行 | 
| WARNING | 配置缺失但使用默认值、非关键功能降级、资源使用接近阈值 |
| ERROR | 组件初始化失败、数据库连接异常、第三方服务调用失败、未捕获的异常 |

典型日志示例：
- INFO: "系统配置初始化完成：新增 28 项"
- INFO: "Data Plane 事件 handler 已注册"
- INFO: "监控采集器已启动"
- INFO: "Function Runtime 初始化完成，workspace=/path/to/workspace"
- ERROR: "Function Runtime 初始化失败"（会导致服务启动中止）

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| 服务启动失败 | "缺少必要的环境变量: SECRET_KEY" | 1.检查.env文件是否存在。2.确认SECRET_KEY已配置且不为空 | .env文件缺失或未配置SECRET_KEY |
| 用户无法登录 | "用户名或密码错误"（401响应） | 1.确认用户名拼写正确。2.检查账号是否被禁用（is_active=false）。3.查看数据库user表确认password_hash存在 | 密码错误、账号被禁用、初始管理员未创建 |
| Token频繁失效 | 前端自动刷新token或重定向到登录页 | 1.检查auth.session_timeout配置值。2.确认用户token_version未被意外递增。3.查看是否有管理员执行了logout操作 | session_timeout设置过短、管理员批量登出、用户角色被修改 |
| SSO登录失败 | "SSO 未启用"或"OIDC state 校验失败" | 1.检查auth.sso_enabled配置是否为true。2.确认issuer_url、client_id、redirect_uri已正确配置。3.检查浏览器Cookie是否正常传递 | SSO配置不完整、HTTPS证书问题、Cookie被浏览器拦截 |
| 配置保存失败 | "配置字段不属于当前分组"或"系统名称必须为1到100个字符" | 1.确认提交的group参数与items中的key前缀匹配。2.检查输入值是否符合验证规则 | 前端传参错误、输入值超出范围 |
| AI模型测试失败 | "连接失败: HTTP 401"或"请先填写 API Key" | 1.确认api_key已正确配置且未脱敏。2.检查base_url是否正确。3.确认model_id有效 | API Key错误或过期、网络不通、模型ID不存在 |
| Function Runtime初始化失败 | "Function Runtime 初始化失败" | 1.检查WORKSPACE_ROOT目录权限。2.查看Python依赖是否完整。3.确认sandbox环境可正常创建 | 目录权限不足、依赖包缺失、沙箱环境问题 |
| 监控采集器启动失败 | "监控采集器初始化失败" | 1.检查MONITOR_ENABLED配置。2.确认Redis连接正常。3.查看collector.py中的具体异常信息 | Redis不可用、端口冲突、权限不足 |

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| SECRET_KEY | 无默认值，必须配置 | JWT签名密钥，所有Token验证依赖此值 | 修改后所有现有Token立即失效，需用户重新登录 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 480（8小时） | Access Token有效期，影响用户会话时长 | 调短会增加刷新频率，调长会降低安全性 |
| REFRESH_TOKEN_EXPIRE_DAYS | 7 | Refresh Token有效期，决定免登录最长时长 | 调长会增加长期有效Token的暴露风险 |
| auth.session_timeout | 30（分钟） | 系统配置中的会话超时时间，覆盖ACCESS_TOKEN_EXPIRE_MINUTES | 调短会频繁要求重新认证，影响用户体验 |
| auth.password_min_length | 8 | 密码最小长度要求 | 调高会增强安全性但可能影响用户接受度 |
| auth.password_complexity | upper,lower,digit | 密码复杂度要求（大小写字母+数字） | 增加special会要求特殊字符，提升强度 |
| auth.sso_enabled | false | 是否启用SSO单点登录 | 启用前必须完整配置OIDC参数，否则会导致SSO功能不可用 |
| HOST | 0.0.0.0 | FastAPI监听地址 | 改为127.0.0.1会禁止外部访问 |
| PORT | 8001 | FastAPI监听端口 | 修改后需同步更新反向代理配置和前端VITE_API_BASE_URL |
| CORS_ORIGINS | http://localhost:5173 | 允许的跨域源 | 生产环境需改为实际域名，否则前端无法调用API |
| ADMIN_INITIAL_PASSWORD | 无默认值，首次启动必须配置 | 初始管理员账号的密码 | 仅首次启动时生效，后续不会重置已有管理员密码 |
| WORKSPACE_ROOT | ./workspace | Function Runtime的工作空间根目录 | 修改后会影响函数代码的存储位置和沙箱隔离 |
| MONITOR_ENABLED | true | 是否启用监控采集器 | 关闭后会停止资源指标采集，影响仪表盘数据展示 |
| CODE_SERVER_PORT | 8443 | 内嵌code-server的监听端口 | 修改后需同步更新前端编辑器URL拼接逻辑 |

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| SQLite (ontology.db) | 无显式配置，使用SQLite默认行为 | 无降级，直接报错 | 全站不可用，所有读写操作失败 |
| Redis (localhost:6379) | 无显式配置，httpx默认10秒 | 监控采集器启动失败会中止服务启动；其他功能跳过缓存直读数据库 | 监控功能不可用；若用于分布式锁则可能导致重复执行 |
| OIDC身份提供商 | 10秒（metadata读取）、15秒（token交换） | 返回502错误，提示"无法读取身份源配置"或"身份源令牌验证失败" | SSO登录不可用，但不影响常规用户名密码登录 |
| AI模型API | 10秒（测试连通性） | 返回TestResult(success=False)，不影响其他功能 | AI相关功能（本体构建、智能体对话）无法使用 |
| SMTP邮件服务器 | 由notification.smtp_host配置决定 | 邮件发送失败返回TestResult，不影响其他功能 | 通知功能不可用 |

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 无

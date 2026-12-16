---
capability_id: data-ingestion
log_output: console
monitor_port: 8001
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 logback/Spring/application.yml 示例为主示例；非 Java 项目请替换为等价物（如 Python logging、Go 配置、Node config/.env）。 -->

# 运行画像：数据接入与管理

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout(console)|容器标准输出，JSON格式|由k8s logrotate管理。|

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| connection_id|连接ID|conn-1234567890abcdef|
| asset_id|资产ID|asset-1234567890abcdef|
| rule_id|质量规则ID|rule-1234567890abcdef|

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO|接口调用、任务开始/结束、关键分支。系统配置初始化完成、Data Plane 事件 handler 已注册、监控采集器已启动、Function Runtime 初始化完成。|
| WARN|重试、降级、超时但可恢复。规则评估异常、LLM 兜底失败（继续用启发式结果）、storage.max_upload_mb 必须为正整数。|
| ERROR|异常堆栈、数据不一致、第三方调用失败。connection close failed、vault delete failed for ref、evaluate_rule failed、Data Plane refresh cycle failed、Data Plane 事件 handler 初始化失败、监控采集器初始化失败、Function Runtime 初始化失败。|

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| 连接测试失败|"连接失败: Connection refused"/"Access denied"|1.检查Connection状态 SELECT * FROM connection WHERE id='xxx'。2.检查凭据 vault.fetch(ref) 是否正确解密。3.检查网络连通性 telnet host port|目标数据库服务未启动/防火墙阻止/凭据错误/connector实现异常。|
| 资产注册时Connection不存在|"连接不存在"|1.检查Connection是否存在 SELECT * FROM connection WHERE id='xxx'。2.检查connection_id参数是否正确|用户传入了错误的connection_id或连接已被删除。|
| 删除有资产引用的连接|"连接被 N 个资产引用，无法删除"|1.查询关联资产 SELECT * FROM asset WHERE connection_id='xxx'。2.先删除或迁移资产再删连接|未使用cascade=true参数或未先清理依赖资产。|
| 质量规则评估异常|"rule xxx 评估异常: xxx"/"max_updated_at 无法解析"|1.检查规则配置 SELECT * FROM quality_rule WHERE id='xxx'。2.检查探针SQL是否可执行。3.检查资产schema_snapshot中是否有指定列|列名错误/数据类型不匹配/SQL语法错误/资产元数据未同步。|
| ObjectBinding重复创建|"已存在同 (object_type_id, asset_id, role) 的 binding"|1.查询现有绑定 SELECT * FROM object_binding WHERE object_type_id='xxx' AND asset_id='xxx' AND role='xxx'。2.改用更新接口而非创建|未检查是否存在相同三元组的绑定记录。|
| 文档接入文件类型不允许|"本地文档不存在或文件类型不允许，请使用文档上传入口"|1.检查storage_policy配置。2.检查文件扩展名是否在allowed_types中|文件类型不在白名单内或文件路径超出允许范围。|

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| HOST|0.0.0.0|服务监听地址|修改为特定IP会限制访问来源。|
| PORT|8001|服务端口|修改后前端和客户端需同步更新API地址。|
| DATABASE_URL|sqlite:///./ontology.db|数据库连接串|修改为其他数据库需确保驱动已安装且schema兼容。|
| REDIS_URL|redis://localhost:6379/0|Redis连接地址|用于缓存和事件总线，不可用会导致部分功能降级。|
| CREDENTIAL_ENCRYPTION_KEY|〔未知〕|凭据加密密钥|生产环境必须配置强密钥，否则凭据安全性不足。〔高风险·需人工补充〕|
| MONITOR_ENABLED|true|是否启用监控采集|关闭后无法收集系统指标和告警。|
| DATA_PLANE_REFRESH_ENABLED|true|是否启用数据平面刷新|关闭后资产元数据不会自动同步，可能导致schema漂移检测失效。|
| WORKSPACE_ROOT|./workspace|函数运行时工作空间根目录|修改后会影响自定义函数的加载和执行。|
| LOCAL_DATA_ROOT|./local-data|本地数据存储根目录|修改后会影响本地文档资产的存储位置。|
| OFFICE_CONVERSION_TIMEOUT_SECONDS|45|Office文档转换超时秒数|调小可能导致大文档转换失败，调大会占用更多资源。|

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| MySQL|〔未知〕|无降级，直接报错|数据库连接失败导致所有结构化资产无法访问。|
| PostgreSQL|〔未知〕|无降级，直接报错|数据库连接失败导致所有结构化资产无法访问。|
| Oracle|〔未知〕|无降级，直接报错|数据库连接失败导致所有结构化资产无法访问。|
| SQL Server|〔未知〕|无降级，直接报错|数据库连接失败导致所有结构化资产无法访问。|
| S3/OSS|〔未知〕|无降级，直接报错|对象存储不可用导致文档资产无法读取。|
| Kafka|〔未知〕|无降级，直接报错|消息队列不可用导致MQ类型资产无法消费。|
| HTTP API|〔未知〕|无降级，直接报错|API服务不可用导致API类型资产无法探测。|
| Redis(aiops_cache)|1s|跳过缓存，直读DB|接口RT上升约2x。|
| Neo4j|〔未知〕|跳过图数据库操作|血缘查询和部分高级功能不可用，基础CRUD不受影响。|

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- **CREDENTIAL_ENCRYPTION_KEY**（§3 关键配置）：凭据加密密钥，生产环境必须配置强密钥，否则凭据安全性不足。当前代码中使用base64编码（plain://前缀），是否为真正的加密（如AES）需确认。〔高风险·需人工补充〕
- **MySQL超时时间**（§4 外部依赖健康）：MySQL连接器超时配置未在代码中明确找到，需从connector实现或全局配置确认。〔未知〕
- **PostgreSQL超时时间**（§4 外部依赖健康）：PostgreSQL连接器超时配置未在代码中明确找到。〔未知〕
- **Oracle超时时间**（§4 外部依赖健康）：Oracle连接器超时配置未在代码中明确找到。〔未知〕
- **SQL Server超时时间**（§4 外部依赖健康）：SQL Server连接器超时配置未在代码中明确找到。〔未知〕
- **S3/OSS超时时间**（§4 外部依赖健康）：S3/OSS连接器超时配置未在代码中明确找到。〔未知〕
- **Kafka超时时间**（§4 外部依赖健康）：Kafka连接器超时配置未在代码中明确找到。〔未知〕
- **HTTP API超时时间**（§4 外部依赖健康）：HTTP API连接器超时配置未在代码中明确找到。〔未知〕
- **Neo4j超时时间**（§4 外部依赖健康）：Neo4j连接超时配置未在代码中明确找到。〔未知〕

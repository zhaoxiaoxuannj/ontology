---
capability_id: ontology-modeling
log_output: console
monitor_port: 8001
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 logback/Spring/application.yml 示例为主示例；非 Java 项目请替换为等价物（如 Python logging、Go 配置、Node config/.env）。 -->

# 运行画像：本体建模核心能力

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout(console)|容器标准输出，JSON格式|由k8s logrotate管理|

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| 〔未知〕|全链路追踪ID|a1b2c3d4e5f6|
| 〔未知〕|任务编号|TASK-20260602-000001|
| user_id|操作人|admin|

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO|接口调用、版本发布开始/结束、系统配置初始化完成|
| WARN|数据源不可写、绑定状态异常、历史版本缺少binding_snapshot|
| ERROR|函数源码不可读取、破坏性变更检测失败、监控采集器初始化失败|

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| 版本提交时组件快照冻结失败|"工作区源码不可读取"/"缺少已登记的入口"|1.检查函数source_path对应文件是否存在。2.验证logic_body中是否包含登记的func_name或callable_name|函数文件被删除或移动；函数入口名称拼写错误|
| 实例写入失败|"目标数据源未允许写入"/"必须配置且映射唯一的实例 ID 列"|1.检查ObjectBinding的status是否为active。2.检查Connection的writable属性。3.验证id_column或primary_key配置|数据源连接禁用写入权限；主键映射缺失或多主键冲突|
| 发布版本查询返回空数据|"该历史版本没有数据绑定快照"/"发布版本依赖的数据资产已删除"|1.检查OntologyVersionEntity.binding_snapshot是否为null。2.验证snapshot.asset_id对应的Asset是否存在且status=active|早期版本未包含binding_snapshot；底层数据资产被删除或替换|
| 破坏性变更影响下游Agent|"breaking_changes数组中包含deleted或renamed实体"|1.查询受影响的Agent列表 SELECT id FROM agents WHERE ontology_stale=true。2.检查旧版本与新版本的实体名称差异|实体被删除或重命名导致依赖该实体的Agent失效|
| 共享属性同步更新后前端未刷新|无明确日志特征|1.检查SharedAttribute修改后是否触发事件通知。2.手动刷新浏览器缓存|共享属性修改仅更新数据库，未触发前端缓存失效机制|

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| PORT|8001|API服务监听端口|修改后需同步更新前端代理配置和负载均衡器|
| WORKSPACE_ROOT|./workspace|函数源码存储根目录|修改后可能导致已登记的函数source_path失效|
| MONITOR_ENABLED|True|是否启用监控采集器|关闭后无法收集系统运行指标和性能数据|
| DATA_PLANE_REFRESH_ENABLED|True|是否启用数据平面刷新服务|关闭后实体绑定数据不会自动刷新，可能返回过期数据|
| OFFICE_CONVERSION_TIMEOUT_SECONDS|45|Office文档转换超时时间|调小可能导致大文件转换失败；调大会占用更多资源|

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| SQLite/PostgreSQL(ontology.db)|〔未知〕|无降级，直接报错|全站不可用，所有本体CRUD操作失败|
| Redis(redis://localhost:6379/0)|〔未知〕|无降级，直接报错|会话管理、缓存失效，部分功能降级|
| Neo4J(bolt://localhost:7687)|〔未知〕|跳过初始化，记录警告日志|图谱查询功能不可用，但基础实体CRUD仍可用|
| LLM API(https://coding.dashscope.aliyuncs.com/v1)|〔未知〕|无降级，直接报错|AI辅助建模、代码生成等功能不可用|
| MinIO(对象存储)|〔未知〕|无降级，直接报错|文档资产上传下载失败，OWL/RDF文件无法持久化|

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- **日志字段**：全文未找到MDC.put()或类似的全局上下文注入代码，traceId、taskNo等字段标记为〔未知〕，需确认是否有中间件统一注入
- **数据库超时时间**：config.py中未配置DATABASE_URL的超时参数，所有数据库操作的超时时间标记为〔未知〕，需从实际连接池配置或ORM层确认
- **Redis超时时间**：REDIS_URL未包含timeout参数，标记为〔未知〕，需确认redis客户端库的默认超时配置
- **Neo4J超时时间**：NEO4J_URI未包含超时配置，标记为〔未知〕，需确认neo4j驱动的连接超时设置
- **LLM API超时时间**：LLM_BASE_URL未包含超时配置，标记为〔未知〕，需确认HTTP客户端的默认超时或system_config中的ai.timeout_seconds是否生效
- **MinIO超时时间**：MINIO_ENDPOINT未包含超时配置，标记为〔未知〕，需确认minio客户端的连接超时设置
- **并发发布冲突**：ontology_publish.py中审批发布时使用简单UPDATE语句设置is_active=true，未见显式加锁或乐观锁机制，存在竞态条件风险，标记为〔高风险·需人工补充〕
- **权限控制**：require_platform_access装饰器用于API路由保护，但未明确其内部实现是否基于RBAC或ABAC，涉及权限判断逻辑，标记为〔高风险·需人工补充〕
- **加密密钥**：CREDENTIAL_ENCRYPTION_KEY用于凭证加密，但代码中未见具体加密算法和密钥轮换机制，标记为〔高风险·需人工补充〕

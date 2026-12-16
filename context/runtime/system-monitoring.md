---
capability_id: system-monitoring
log_output: console
monitor_port: 〔未知〕
last_updated: 2026-12-15
---

# 运行画像：系统监控与仪表盘

## 1. 日志

### 关键日志位置

| 日志文件/来源 | 内容 | 滚动策略 |
|-------------|------|---------|
| stdout(console) | FastAPI应用标准输出，包含INFO/WARN/ERROR级别日志 | 由容器或进程管理器管理 |

### 关键日志字段

| 字段 | 含义 | 示例 |
|------|------|------|
| service_name | 被监控的服务名称 | backend-api、database、neo4j |
| status | 服务健康状态 | healthy、warning、unhealthy |
| response_ms | 响应时间（毫秒） | 12.5、null |
| alert_level | 告警级别 | critical、warning、info |
| caller_module | LLM调用模块 | agent、copilot、builder |

### 日志级别约定

| 级别 | 使用场景 |
|------|---------|
| INFO | 指标采集成功、WebSocket连接建立、配置保存成功 |
| WARN | 本体分层统计失败降级、服务响应超时但未完全不可用 |
| ERROR | 指标采集异常（psutil调用失败）、WebSocket连接断开、告警创建失败 |

## 2. 常见问题排障

| 症状 | 关键词/日志特征 | 排查路径 | 常见原因 |
|------|---------------|---------|---------|
| 服务状态显示unhealthy但实际正常 | "unhealthy"、"response_ms=null" | 1.检查collector.py中对应服务的探测函数（_check_http/_check_db等）。2.查看服务URL配置是否正确。3.测试网络连通性 | 服务地址配置错误、防火墙阻止、服务未启动 |
| WebSocket连接频繁断开 | "WebSocketDisconnect"、"登录会话已失效" | 1.检查JWT Token是否过期。2.确认用户是否有audit:read权限。3.查看token_version是否匹配 | Token过期、权限不足、token_version不匹配导致认证失败 |
| 告警重复创建 | 同一服务短时间内出现多条相同级别告警 | 1.检查collector.py的check_alerts去重逻辑。2.查询t_alert表确认resolved字段状态。3.验证get_alerts(resolved=False)查询是否正常 | 去重查询与创建非原子操作、数据库事务隔离级别问题 |
| LLM统计数据为空 | total_24h=0、by_module为空 | 1.确认其他模块是否调用了save_llm_call。2.检查t_llm_call_record表是否有数据。3.验证created_at时间范围是否正确 | 其他模块未集成LLM调用记录、时区不一致导致24小时范围计算错误 |
| 资源指标采集失败 | psutil调用异常、shutil.disk_usage失败 | 1.检查psutil库是否正确安装。2.确认运行环境权限。3.查看collector.py异常捕获日志 | psutil版本不兼容、容器环境权限受限、磁盘挂载点不存在 |
| 仪表盘配置无法保存 | PUT /dashboard/config返回错误 | 1.检查请求体格式是否符合ConfigBody schema。2.确认数据库中DashboardConfig表是否存在。3.查看SQLAlchemy会话提交是否成功 | 请求体JSON格式错误、数据库表未迁移、事务回滚 |

## 3. 关键配置

| 配置项 | 默认值 | 业务影响 | 变更风险 |
|--------|--------|---------|---------|
| 指标采集间隔 | 30秒（硬编码在collector.py） | 影响服务状态检测的实时性和数据库写入频率 | 调小会增加数据库压力和CPU开销，调大会降低监控灵敏度 |
| 告警检查间隔 | 30秒（硬编码在collector.py） | 影响告警创建的及时性 | 调小可能增加重复告警风险，调大会延迟告警通知 |
| 历史指标保留天数 | 7天（cleanup_old_metrics参数） | 影响t_service_metric表的数据量和查询性能 | 调大会增加存储成本，调小会丢失历史趋势数据 |
| 历史告警保留天数 | 30天（cleanup_old_alerts参数） | 影响t_alert表的数据量 | 调大会增加存储成本，调小会影响审计追溯能力 |
| WebSocket心跳间隔 | 30秒（ws_manager.py） | 影响连接保活和网络资源占用 | 调小会增加网络流量，调大会导致连接过早超时断开 |
| 前端告警缓存上限 | 50条（useMonitorWS.ts） | 影响前端内存占用和告警展示数量 | 调大会增加内存消耗，调小会丢失近期告警记录 |
| 仪表盘默认刷新间隔 | 30秒（dashboard.py） | 影响前端HTTP请求频率和服务器负载 | 调小会增加API调用压力，调大会降低数据实时性 |

## 4. 外部依赖健康

| 依赖服务 | 超时时间 | 降级策略 | 故障影响 |
|---------|---------|---------|---------|
| MySQL(ontology_db) | 〔未知〕 | 无降级，直接报错 | 监控指标无法持久化，告警记录丢失，全站监控功能不可用 |
| Redis(ontology_cache) | 〔未知〕 | 跳过缓存，直读数据库 | 仪表盘配置读取RT上升，分布式锁失效可能导致并发冲突 |
| Neo4j | 3秒（collector.py _check_neo4j） | 标记为unhealthy并创建告警 | 图数据库健康状态误报，但不影响其他服务监控 |
| MinIO | 〔未知〕 | 标记为unhealthy并创建告警 | 对象存储健康状态误报，但不影响其他服务监控 |
| PostgreSQL/MySQL(database) | 3秒（collector.py _check_db） | 标记为unhealthy并创建告警 | 主数据库健康状态误报，触发critical告警 |
| LLM Gateway | 〔未知〕 | 标记为unhealthy并创建告警 | 大模型网关健康状态误报，但不影响LLM调用统计记录 |

## 5. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限）标记对应的条目及其位置，供 CP6 人工校验。

- 〔未知〕第1节"关键日志位置"：FastAPI应用的日志配置文件（logback.xml或logging配置）位置和内容，需从项目配置目录确认
- 〔未知〕第1节"monitor_port"：FastAPI应用监听的端口号，需从application.yml或启动脚本确认
- 〔未知〕第4节"外部依赖健康"：各外部依赖服务的具体超时时间配置，需从collector.py或配置文件确认（部分已在代码中硬编码为3秒）
- 〔高风险·需人工补充〕第2节"WebSocket连接频繁断开"：JWT Token的有效期、刷新机制和权限校验细节，需从core/security.py确认
- 〔高风险·需人工补充〕第5节"并发&一致性"：告警去重逻辑在极端并发场景下的安全性，需确认是否需要数据库唯一索引或SELECT FOR UPDATE锁定
- 〔未知〕第3节"关键配置"：指标采集间隔、告警检查间隔等硬编码参数是否应改为可配置项，需从架构设计文档确认

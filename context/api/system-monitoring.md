---
capability_id: system-monitoring
capability_name: 系统监控与仪表盘
api_type: rest
endpoint_count: 18
last_updated: 2026-12-15
---

# 接口画像：系统监控与仪表盘

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/api/v1/monitor/resources | REST | GET | 获取主机资源指标（CPU、内存、磁盘） |
| http://ip:port/api/v1/monitor/services | REST | GET | 获取外部依赖服务健康状态列表 |
| http://ip:port/api/v1/monitor/response-history | REST | GET | 获取服务响应时间历史数据 |
| http://ip:port/api/v1/monitor/alerts | REST | GET | 分页查询告警记录列表 |
| http://ip:port/api/v1/monitor/alerts/{alert_id}/resolve | REST | POST | 解析指定告警记录 |
| http://ip:port/api/v1/monitor/llm-stats | REST | GET | 获取大模型调用24小时聚合统计 |
| http://ip:port/api/v1/monitor/ontology-stats | REST | GET | 获取本体实体统计信息 |
| http://ip:port/api/v1/monitor/agent-activity | REST | GET | 获取智能体活跃度统计 |
| http://ip:port/api/v1/monitor/platform-stats | REST | GET | 获取平台数据统计（数据源、规则数） |
| http://ip:port/api/v1/monitor/overview | REST | GET | 获取仪表盘概览全量数据 |
| http://ip:port/api/v1/monitor/system-info | REST | GET | 获取系统环境信息 |
| ws://ip:port/api/v1/monitor/ws | WebSocket | - | 建立实时监控WebSocket连接接收告警推送 |
| http://ip:port/api/v1/dashboard/config | REST | GET | 获取仪表盘配置（卡片布局、刷新间隔） |
| http://ip:port/api/v1/dashboard/config | REST | PUT | 保存仪表盘自定义配置 |
| http://ip:port/api/v1/dashboard/stats | REST | GET | 获取仪表盘统计数据（实体、关系、动作等） |
| http://ip:port/api/v1/governance/audit-logs | REST | GET | 分页查询审计日志列表 |
| http://ip:port/api/v1/governance/audit-logs/actions | REST | GET | 获取所有审计操作类型枚举值 |
| http://ip:port/api/v1/osdk/generate | REST | POST | 根据本体版本生成TypeScript或Python SDK代码 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json
- **认证方式**：〔高风险·需人工补充〕Bearer JWT（请求头 Authorization: Bearer <token>），Token有效期和刷新机制待确认
- **返回值包装**：无统一包装，直接返回业务对象或Pydantic Schema
- **日期格式**：ISO 8601格式（如 2026-12-15T10:30:00）
- **示例地址格式**：http://ip:port/api/v1/<接口路径>

## 3. 接口详述

### 3.1 GET http://ip:port/api/v1/monitor/resources — 获取主机资源指标

#### 3.1.1 接口用途

获取当前主机的CPU使用率、内存使用率和磁盘使用率指标。调用前无需前置条件。调用后返回实时采集的资源指标数据，用于前端资源仪表盘展示。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.1.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.1.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| cpu_percent | CPU使用率百分比 | float |
| memory_percent | 内存使用率百分比 | float |
| memory_used_gb | 已用内存容量（GB） | float |
| memory_total_gb | 总内存容量（GB） | float |
| disk_percent | 磁盘使用率百分比 | float |
| disk_used_gb | 已用磁盘容量（GB） | float |
| disk_total_gb | 总磁盘容量（GB） | float |

#### 3.1.5 出参示例

**正确**
响应体：
```json
{
    "cpu_percent": 45.2,
    "memory_percent": 62.8,
    "memory_used_gb": 10.12,
    "memory_total_gb": 16.0,
    "disk_percent": 38.5,
    "disk_used_gb": 192.5,
    "disk_total_gb": 500.0
}
```

---

### 3.2 GET http://ip:port/api/v1/monitor/services — 获取服务健康状态

#### 3.2.1 接口用途

获取六类外部依赖服务（后端API、数据库、Neo4j、大模型网关、MinIO、Redis）的最新健康状态。调用前无需前置条件。调用后返回各服务的名称、状态和响应时间。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.2.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.2.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| [].name | 服务名称（如 backend-api、database、neo4j等） | string |
| [].status | 服务状态：healthy=健康、warning=警告、unhealthy=不可用 | string |
| [].response_ms | 响应时间（毫秒），服务不可用时为null | float/null |

#### 3.2.5 出参示例

**正确**
响应体：
```json
[
    {
        "name": "backend-api",
        "status": "healthy",
        "response_ms": 12.5
    },
    {
        "name": "database",
        "status": "healthy",
        "response_ms": 8.3
    },
    {
        "name": "neo4j",
        "status": "unhealthy",
        "response_ms": null
    }
]
```

---

### 3.3 GET http://ip:port/api/v1/monitor/response-history — 获取响应时间历史

#### 3.3.1 接口用途

获取指定时间范围内各服务的响应时间历史数据，用于绘制响应时间趋势图。调用前需确定查询时间范围（默认近1小时）。调用后返回按时间升序排列的历史指标点列表。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| hours | int | 否 | query | 查询距现在多少小时的数据，默认1，可选值1/6/24或自定义 |
| service | string | 否 | query | 指定服务名称过滤，不传则返回所有服务 |

#### 3.3.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求，参数通过URL传递）

#### 3.3.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| [].service_name | 服务名称 | string |
| [].response_ms | 响应时间（毫秒），可能为null | float/null |
| [].status | 服务状态：healthy/warning/unhealthy | string |
| [].collected_at | 采集时间（ISO 8601格式） | string |

#### 3.3.5 出参示例

**正确**
响应体：
```json
[
    {
        "service_name": "backend-api",
        "response_ms": 15.2,
        "status": "healthy",
        "collected_at": "2026-12-15T09:00:00"
    },
    {
        "service_name": "backend-api",
        "response_ms": 18.7,
        "status": "healthy",
        "collected_at": "2026-12-15T09:30:00"
    },
    {
        "service_name": "database",
        "response_ms": null,
        "status": "unhealthy",
        "collected_at": "2026-12-15T10:00:00"
    }
]
```

---

### 3.4 GET http://ip:port/api/v1/monitor/alerts — 查询告警列表

#### 3.4.1 接口用途

分页查询告警记录列表，支持按解决状态和级别过滤。调用前无需前置条件。调用后返回按创建时间降序排列的告警列表。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| limit | int | 否 | query | 返回条数限制，默认20 |
| resolved | boolean | 否 | query | 是否已解决过滤，不传则返回全部 |
| level | string | 否 | query | 告警级别过滤：critical/warning/info |

#### 3.4.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.4.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| [].id | 告警ID | int |
| [].level | 告警级别：critical=严重、warning=警告、info=提示 | string |
| [].service_name | 触发告警的服务名称 | string |
| [].message | 告警消息描述 | string |
| [].resolved | 是否已解决 | boolean |
| [].created_at | 创建时间（ISO 8601格式） | string |
| [].resolved_at | 解决时间（ISO 8601格式），未解决时为null | string/null |

#### 3.4.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": 1,
        "level": "critical",
        "service_name": "neo4j",
        "message": "Neo4j服务不可达",
        "resolved": false,
        "created_at": "2026-12-15T10:00:00",
        "resolved_at": null
    },
    {
        "id": 2,
        "level": "warning",
        "service_name": "database",
        "message": "数据库响应超时，耗时3500ms",
        "resolved": true,
        "created_at": "2026-12-15T09:30:00",
        "resolved_at": "2026-12-15T09:45:00"
    }
]
```

---

### 3.5 POST http://ip:port/api/v1/monitor/alerts/{alert_id}/resolve — 解析告警

#### 3.5.1 接口用途

将指定告警标记为已解决状态。调用前需确保告警ID存在且未解决。调用后更新告警的resolved字段为true并记录解决时间。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| alert_id | int | 是 | path | 告警ID，从URL路径中获取 |

#### 3.5.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（POST请求但无body，参数在URL路径中）

#### 3.5.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 告警ID | int |
| level | 告警级别 | string |
| service_name | 服务名称 | string |
| message | 告警消息 | string |
| resolved | 是否已解决（此时应为true） | boolean |
| created_at | 创建时间 | string |
| resolved_at | 解决时间（此时应有值） | string |

#### 3.5.5 出参示例

**正确**
响应体：
```json
{
    "id": 1,
    "level": "critical",
    "service_name": "neo4j",
    "message": "Neo4j服务不可达",
    "resolved": true,
    "created_at": "2026-12-15T10:00:00",
    "resolved_at": "2026-12-15T10:30:00"
}
```

**错误**
响应体：
```json
{
    "detail": "Alert not found"
}
```

---

### 3.6 GET http://ip:port/api/v1/monitor/llm-stats — 获取LLM调用统计

#### 3.6.1 接口用途

获取过去24小时内大模型调用的聚合统计数据，包括总调用次数、成功率、按模块分组的详细统计。调用前无需前置条件。调用后返回LLMStatsResponse对象。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.6.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.6.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| total_24h | 24小时内总调用次数 | int |
| success_count | 成功调用次数 | int |
| failed_count | 失败调用次数 | int |
| success_rate | 成功率百分比 | float/null |
| by_module | 按调用模块分组的详细统计 | object |
| by_module.{module}.count | 该模块调用次数 | int |
| by_module.{module}.success_count | 该模块成功次数 | int |
| by_module.{module}.failed_count | 该模块失败次数 | int |
| by_module.{module}.success_rate | 该模块成功率 | float |
| by_module.{module}.total_prompt_tokens | 该模块总prompt token数 | int |
| by_module.{module}.total_completion_tokens | 该模块总completion token数 | int |
| by_module.{module}.avg_latency_ms | 该模块平均延迟（毫秒） | float |

#### 3.6.5 出参示例

**正确**
响应体：
```json
{
    "total_24h": 150,
    "success_count": 142,
    "failed_count": 8,
    "success_rate": 94.7,
    "by_module": {
        "agent": {
            "count": 100,
            "success_count": 95,
            "failed_count": 5,
            "success_rate": 95.0,
            "total_prompt_tokens": 50000,
            "total_completion_tokens": 30000,
            "avg_latency_ms": 1200.5
        },
        "copilot": {
            "count": 50,
            "success_count": 47,
            "failed_count": 3,
            "success_rate": 94.0,
            "total_prompt_tokens": 25000,
            "total_completion_tokens": 15000,
            "avg_latency_ms": 800.3
        }
    }
}
```

---

### 3.7 GET http://ip:port/api/v1/monitor/ontology-stats — 获取本体统计

#### 3.7.1 接口用途

获取本体实体的总数和按分层（核心、领域、场景）分组的统计信息。调用前无需前置条件。调用后返回OntologyStatsResponse对象。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.7.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.7.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| total_entities | 本体实体总数 | int |
| by_type | 按分层分组的统计 | object |
| by_type.核心 | 核心层实体数量 | int |
| by_type.领域 | 领域层实体数量 | int |
| by_type.场景 | 场景层实体数量 | int |

#### 3.7.5 出参示例

**正确**
响应体：
```json
{
    "total_entities": 125,
    "by_type": {
        "核心": 15,
        "领域": 68,
        "场景": 42
    }
}
```

---

### 3.8 GET http://ip:port/api/v1/monitor/agent-activity — 获取智能体活跃度

#### 3.8.1 接口用途

获取智能体和技能的统计信息，包括智能体总数、已发布智能体数、技能总数。调用前无需前置条件。调用后返回AgentActivityResponse对象。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.8.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.8.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| total_agents | 智能体总数 | int |
| published_agents | 已发布智能体数量 | int |
| total_skills | 技能总数 | int |

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "total_agents": 28,
    "published_agents": 15,
    "total_skills": 42
}
```

---

### 3.9 GET http://ip:port/api/v1/monitor/platform-stats — 获取平台统计

#### 3.9.1 接口用途

获取平台级别的统计数据，包括活跃数据源数量和质量规则总数。调用前无需前置条件。调用后返回PlatformStatsResponse对象。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.9.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| total_datasources | 活跃数据源数量（status=active） | int |
| total_rules | 质量规则总数 | int |

#### 3.9.5 出参示例

**正确**
响应体：
```json
{
    "total_datasources": 12,
    "total_rules": 35
}
```

---

### 3.10 GET http://ip:port/api/v1/monitor/overview — 获取仪表盘概览

#### 3.10.1 接口用途

一次性获取仪表盘所需的全量数据，包括资源指标、服务状态、最新告警、LLM统计、本体统计和智能体活跃度。调用前无需前置条件。调用后返回DashboardOverview对象，减少前端多次请求。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.10.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.10.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| resources | 资源指标对象 | ResourceMetrics |
| services | 服务状态列表 | ServiceStatus[] |
| alerts | 最新10条告警列表 | AlertItem[] |
| llm_stats | LLM调用统计 | LLMStatsResponse |
| ontology_stats | 本体统计 | OntologyStatsResponse |
| agent_activity | 智能体活跃度 | AgentActivityResponse |

#### 3.10.5 出参示例

**正确**
响应体：
```json
{
    "resources": {
        "cpu_percent": 45.2,
        "memory_percent": 62.8,
        "memory_used_gb": 10.12,
        "memory_total_gb": 16.0,
        "disk_percent": 38.5,
        "disk_used_gb": 192.5,
        "disk_total_gb": 500.0
    },
    "services": [
        {"name": "backend-api", "status": "healthy", "response_ms": 12.5},
        {"name": "database", "status": "healthy", "response_ms": 8.3}
    ],
    "alerts": [
        {"id": 1, "level": "critical", "service_name": "neo4j", "message": "Neo4j服务不可达", "resolved": false, "created_at": "2026-12-15T10:00:00", "resolved_at": null}
    ],
    "llm_stats": {
        "total_24h": 150,
        "success_count": 142,
        "failed_count": 8,
        "success_rate": 94.7,
        "by_module": {}
    },
    "ontology_stats": {
        "total_entities": 125,
        "by_type": {"核心": 15, "领域": 68, "场景": 42}
    },
    "agent_activity": {
        "total_agents": 28,
        "published_agents": 15,
        "total_skills": 42
    }
}
```

---

### 3.11 GET http://ip:port/api/v1/monitor/system-info — 获取系统信息

#### 3.11.1 接口用途

获取服务器系统环境信息，包括操作系统、Python版本、主机名、CPU核数和启动时间。调用前无需前置条件。调用后返回系统信息字典。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.11.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| platform | 操作系统名称（如 Linux、Darwin） | string |
| platform_version | 操作系统版本 | string |
| python_version | Python解释器版本 | string |
| hostname | 主机名 | string |
| cpu_count | CPU逻辑核数 | int |
| boot_time | 系统启动时间（ISO 8601格式） | string |

#### 3.11.5 出参示例

**正确**
响应体：
```json
{
    "platform": "Linux",
    "platform_version": "#1 SMP Tue Nov 14 15:00:00 UTC 2026",
    "python_version": "3.11.5",
    "hostname": "prod-server-01",
    "cpu_count": 8,
    "boot_time": "2026-12-10T08:00:00"
}
```

---

### 3.12 WebSocket ws://ip:port/api/v1/monitor/ws — 实时监控连接

#### 3.12.1 接口用途

建立WebSocket长连接以接收实时告警推送和心跳保活。调用前需拥有有效JWT Token和audit:read权限。连接成功后服务端每30秒发送ping消息，客户端需回复pong保持连接活跃。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token 或 sec-websocket-protocol: jwt.<token> |
| sec-websocket-protocol | string | 否 | header | WebSocket子协议协商，可包含jwt.token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | WebSocket连接无请求体 |

#### 3.12.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
sec-websocket-protocol: jwt.eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：无（WebSocket连接）

#### 3.12.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| type | 消息类型：ping=心跳、alert=告警 | string |
| data | 消息数据，type=alert时为AlertItem对象 | object/null |

#### 3.12.5 出参示例

**心跳消息**
```json
{
    "type": "ping"
}
```

**告警推送**
```json
{
    "type": "alert",
    "data": {
        "id": 3,
        "level": "critical",
        "service_name": "database",
        "message": "数据库连接失败",
        "resolved": false,
        "created_at": "2026-12-15T10:15:00",
        "resolved_at": null
    }
}
```

---

### 3.13 GET http://ip:port/api/v1/dashboard/config — 获取仪表盘配置

#### 3.13.1 接口用途

获取用户自定义的仪表盘卡片布局和自动刷新间隔配置。调用前无需前置条件。若数据库中无配置则返回默认值。

#### 3.13.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.13.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.13.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| cards_config | 卡片布局配置数组 | array |
| refresh_interval | 自动刷新间隔（秒），默认30 | int |

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "cards_config": [
        {"id": "resources", "x": 0, "y": 0, "w": 6, "h": 4},
        {"id": "services", "x": 6, "y": 0, "w": 6, "h": 4}
    ],
    "refresh_interval": 60
}
```

---

### 3.14 PUT http://ip:port/api/v1/dashboard/config — 保存仪表盘配置

#### 3.14.1 接口用途

保存用户自定义的仪表盘卡片布局和自动刷新间隔配置到数据库。调用前需构造完整的配置对象。调用后更新或新建id="default"的配置记录。

#### 3.14.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| cards_config | array | 是 | body | 卡片布局配置数组，每个元素包含id、x、y、w、h字段 |
| refresh_interval | int | 否 | body | 自动刷新间隔（秒），默认30 |

#### 3.14.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "cards_config": [
        {"id": "resources", "x": 0, "y": 0, "w": 6, "h": 4},
        {"id": "services", "x": 6, "y": 0, "w": 6, "h": 4},
        {"id": "alerts", "x": 0, "y": 4, "w": 12, "h": 6}
    ],
    "refresh_interval": 60
}
```

#### 3.14.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| ok | 操作是否成功 | boolean |

#### 3.14.5 出参示例

**正确**
响应体：
```json
{
    "ok": true
}
```

---

### 3.15 GET http://ip:port/api/v1/dashboard/stats — 获取仪表盘统计

#### 3.15.1 接口用途

获取仪表盘所需的综合统计数据，包括本体实体数、关系数、动作数、函数数、数据源数、今日动作执行次数、今日函数调用次数、智能体统计、数据源列表和最近活动日志。调用前无需前置条件。

#### 3.15.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.15.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.15.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| entity_count | 本体实体总数 | int |
| relation_count | 实体关系总数 | int |
| action_count | 实体动作总数 | int |
| function_count | 本体函数总数 | int |
| datasource_count | 活跃数据源数量 | int |
| today_action_executions | 今日动作执行次数 | int |
| today_function_calls | 今日函数调用次数 | int |
| agent_count | 智能体总数 | int |
| agent_active | 已发布智能体数量 | int |
| datasources | 数据源列表（最多8个） | array |
| recent_activities | 最近活动日志（最多10条） | array |

#### 3.15.5 出参示例

**正确**
响应体：
```json
{
    "entity_count": 125,
    "relation_count": 342,
    "action_count": 89,
    "function_count": 56,
    "datasource_count": 12,
    "today_action_executions": 45,
    "today_function_calls": 123,
    "agent_count": 28,
    "agent_active": 15,
    "datasources": [
        {"id": "ds-001", "name": "用户表", "type": "table", "status": "active"}
    ],
    "recent_activities": [
        {"id": "log-001", "action": "create", "target_type": "entity", "target_name": "Customer", "user_name": "admin", "created_at": "2026-12-15T10:00:00"}
    ]
}
```

---

### 3.16 GET http://ip:port/api/v1/governance/audit-logs — 查询审计日志

#### 3.16.1 接口用途

分页查询审计日志列表，支持按操作类型、目标类型、用户名和关键词过滤。调用前无需前置条件。调用后返回AuditLogPage对象。

#### 3.16.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| page | int | 否 | query | 页码，从1开始，默认1 |
| page_size | int | 否 | query | 每页条数，范围5-100，默认20 |
| action | string | 否 | query | 操作类型过滤 |
| target_type | string | 否 | query | 目标类型过滤 |
| user_name | string | 否 | query | 用户名模糊搜索 |
| keyword | string | 否 | query | 关键词模糊搜索（匹配target_name、target_id、details、user_name） |

#### 3.16.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.16.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| items | 审计日志项列表 | AuditLogItem[] |
| items[].id | 日志ID | string |
| items[].timestamp | 操作时间 | datetime |
| items[].user_id | 操作用户ID | string/null |
| items[].user_name | 操作用户名 | string/null |
| items[].action | 操作类型 | string |
| items[].target_type | 目标类型 | string |
| items[].target_id | 目标ID | string |
| items[].target_name | 目标名称 | string |
| items[].details | 操作详情 | string/null |
| items[].status | 操作状态：success/failure | string |
| items[].changes_json | 变更内容JSON数组 | array/null |
| total | 总记录数 | int |
| page | 当前页码 | int |
| page_size | 每页条数 | int |

#### 3.16.5 出参示例

**正确**
响应体：
```json
{
    "items": [
        {
            "id": "log-001",
            "timestamp": "2026-12-15T10:00:00",
            "user_id": "user-123",
            "user_name": "admin",
            "action": "create",
            "target_type": "entity",
            "target_id": "ent-456",
            "target_name": "Customer",
            "details": "创建客户实体",
            "status": "success",
            "changes_json": null
        }
    ],
    "total": 150,
    "page": 1,
    "page_size": 20
}
```

---

### 3.17 GET http://ip:port/api/v1/governance/audit-logs/actions — 获取操作类型枚举

#### 3.17.1 接口用途

获取当前系统中所有出现过的审计操作类型枚举值，用于前端筛选下拉框。调用前无需前置条件。调用后返回去重排序后的操作类型字符串数组。

#### 3.17.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| 无 | - | - | - | GET请求无请求体 |

#### 3.17.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（GET请求）

#### 3.17.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| [] | 操作类型字符串数组，如 ["create", "update", "delete", "execute"] | string[] |

#### 3.17.5 出参示例

**正确**
响应体：
```json
[
    "create",
    "delete",
    "execute",
    "publish",
    "update"
]
```

---

### 3.18 POST http://ip:port/api/v1/osdk/generate — 生成OSDK代码

#### 3.18.1 接口用途

根据已发布的本体版本生成TypeScript或Python SDK代码，包含类型定义和API客户端。调用前需确保数据库中存在已发布且激活的本体版本。调用后返回生成的代码文件和用法示例。

#### 3.18.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| language | string | 是 | body | 目标语言：typescript或python |
| entity_ids | array | 否 | body | 指定要生成的实体ID列表，不传则生成所有实体 |

#### 3.18.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "language": "typescript",
    "entity_ids": ["ent-001", "ent-002"]
}
```

#### 3.18.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| files | 生成的代码文件列表 | CodeFile[] |
| files[].name | 文件名（如 client.ts、Customer.ts） | string |
| files[].content | 文件内容源码 | string |
| usage | SDK使用示例代码字符串 | string |

#### 3.18.5 出参示例

**正确**
响应体：
```json
{
    "files": [
        {
            "name": "client.ts",
            "content": "export class OntologyClient {...}"
        },
        {
            "name": "Customer.ts",
            "content": "export interface Customer {...}"
        },
        {
            "name": "index.ts",
            "content": "export * from './client';\nexport * from './Customer';"
        }
    ],
    "usage": "import { OntologyClient } from './client';\nconst client = new OntologyClient('https://api.example.com');"
}
```

**错误**
响应体：
```json
{
    "detail": "language 必须为 typescript 或 python"
}
```

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。

- 〔高风险·需人工补充〕第2节"认证方式"：Bearer JWT Token的有效期、刷新机制、权限校验细节需从SecurityConfig或中间件代码确认
- 〔未知〕WebSocket连接是否需要特定权限（如audit:read），需从权限校验代码确认
- 〔未知〕OSDK生成时若未找到已发布本体版本的错误处理逻辑，需从osdk_generator.py确认具体错误消息

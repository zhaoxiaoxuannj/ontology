---
capability_id: action-function
capability_name: Action & Function 执行引擎
api_type: rest
endpoint_count: 18
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限（如认证方式）的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 Spring 注解示例为主示例；非 Java 项目请替换为等价物（如 Express router、Django views/urls、Go gin handler、FastAPI router）。 -->

# 接口画像：Action & Function 执行引擎

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/api/v1/actions/types | REST | GET | 列出所有可用的 Action 执行器类型及其配置 Schema |
| http://ip:port/api/v1/actions/notifications | REST | GET | 查询当前用户的通知历史记录 |
| http://ip:port/api/v1/actions | REST | GET | 按条件筛选并列出 Action 列表 |
| http://ip:port/api/v1/actions/{action_id} | REST | GET | 获取指定 Action 的详细信息 |
| http://ip:port/api/v1/actions | REST | POST | 创建新的 Action 定义 |
| http://ip:port/api/v1/actions/{action_id} | REST | PUT | 更新指定 Action 的配置信息 |
| http://ip:port/api/v1/actions/{action_id} | REST | DELETE | 删除指定 Action 并清理运行时资源 |
| http://ip:port/api/v1/actions/{action_id}/execute | REST | POST | 执行指定的 Action 并返回执行结果 |
| http://ip:port/api/v1/actions/{action_id}/executions/by-key | REST | GET | 通过幂等键查询 Action 执行记录 |
| http://ip:port/api/v1/actions/{action_id}/executions/{execution_id}/reconcile | REST | POST | 对状态未知的执行记录进行人工核查确认 |
| http://ip:port/api/v1/actions/{action_id}/workspace | REST | POST | 为 custom_script 类型的 Action 创建工作区目录 |
| http://ip:port/api/v1/functions | REST | GET | 按条件筛选并列出 Function 列表 |
| http://ip:port/api/v1/functions/{func_id} | REST | GET | 获取指定 Function 的详细信息 |
| http://ip:port/api/v1/functions | REST | POST | 创建新的 Function 定义 |
| http://ip:port/api/v1/functions/{func_id} | REST | PUT | 更新指定 Function 的配置信息 |
| http://ip:port/api/v1/functions/{func_id} | REST | DELETE | 删除指定 Function 并清理运行时资源 |
| http://ip:port/api/v1/functions/{func_id}/test | REST | POST | 在沙箱环境中测试执行 Function |
| http://ip:port/api/v1/functions/{func_id}/workspace | REST | POST | 为 Python 类型的 Function 创建工作区目录 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json
- **认证方式**：〔高风险·需人工补充〕Bearer JWT Token（通过 app/core/deps.py 的 require_user 依赖注入验证），Token 有效期 480 分钟（ACCESS_TOKEN_EXPIRE_MINUTES 配置）
- **返回值包装**：无统一包装，直接返回 Pydantic Schema 定义的业务对象
- **日期格式**：ISO 8601 格式（datetime.utcnow() 生成的 UTC 时间戳）
- **示例地址格式**：http://ip:port/api/v1/<接口路径>

## 3. 接口详述

### 3.1 GET http://ip:port/api/v1/actions/types — 列出 Action 执行器类型

#### 3.1.1 接口用途

获取系统支持的所有 Action 执行器类型及其配置 Schema。用于前端动态渲染 Action 创建表单的配置项。调用前无需前置条件。返回后前端可根据 config_schema 动态生成表单字段。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求）

#### 3.1.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.1.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码，可能值：200（成功）、500（失败）|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|array|
| data[].type_key | 执行器类型标识符，如 sql_exec、ssh_exec、api_call|string|
| data[].label | 执行器显示名称，如 SQL 执行、SSH 命令|string|
| data[].description | 执行器功能描述|string|
| data[].config_schema | JSON Schema 格式的配置项定义，用于动态生成表单|object|

#### 3.1.5 出参示例

**正确**
响应体：
```json
[
    {
        "type_key": "sql_exec",
        "label": "SQL 执行",
        "description": "通过数据库连接执行 SQL 语句",
        "config_schema": {
            "type": "object",
            "properties": {
                "connection_id": {"type": "string", "title": "数据源连接"},
                "sql": {"type": "string", "title": "SQL 语句"}
            },
            "required": ["connection_id", "sql"]
        }
    },
    {
        "type_key": "custom_script",
        "label": "自定义脚本",
        "description": "执行 Python 源码",
        "config_schema": {
            "type": "object",
            "properties": {
                "source_path": {"type": "string", "title": "源码路径"}
            }
        }
    }
]
```

**错误**
响应体：
```json
{
    "detail": "未授权访问"
}
```

---

### 3.2 GET http://ip:port/api/v1/actions/notifications — 查询通知历史

#### 3.2.1 接口用途

查询当前用户最近 100 条通知历史记录，包括通知渠道、发送状态和回执信息。用于前端展示通知发送情况。调用前需用户登录。返回通知列表按时间倒序排列。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求）

#### 3.2.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.2.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|array|
| data[].id | 通知目标 ID|string|
| data[].timestamp | 通知发送时间|datetime|
| data[].channel | 通知渠道，如 email、sms、webhook|string|
| data[].status | 发送状态，如 success、failed|string|
| data[].receipt | 回执详情，包含外部系统返回的信息|object|

#### 3.2.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "notif_001",
        "timestamp": "2026-12-15T10:30:00",
        "channel": "email",
        "status": "success",
        "receipt": {
            "message_id": "<20261215103000.12345@example.com>",
            "delivered_at": "2026-12-15T10:30:05"
        }
    }
]
```

**错误**
响应体：
```json
{
    "detail": "未授权访问"
}
```

---

### 3.3 GET http://ip:port/api/v1/actions — 列出 Action 列表

#### 3.3.1 接口用途

按条件筛选并列出 Action 列表，支持按实体、状态、类型、分类、搜索关键词和本体 ID 过滤。用于前端 Action 管理页面的列表展示。调用前需用户登录。返回 Action 列表及关联实体名称。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求，参数通过 query 传递）

**Query 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| entity_id | string | 否 | query | 按实体 ID 过滤 |
| status | string | 否 | query | 按状态过滤：active、inactive、draft |
| action_type | string | 否 | query | 按执行器类型过滤：sql_exec、custom_script 等 |
| category | string | 否 | query | 按分类过滤：domain、system |
| search | string | 否 | query | 按名称模糊搜索 |
| ontology_id | string | 否 | query | 按本体 ID 过滤 |

#### 3.3.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.3.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|array|
| data[].id | Action ID|string|
| data[].name | Action 名称|string|
| data[].description | Action 描述|string|
| data[].category | 分类：domain 或 system|string|
| data[].entity_id | 关联实体 ID，system 类型为空|string|
| data[].entity_name | 关联实体名称，无关联则为空|string|
| data[].ontology_id | 所属本体 ID|string|
| data[].action_type | 执行器类型|string|
| data[].type_config | 执行器配置，JSON 对象|object|
| data[].parameters_json | 参数定义列表|array|
| data[].output_schema | 输出字段定义列表|array|
| data[].status | 状态：active、inactive、draft|string|
| data[].impact_count | 累计影响次数|int|
| data[].created_at | 创建时间|datetime|
| data[].updated_at | 更新时间|datetime|

#### 3.3.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "act_001",
        "name": "查询订单",
        "description": "通过订单 ID 查询订单详情",
        "category": "domain",
        "entity_id": "ent_order",
        "entity_name": "订单",
        "ontology_id": "onto_001",
        "action_type": "sql_exec",
        "type_config": {
            "connection_id": "conn_mysql_001",
            "sql": "SELECT * FROM orders WHERE id=$order_id"
        },
        "parameters_json": [
            {
                "name": "order_id",
                "type": "string",
                "required": true,
                "description": "订单编号"
            }
        ],
        "output_schema": [],
        "status": "active",
        "impact_count": 15,
        "created_at": "2026-12-01T08:00:00",
        "updated_at": "2026-12-10T14:30:00"
    }
]
```

**错误**
响应体：
```json
{
    "detail": "未授权访问"
}
```

---

### 3.4 GET http://ip:port/api/v1/actions/{action_id} — 获取单个 Action

#### 3.4.1 接口用途

获取指定 Action 的完整详细信息，包括配置、参数定义和输出 Schema。用于前端编辑页面加载 Action 详情。调用前需知道 Action ID。返回完整的 Action 对象。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| action_id | string | 是 | path | Action ID |

#### 3.4.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.4.4 出参说明

同 3.3.4 出参说明（单个对象而非数组）

#### 3.4.5 出参示例

**正确**
响应体：
```json
{
    "id": "act_001",
    "name": "查询订单",
    "description": "通过订单 ID 查询订单详情",
    "category": "domain",
    "entity_id": "ent_order",
    "entity_name": "订单",
    "ontology_id": "onto_001",
    "action_type": "sql_exec",
    "type_config": {
        "connection_id": "conn_mysql_001",
        "sql": "SELECT * FROM orders WHERE id=$order_id"
    },
    "parameters_json": [
        {
            "name": "order_id",
            "type": "string",
            "required": true,
            "description": "订单编号"
        }
    ],
    "output_schema": [],
    "status": "active",
    "impact_count": 15,
    "created_at": "2026-12-01T08:00:00",
    "updated_at": "2026-12-10T14:30:00"
}
```

**错误**
响应体：
```json
{
    "detail": "动作不存在"
}
```

---

### 3.5 POST http://ip:port/api/v1/actions — 创建 Action

#### 3.5.1 接口用途

创建新的 Action 定义，支持领域 Action（绑定实体）和系统 Action（不绑定实体）。调用前需确保关联的实体和本体存在。创建成功后返回新 Action 的完整信息，状态默认为 active。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 是 | body | Action 名称，最大 200 字符 |
| description | string | 否 | body | Action 描述 |
| category | string | 是 | body | 分类：domain（领域）或 system（系统） |
| entity_id | string | 条件 | body | 关联实体 ID，category=domain 时必填，category=system 时应为空 |
| ontology_id | string | 否 | body | 所属本体 ID，不传则从 entity 推导 |
| action_type | string | 是 | body | 执行器类型：api_call、sql_exec、modify_attribute、notification、call_function、custom_script |
| type_config | object | 否 | body | 执行器配置，JSON 对象，结构取决于 action_type |
| parameters_json | array | 否 | body | 参数定义列表，每个元素包含 name、type、required、description、entity_attribute_id |
| output_schema | array | 否 | body | 输出字段定义列表，每个元素包含 name、type、description |
| status | string | 否 | body | 初始状态：active、inactive、draft，默认 active |

#### 3.5.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "查询订单",
    "description": "通过订单 ID 查询订单详情",
    "category": "domain",
    "entity_id": "ent_order",
    "action_type": "sql_exec",
    "type_config": {
        "connection_id": "conn_mysql_001",
        "sql": "SELECT * FROM orders WHERE id=$order_id"
    },
    "parameters_json": [
        {
            "name": "order_id",
            "type": "string",
            "required": true,
            "description": "订单编号"
        }
    ],
    "status": "active"
}
```

#### 3.5.4 出参说明

同 3.3.4 出参说明（单个对象）

#### 3.5.5 出参示例

**正确**
响应体：
```json
{
    "id": "act_002",
    "name": "查询订单",
    "description": "通过订单 ID 查询订单详情",
    "category": "domain",
    "entity_id": "ent_order",
    "entity_name": "订单",
    "ontology_id": "onto_001",
    "action_type": "sql_exec",
    "type_config": {
        "connection_id": "conn_mysql_001",
        "sql": "SELECT * FROM orders WHERE id=$order_id"
    },
    "parameters_json": [
        {
            "name": "order_id",
            "type": "string",
            "required": true,
            "description": "订单编号"
        }
    ],
    "output_schema": [],
    "status": "active",
    "impact_count": 0,
    "created_at": "2026-12-15T10:00:00",
    "updated_at": null
}
```

**错误**
响应体：
```json
{
    "detail": "领域行动必须绑定实体"
}
```

---

### 3.6 PUT http://ip:port/api/v1/actions/{action_id} — 更新 Action

#### 3.6.1 接口用途

更新指定 Action 的配置信息，支持部分字段更新。调用前需知道 Action ID。更新后写入审计日志记录变更内容。返回更新后的完整 Action 对象。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 否 | body | Action 名称 |
| description | string | 否 | body | Action 描述 |
| category | string | 否 | body | 分类：domain 或 system |
| entity_id | string | 否 | body | 关联实体 ID |
| ontology_id | string | 否 | body | 所属本体 ID |
| action_type | string | 否 | body | 执行器类型 |
| type_config | object | 否 | body | 执行器配置 |
| parameters_json | array | 否 | body | 参数定义列表 |
| output_schema | array | 否 | body | 输出字段定义列表 |
| status | string | 否 | body | 状态：active、inactive、draft |

#### 3.6.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "查询订单详情",
    "description": "通过订单 ID 查询订单完整信息，包括商品明细",
    "status": "inactive"
}
```

#### 3.6.4 出参说明

同 3.3.4 出参说明（单个对象）

#### 3.6.5 出参示例

**正确**
响应体：
```json
{
    "id": "act_001",
    "name": "查询订单详情",
    "description": "通过订单 ID 查询订单完整信息，包括商品明细",
    "category": "domain",
    "entity_id": "ent_order",
    "entity_name": "订单",
    "ontology_id": "onto_001",
    "action_type": "sql_exec",
    "type_config": {
        "connection_id": "conn_mysql_001",
        "sql": "SELECT * FROM orders WHERE id=$order_id"
    },
    "parameters_json": [
        {
            "name": "order_id",
            "type": "string",
            "required": true,
            "description": "订单编号"
        }
    ],
    "output_schema": [],
    "status": "inactive",
    "impact_count": 15,
    "created_at": "2026-12-01T08:00:00",
    "updated_at": "2026-12-15T10:30:00"
}
```

**错误**
响应体：
```json
{
    "detail": "动作不存在"
}
```

---

### 3.7 DELETE http://ip:port/api/v1/actions/{action_id} — 删除 Action

#### 3.7.1 接口用途

删除指定 Action 并清理相关运行时资源。若 Action 绑定了 source_path（custom_script 类型），会同时删除工作区源文件和函数注册表缓存。调用前需知道 Action ID。删除后返回 204 No Content。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（DELETE 请求）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| action_id | string | 是 | path | Action ID |

#### 3.7.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.7.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 无（204 No Content）|null|

#### 3.7.5 出参示例

**正确**
响应体：无（HTTP 204）

**错误**
响应体：
```json
{
    "detail": "动作不存在"
}
```

---

### 3.8 POST http://ip:port/api/v1/actions/{action_id}/execute — 执行 Action

#### 3.8.1 接口用途

执行指定的 Action 并返回执行结果，支持幂等性控制和干跑模式。调用前需确保 Action 状态为 active。执行过程创建或复用 ActionExecution 记录，通过幂等键防止重复执行。返回执行结果和执行状态。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| params | object | 否 | body | 运行时参数，键值对，用于替换 type_config 中的占位符，默认 {} |
| dry_run | boolean | 否 | body | 是否干跑模式，true 时不实际执行副作用，默认 false |
| idempotency_key | string | 否 | body | 幂等键，最长 120 字符，不传则自动生成 UUID |
| version_id | string | 否 | body | 发布版本 ID，用于执行冻结版本的 Action |

#### 3.8.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "params": {
        "order_id": "ORD20261215001"
    },
    "dry_run": false,
    "idempotency_key": "exec_key_20261215_001"
}
```

#### 3.8.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|object|
| data.success | 执行是否成功|boolean|
| data.message | 执行结果消息|string|
| data.output | 执行输出，结构取决于执行器类型，如 SQL 执行返回 {rows_affected, columns, data}|object|
| data.execution_id | 执行记录 ID|string|
| data.state | 执行状态：succeeded、failed、unknown|string|

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "success": true,
    "message": "SQL 已提交，影响 1 行",
    "output": {
        "rows_affected": 1,
        "columns": ["id", "order_no", "amount"],
        "data": [
            {
                "id": "ORD20261215001",
                "order_no": "ORD20261215001",
                "amount": 299.00
            }
        ]
    },
    "execution_id": "exec_001",
    "state": "succeeded"
}
```

**错误**
响应体：
```json
{
    "detail": "动作未激活"
}
```

---

### 3.9 GET http://ip:port/api/v1/actions/{action_id}/executions/by-key — 按幂等键查询执行记录

#### 3.9.1 接口用途

通过幂等键查询指定 Action 的执行记录，不触发实际执行。用于客户端查询之前提交的执行结果，避免重复执行。调用前需知道 action_id 和 idempotency_key。返回执行记录的状态和输出。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| action_id | string | 是 | path | Action ID |

**Query 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| key | string | 是 | query | 幂等键，最长 120 字符 |

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.9.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|object|
| data.execution_id | 执行记录 ID|string|
| data.action_id | Action ID|string|
| data.params | 执行时的参数|object|
| data.state | 执行状态：pending、executing、succeeded、failed、unknown|string|
| data.success | 是否成功（state=succeeded 时为 true）|boolean|
| data.message | 执行结果消息|string|
| data.output | 执行输出|object|
| data.created_at | 创建时间|datetime|
| data.finished_at | 完成时间|datetime|

#### 3.9.5 出参示例

**正确**
响应体：
```json
{
    "execution_id": "exec_001",
    "action_id": "act_001",
    "params": {
        "order_id": "ORD20261215001"
    },
    "state": "succeeded",
    "success": true,
    "message": "SQL 已提交，影响 1 行",
    "output": {
        "rows_affected": 1,
        "columns": ["id", "order_no", "amount"],
        "data": [
            {
                "id": "ORD20261215001",
                "order_no": "ORD20261215001",
                "amount": 299.00
            }
        ]
    },
    "created_at": "2026-12-15T10:00:00",
    "finished_at": "2026-12-15T10:00:05"
}
```

**错误**
响应体：
```json
{
    "detail": "执行记录尚未登记或不属于当前账户"
}
```

---

### 3.10 POST http://ip:port/api/v1/actions/{action_id}/executions/{execution_id}/reconcile — 人工核查执行结果

#### 3.10.1 接口用途

对状态为 unknown 的执行记录进行人工核查确认，允许有权限的用户根据外部回执手动标记执行结果。调用前需用户具有 rule:execute 或 rule:write 权限。核查后更新执行记录状态并累加 impact_count。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| resolution | string | 是 | body | 核查结论：succeeded（成功）或 failed（失败） |
| evidence | string | 是 | body | 核查证据，最少 10 字符，最多 5000 字符，如外部系统回执 ID |
| receipt_id | string | 否 | body | 外部回执 ID，最长 200 字符 |

#### 3.10.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "resolution": "succeeded",
    "evidence": "外部系统回执 ID: XYZ123456789，订单已成功创建",
    "receipt_id": "XYZ123456789"
}
```

#### 3.10.4 出参说明

同 3.8.4 出参说明

#### 3.10.5 出参示例

**正确**
响应体：
```json
{
    "success": true,
    "message": "经人工核查确认为成功；原幂等键保留，不会重新执行",
    "output": {
        "observed_outcome": "unknown",
        "outcome": "manually_reconciled",
        "manual_reconciliation": {
            "resolution": "succeeded",
            "evidence": "外部系统回执 ID: XYZ123456789，订单已成功创建",
            "receipt_id": "XYZ123456789",
            "user_id": "user_001",
            "user_name": "admin",
            "verified_at": "2026-12-15T11:00:00",
            "method": "manual"
        }
    },
    "execution_id": "exec_001",
    "state": "succeeded"
}
```

**错误**
响应体：
```json
{
    "detail": "仅结果未知的执行可以人工核查；执行中请等待，终态不会再次变更"
}
```

---

### 3.11 POST http://ip:port/api/v1/actions/{action_id}/workspace — 打开 Action 工作区

#### 3.11.1 接口用途

为 custom_script 类型的 Action 创建工作区目录并生成模板代码。调用前需确保 Action 类型为 custom_script。创建工作区后返回文件夹路径和 code-server 端口，前端可拼接编辑器 URL。若工作区已存在则直接返回路径。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（POST 请求，无请求体）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| action_id | string | 是 | path | Action ID |

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.11.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|object|
| data.folder | 工作区文件夹绝对路径|string|
| data.port | code-server 监听端口，默认 8443|int|
| data.public_url | code-server 公网基址，留空表示由前端自行推导|string|
| data.registration_error | 注册错误信息，若源码语法错误则填充错误提示，否则为 null|string|

#### 3.11.5 出参示例

**正确**
响应体：
```json
{
    "folder": "/Users/zhaoxiaoxuan/Downloads/github_code/ontology/workspace/action_act_001",
    "port": 8443,
    "public_url": "",
    "registration_error": null
}
```

**错误**
响应体：
```json
{
    "detail": "此行动使用类型配置执行；仅 custom_script 支持 Python 工作区"
}
```

---

### 3.12 GET http://ip:port/api/v1/functions — 列出 Function 列表

#### 3.12.1 接口用途

按条件筛选并列出 Function 列表，支持按实体、状态、搜索关键词和本体 ID 过滤。用于前端 Function 管理页面的列表展示。调用前需用户登录。返回 Function 列表及关联实体名称。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求，参数通过 query 传递）

**Query 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| entity_id | string | 否 | query | 按实体 ID 过滤 |
| status | string | 否 | query | 按状态过滤：active、inactive、draft |
| search | string | 否 | query | 按名称模糊搜索 |
| ontology_id | string | 否 | query | 按本体 ID 过滤 |

#### 3.12.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.12.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|array|
| data[].id | Function ID|string|
| data[].entity_id | 主关联实体 ID|string|
| data[].entity_ids | 关联实体 ID 列表|array|
| data[].ontology_id | 所属本体 ID|string|
| data[].entity_name | 主关联实体名称|string|
| data[].name | Function 名称|string|
| data[].callable_name | 可调用的函数名，Python 函数的入口名称|string|
| data[].description | Function 描述|string|
| data[].return_type | 返回值类型：string、number、boolean、object|array|string|
| data[].input_schema | 输入参数定义列表|array|
| data[].logic_type | 逻辑类型：expression、sql、python|string|
| data[].logic_body | 逻辑体，expression/sql 类型时为表达式或 SQL，python 类型时为空|string|
| data[].status | 状态：active、inactive、draft|string|
| data[].execution_count | 累计执行次数|int|
| data[].last_executed | 最后执行时间|datetime|
| data[].tags | 标签列表|array|
| data[].ref_count | 被引用次数|int|
| data[].created_at | 创建时间|datetime|
| data[].updated_at | 更新时间|datetime|

#### 3.12.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "func_001",
        "entity_id": "ent_order",
        "entity_ids": ["ent_order"],
        "ontology_id": "onto_001",
        "entity_name": "订单",
        "name": "计算总价",
        "callable_name": "calc_total",
        "description": "根据单价和数量计算订单总价",
        "return_type": "number",
        "input_schema": [
            {
                "name": "price",
                "type": "number",
                "required": true,
                "description": "单价"
            },
            {
                "name": "quantity",
                "type": "number",
                "required": true,
                "description": "数量"
            }
        ],
        "logic_type": "expression",
        "logic_body": "params.price * params.quantity",
        "status": "active",
        "execution_count": 25,
        "last_executed": "2026-12-15T09:30:00",
        "tags": ["计算", "订单"],
        "ref_count": 3,
        "created_at": "2026-12-01T08:00:00",
        "updated_at": "2026-12-10T14:30:00"
    }
]
```

**错误**
响应体：
```json
{
    "detail": "未授权访问"
}
```

---

### 3.13 GET http://ip:port/api/v1/functions/{func_id} — 获取单个 Function

#### 3.13.1 接口用途

获取指定 Function 的完整详细信息，包括输入 Schema、逻辑体和执行统计。用于前端编辑页面加载 Function 详情。调用前需知道 Function ID。返回完整的 Function 对象。

#### 3.13.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（GET 请求）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| func_id | string | 是 | path | Function ID |

#### 3.13.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.13.4 出参说明

同 3.12.4 出参说明（单个对象而非数组）

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "id": "func_001",
    "entity_id": "ent_order",
    "entity_ids": ["ent_order"],
    "ontology_id": "onto_001",
    "entity_name": "订单",
    "name": "计算总价",
    "callable_name": "calc_total",
    "description": "根据单价和数量计算订单总价",
    "return_type": "number",
    "input_schema": [
        {
            "name": "price",
            "type": "number",
            "required": true,
            "description": "单价"
        },
        {
            "name": "quantity",
            "type": "number",
            "required": true,
            "description": "数量"
        }
    ],
    "logic_type": "expression",
    "logic_body": "params.price * params.quantity",
    "status": "active",
    "execution_count": 25,
    "last_executed": "2026-12-15T09:30:00",
    "tags": ["计算", "订单"],
    "ref_count": 3,
    "created_at": "2026-12-01T08:00:00",
    "updated_at": "2026-12-10T14:30:00"
}
```

**错误**
响应体：
```json
{
    "detail": "函数不存在"
}
```

---

### 3.14 POST http://ip:port/api/v1/functions — 创建 Function

#### 3.14.1 接口用途

创建新的 Function 定义，支持 expression、sql、python 三种逻辑类型。调用前需确保关联的实体和本体存在，且 callable_name 在本体内唯一。创建成功后返回新 Function 的完整信息，状态默认为 active。

#### 3.14.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| entity_id | string | 否 | body | 主关联实体 ID |
| entity_ids | array | 否 | body | 关联实体 ID 列表 |
| ontology_id | string | 否 | body | 所属本体 ID，不传则从 entity 推导 |
| name | string | 是 | body | Function 名称，最大 200 字符 |
| callable_name | string | 否 | body | 可调用的函数名，Python 函数的入口名称，必须为有效 Python 标识符 |
| description | string | 否 | body | Function 描述 |
| return_type | string | 否 | body | 返回值类型：string、number、boolean、object、array，默认 string |
| input_schema | array | 否 | body | 输入参数定义列表，每个元素包含 name、type、required、description、entity_id、attribute_id |
| logic_type | string | 否 | body | 逻辑类型：expression、sql、python，默认 expression |
| logic_body | string | 否 | body | 逻辑体，expression/sql 类型时为表达式或 SQL，python 类型时为空 |
| status | string | 否 | body | 初始状态：active、inactive、draft，默认 active |
| tags | array | 否 | body | 标签列表 |

#### 3.14.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "计算总价",
    "description": "根据单价和数量计算订单总价",
    "entity_id": "ent_order",
    "callable_name": "calc_total",
    "return_type": "number",
    "input_schema": [
        {
            "name": "price",
            "type": "number",
            "required": true,
            "description": "单价"
        },
        {
            "name": "quantity",
            "type": "number",
            "required": true,
            "description": "数量"
        }
    ],
    "logic_type": "expression",
    "logic_body": "params.price * params.quantity",
    "status": "active",
    "tags": ["计算", "订单"]
}
```

#### 3.14.4 出参说明

同 3.12.4 出参说明（单个对象）

#### 3.14.5 出参示例

**正确**
响应体：
```json
{
    "id": "func_002",
    "entity_id": "ent_order",
    "entity_ids": ["ent_order"],
    "ontology_id": "onto_001",
    "entity_name": "订单",
    "name": "计算总价",
    "callable_name": "calc_total",
    "description": "根据单价和数量计算订单总价",
    "return_type": "number",
    "input_schema": [
        {
            "name": "price",
            "type": "number",
            "required": true,
            "description": "单价"
        },
        {
            "name": "quantity",
            "type": "number",
            "required": true,
            "description": "数量"
        }
    ],
    "logic_type": "expression",
    "logic_body": "params.price * params.quantity",
    "status": "active",
    "execution_count": 0,
    "last_executed": null,
    "tags": ["计算", "订单"],
    "ref_count": 0,
    "created_at": "2026-12-15T10:00:00",
    "updated_at": "2026-12-15T10:00:00"
}
```

**错误**
响应体：
```json
{
    "detail": "当前本体中 callable_name 已存在"
}
```

---

### 3.15 PUT http://ip:port/api/v1/functions/{func_id} — 更新 Function

#### 3.15.1 接口用途

更新指定 Function 的配置信息，支持部分字段更新。若 Function 关联了工作区源文件，会同步更新源文件中的 @Function 装饰器元数据。调用前需知道 Function ID。更新后写入审计日志记录变更内容。返回更新后的完整 Function 对象。

#### 3.15.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 否 | body | Function 名称 |
| callable_name | string | 否 | body | 可调用的函数名 |
| entity_id | string | 否 | body | 主关联实体 ID |
| entity_ids | array | 否 | body | 关联实体 ID 列表 |
| ontology_id | string | 否 | body | 所属本体 ID |
| description | string | 否 | body | Function 描述 |
| return_type | string | 否 | body | 返回值类型 |
| input_schema | array | 否 | body | 输入参数定义列表 |
| logic_type | string | 否 | body | 逻辑类型：expression、sql、python |
| logic_body | string | 否 | body | 逻辑体 |
| status | string | 否 | body | 状态：active、inactive、draft |
| tags | array | 否 | body | 标签列表 |

#### 3.15.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "计算订单总价（含税）",
    "description": "根据单价、数量和税率计算订单总价",
    "return_type": "number",
    "logic_body": "(params.price * params.quantity) * (1 + params.tax_rate)"
}
```

#### 3.15.4 出参说明

同 3.12.4 出参说明（单个对象）

#### 3.15.5 出参示例

**正确**
响应体：
```json
{
    "id": "func_001",
    "entity_id": "ent_order",
    "entity_ids": ["ent_order"],
    "ontology_id": "onto_001",
    "entity_name": "订单",
    "name": "计算订单总价（含税）",
    "callable_name": "calc_total",
    "description": "根据单价、数量和税率计算订单总价",
    "return_type": "number",
    "input_schema": [
        {
            "name": "price",
            "type": "number",
            "required": true,
            "description": "单价"
        },
        {
            "name": "quantity",
            "type": "number",
            "required": true,
            "description": "数量"
        },
        {
            "name": "tax_rate",
            "type": "number",
            "required": false,
            "description": "税率",
            "default_value": "0.13"
        }
    ],
    "logic_type": "expression",
    "logic_body": "(params.price * params.quantity) * (1 + params.tax_rate)",
    "status": "active",
    "execution_count": 25,
    "last_executed": "2026-12-15T09:30:00",
    "tags": ["计算", "订单"],
    "ref_count": 3,
    "created_at": "2026-12-01T08:00:00",
    "updated_at": "2026-12-15T10:30:00"
}
```

**错误**
响应体：
```json
{
    "detail": "函数不存在"
}
```

---

### 3.16 DELETE http://ip:port/api/v1/functions/{func_id} — 删除 Function

#### 3.16.1 接口用途

删除指定 Function 并清理相关运行时资源。若 Function 关联了工作区源文件，会从源文件中移除该函数的 AST 节点（若文件中还有其他函数则保留其他函数），并删除内存注册表缓存。调用前需知道 Function ID。删除后返回 204 No Content。

#### 3.16.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（DELETE 请求）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| func_id | string | 是 | path | Function ID |

#### 3.16.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.16.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 无（204 No Content）|null|

#### 3.16.5 出参示例

**正确**
响应体：无（HTTP 204）

**错误**
响应体：
```json
{
    "detail": "函数不存在"
}
```

---

### 3.17 POST http://ip:port/api/v1/functions/{func_id}/test — 测试 Function

#### 3.17.1 接口用途

在沙箱环境中测试执行 Function，支持 simulation 模式拦截写操作。调用前需知道 Function ID。执行过程不实际提交写操作，仅返回模拟结果。用于验证 Function 逻辑的正确性。返回执行结果、耗时和可能的写操作请求。

#### 3.17.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| params | object | 否 | body | 测试参数，键值对，用于传递给 Function，默认 {} |

#### 3.17.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "params": {
        "price": 100.00,
        "quantity": 5
    }
}
```

#### 3.17.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码|string|
| returnMsg | 接口调用结果描述|string|
| data | 业务数据|object|
| data.success | 执行是否成功|boolean|
| data.result | 执行结果，Function 返回值|any|
| data.error | 错误信息，成功时为 null|string|
| data.execution_ms | 执行耗时（毫秒）|float|
| data.outcome | 执行结果类型：normal、simulated|string|
| data.simulated | 是否为模拟执行（simulation 模式下为 true）|boolean|
| data.requested_write | 请求的写操作，包含 entity_name、entity_id、record_id、updates，无则为 null|object|
| data.execution_complete | 执行是否完成，requested_write 为空时为 true|boolean|

#### 3.17.5 出参示例

**正确**
响应体：
```json
{
    "success": true,
    "result": 500.00,
    "error": null,
    "execution_ms": 2.5,
    "outcome": null,
    "simulated": false,
    "requested_write": null,
    "execution_complete": true
}
```

**错误**
响应体：
```json
{
    "success": false,
    "result": null,
    "error": "缺少必填参数：price",
    "execution_ms": 0.1,
    "outcome": null,
    "simulated": false,
    "requested_write": null,
    "execution_complete": true
}
```

---

### 3.18 POST http://ip:port/api/v1/functions/{func_id}/workspace — 打开 Function 工作区

#### 3.18.1 接口用途

为 Python 类型的 Function 创建工作区目录并生成模板代码。调用前需确保 callable_name 为有效 Python 标识符。创建工作区后返回文件夹路径和 code-server 端口，前端可拼接编辑器 URL。若工作区已存在则直接返回路径。自动触发 FunctionWatcher 扫描并注册函数。

#### 3.18.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无（POST 请求，无请求体）

**Path 参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| func_id | string | 是 | path | Function ID |

#### 3.18.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL path/query 传递）

#### 3.18.4 出参说明

同 3.11.4 出参说明

#### 3.18.5 出参示例

**正确**
响应体：
```json
{
    "folder": "/Users/zhaoxiaoxuan/Downloads/github_code/ontology/workspace/calc_total",
    "port": 8443,
    "public_url": "",
    "registration_error": null
}
```

**错误**
响应体：
```json
{
    "detail": "工作区函数的 callable_name 必须为有效 Python 标识符"
}
```

---

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。

- 〔高风险·需人工补充〕认证方式：第 2 节提到 Bearer JWT Token，但具体的 JWT 签名算法、密钥管理策略、Token 刷新机制需要从 app/core/security.py 和 app/core/deps.py 进一步确认
- 〔未知〕code-server 的具体部署方式和公网访问配置：第 3.11 和 3.18 节提到的 CODE_SERVER_PUBLIC_URL 配置项，需要根据实际部署环境填写

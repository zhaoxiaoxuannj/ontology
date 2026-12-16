---
capability_id: data-ingestion
capability_name: 数据接入与管理
api_type: rest
endpoint_count: 15
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限（如认证方式）的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 Spring 注解示例为主示例；非 Java 项目请替换为等价物（如 Express router、Django views/urls、Go gin handler、FastAPI router）。 -->

# 接口画像：数据接入与管理

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/api/v1/connections | REST | GET | 查询连接列表，支持按类型、类别、状态和关键词过滤 |
| http://ip:port/api/v1/connections/_capabilities | REST | GET | 获取连接器能力矩阵，返回各类别支持的连接器类型 |
| http://ip:port/api/v1/connections/{conn_id} | REST | GET | 查询单个连接的详细信息 |
| http://ip:port/api/v1/connections/{conn_id}/credential-mask | REST | GET | 获取遮罩后的凭据，用于编辑表单回显 |
| http://ip:port/api/v1/connections | REST | POST | 创建新的数据源连接，凭据经加密存储 |
| http://ip:port/api/v1/connections/{conn_id} | REST | PUT | 更新连接配置信息 |
| http://ip:port/api/v1/connections/{conn_id} | REST | DELETE | 删除连接，若有资产引用则阻止删除 |
| http://ip:port/api/v1/connections/{conn_id}/test | REST | POST | 测试连接连通性 |
| http://ip:port/api/v1/connections/{conn_id}/toggle | REST | POST | 切换连接的启用/禁用状态 |
| http://ip:port/api/v1/connections/{conn_id}/databases | REST | GET | 列出数据库连接中的所有数据库 |
| http://ip:port/api/v1/connections/{conn_id}/tables | REST | GET | 列出指定数据库中的所有表 |
| http://ip:port/api/v1/connections/{conn_id}/tables/{table_name}/schema | REST | GET | 获取指定表的列结构信息 |
| http://ip:port/api/v1/connections/{conn_id}/objects | REST | GET | 列出对象存储中的对象 |
| http://ip:port/api/v1/connections/{conn_id}/paths | REST | GET | 列出文件传输路径下的目录内容 |
| http://ip:port/api/v1/connections/{conn_id}/topics | REST | GET | 列出消息队列中的所有主题 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json
- **认证方式**：〔高风险·需人工补充〕从代码中可见使用 `require_user` 和 `require_platform_access` 依赖注入进行认证，但具体认证机制（JWT/OAuth/API Key）需从 auth 模块确认
- **返回值包装**：无统一包装，直接返回业务对象或 Pydantic Schema
- **日期格式**：ISO 8601 格式（datetime 对象自动序列化）
- **示例地址格式**：http://ip:port/api/v1/<接口路径>

## 3. 接口详述

### 3.1 GET http://ip:port/api/v1/connections — 查询连接列表

#### 3.1.1 接口用途

查询系统中已注册的数据源连接列表。支持按连接器类型、类别、状态和关键词进行过滤。调用前无需特殊前置条件。返回连接的基本信息和当前状态。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| type | string | 否 | query | 连接器类型过滤，如 mysql、postgresql、s3 |
| category | string | 否 | query | 连接器类别过滤，可选值：database、object_storage、file_transfer、message_queue、api |
| status | string | 否 | query | 连接状态过滤，如 active、inactive |
| q | string | 否 | query | 关键词搜索，匹配连接名称 |

#### 3.1.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL query 传递）

#### 3.1.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 接口调用结果状态码，可能值：200（成功）、404（未找到）、500（失败） | string |
| returnMsg | 接口调用结果描述 | string |
| data | 连接列表数组 | array |
| data[].id | 连接唯一标识 | string |
| data[].name | 连接名称 | string |
| data[].category | 连接类别：database/object_storage/file_transfer/message_queue/api | string |
| data[].type | 连接器类型：mysql/postgresql/oracle/sqlserver/clickhouse/s3/kafka/http_api等 | string |
| data[].host | 主机地址 | string |
| data[].port | 端口号 | int |
| data[].database | 数据库名称 | string |
| data[].params | 额外连接参数 | object |
| data[].writable | 是否可写 | boolean |
| data[].pool_size | 连接池大小 | int |
| data[].rate_limit_qps | QPS限流值 | int |
| data[].description | 连接描述 | string |
| data[].status | 连接状态：active/inactive/error | string |
| data[].enabled | 是否启用 | boolean |
| data[].last_test_at | 最后测试时间 | datetime |
| data[].last_test_ok | 最后测试是否成功 | boolean |
| data[].last_test_message | 最后测试消息 | string |
| data[].created_at | 创建时间 | datetime |
| data[].updated_at | 更新时间 | datetime |

#### 3.1.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "conn-mysql-001",
        "name": "生产MySQL",
        "category": "database",
        "type": "mysql",
        "host": "db-server.example.com",
        "port": 3306,
        "database": "production_db",
        "params": {"charset": "utf8mb4"},
        "writable": true,
        "pool_size": 4,
        "rate_limit_qps": 20,
        "description": "生产环境主数据库",
        "status": "active",
        "enabled": true,
        "last_test_at": "2026-12-15T10:30:00",
        "last_test_ok": true,
        "last_test_message": null,
        "created_at": "2026-11-01T08:00:00",
        "updated_at": "2026-12-15T10:30:00"
    }
]
```

**错误**
响应体：
```json
{
    "detail": "认证失败：无效的Token"
}
```

---

### 3.2 POST http://ip:port/api/v1/connections — 创建连接

#### 3.2.1 接口用途

创建新的数据源连接配置。系统会对提供的凭据进行加密存储（明文不入库），并可选择性地测试连通性。调用前需准备目标数据源的访问凭据。创建成功后返回连接详情，状态默认为 inactive，需手动测试后激活。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 是 | body | 连接名称，最大128字符 |
| category | string | 否 | body | 连接类别，可选值：database、object_storage、file_transfer、message_queue、api |
| type | string | 是 | body | 连接器类型，如 mysql、postgresql、s3、kafka |
| host | string | 否 | body | 主机地址，默认为空字符串 |
| port | int | 否 | body | 端口号，默认为0 |
| database | string | 否 | body | 数据库名称，默认为空字符串 |
| username | string | 否 | body | 用户名，默认为空字符串 |
| password | string | 否 | body | 密码，经加密后存储，默认为空字符串 |
| params | object | 否 | body | 额外连接参数，如 {"charset": "utf8mb4"} |
| credential | object | 否 | body | 完整凭据对象，优先级高于单独字段 |
| writable | boolean | 否 | body | 是否可写，默认false |
| pool_size | int | 否 | body | 连接池大小，默认4 |
| rate_limit_qps | int | 否 | body | QPS限流值，默认20 |
| description | string | 否 | body | 连接描述 |

#### 3.2.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "测试MySQL连接",
    "category": "database",
    "type": "mysql",
    "host": "db-server.example.com",
    "port": 3306,
    "database": "test_db",
    "username": "root",
    "password": "secret123",
    "params": {"charset": "utf8mb4"},
    "writable": true,
    "pool_size": 4,
    "rate_limit_qps": 20,
    "description": "测试环境MySQL数据库"
}
```

#### 3.2.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 新创建的连接ID | string |
| name | 连接名称 | string |
| category | 连接类别 | string |
| type | 连接器类型 | string |
| host | 主机地址 | string |
| port | 端口号 | int |
| database | 数据库名称 | string |
| params | 额外参数 | object |
| writable | 是否可写 | boolean |
| pool_size | 连接池大小 | int |
| rate_limit_qps | QPS限流值 | int |
| description | 描述 | string |
| status | 连接状态 | string |
| enabled | 是否启用 | boolean |
| last_test_at | 最后测试时间，可能为null | datetime |
| last_test_ok | 最后测试结果，可能为null | boolean |
| last_test_message | 测试消息，可能为null | string |
| created_at | 创建时间 | datetime |
| updated_at | 更新时间 | datetime |

#### 3.2.5 出参示例

**正确**
响应体：
```json
{
    "id": "conn-mysql-002",
    "name": "测试MySQL连接",
    "category": "database",
    "type": "mysql",
    "host": "db-server.example.com",
    "port": 3306,
    "database": "test_db",
    "params": {"charset": "utf8mb4"},
    "writable": true,
    "pool_size": 4,
    "rate_limit_qps": 20,
    "description": "测试环境MySQL数据库",
    "status": "inactive",
    "enabled": true,
    "last_test_at": null,
    "last_test_ok": null,
    "last_test_message": null,
    "created_at": "2026-12-15T14:20:00",
    "updated_at": "2026-12-15T14:20:00"
}
```

**错误**
响应体：
```json
{
    "detail": "连接器类型 'invalid_type' 不支持"
}
```

---

### 3.3 POST http://ip:port/api/v1/connections/{conn_id}/test — 测试连接

#### 3.3.1 接口用途

测试指定连接的连通性。系统会从加密存储中取出凭据，建立物理连接并执行轻量级探测操作。调用前需确保连接已创建。测试完成后更新 last_test_at、last_test_ok 和 last_test_message 字段。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无请求体参数，连接ID通过URL路径传递。

#### 3.3.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.3.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| success | 测试是否成功 | boolean |
| message | 测试结果消息，成功时为"连接成功"，失败时包含错误详情 | string |
| latency_ms | 连接延迟毫秒数，可能为null | int |

#### 3.3.5 出参示例

**正确**
响应体：
```json
{
    "success": true,
    "message": "连接成功",
    "latency_ms": 45
}
```

**错误**
响应体：
```json
{
    "success": false,
    "message": "Connection refused: db-server.example.com:3306",
    "latency_ms": 3002
}
```

---

### 3.4 GET http://ip:port/api/v1/connections/{conn_id}/tables — 列出表

#### 3.4.1 接口用途

列出指定数据库连接中的所有表名。对于数据库类连接，可选择性地指定数据库名称。调用前需确保连接已测试通过且状态为 active。返回标准化的表名列表。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| conn_id | string | 是 | path | 连接ID |
| database | string | 否 | query | 数据库名称，不传则使用连接配置的默认库 |

#### 3.4.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.4.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| returnCode | 状态码 | string |
| returnMsg | 描述 | string |
| data | 表名列表数组 | array |
| data[] | 表名字符串 | string |

#### 3.4.5 出参示例

**正确**
响应体：
```json
["users", "orders", "products", "inventory"]
```

**错误**
响应体：
```json
{
    "detail": "连接不存在"
}
```

---

### 3.5 POST http://ip:port/api/v1/assets — 注册资产

#### 3.5.1 接口用途

注册新的结构化资产（表或SQL视图）到资产目录。系统会连接到数据源获取Schema快照、主键信息和列元数据。调用前需确保 Connection 已存在且可用。注册成功后资产状态为 active，可用于后续的对象绑定和数据查询。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 是 | body | 资产名称，最大128字符 |
| alias | string | 否 | body | 资产别名，用于显示 |
| kind | string | 是 | body | 资产类型，可选值：table、sql_view、document |
| connection_id | string | 否 | body | 关联的连接ID，结构化资产必填 |
| locator | object | 是 | body | 定位器对象，table类型需包含 {"table": "表名"}，sql_view需包含 {"view_sql": "SELECT...", "dependencies": ["表1","表2"]} |
| description | string | 否 | body | 资产描述 |
| domain | string | 否 | body | 业务域标签 |
| tags | array | 否 | body | 标签数组，默认空数组 |
| owner | string | 否 | body | 资产负责人 |
| sensitivity_tags | object | 否 | body | 敏感度标签，如 {"level": "high", "categories": ["PII"]} |
| refresh_policy | string | 否 | body | 刷新策略，可选值：on_demand、hourly、daily，默认on_demand |
| cache_ttl_seconds | int | 否 | body | 缓存TTL秒数，默认0表示不缓存 |

#### 3.5.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "用户表",
    "alias": "Users",
    "kind": "table",
    "connection_id": "conn-mysql-001",
    "locator": {"table": "users"},
    "description": "系统用户基础信息表",
    "domain": "user_management",
    "tags": ["core", "user"],
    "owner": "张三",
    "sensitivity_tags": {"level": "medium", "categories": ["PII"]},
    "refresh_policy": "daily",
    "cache_ttl_seconds": 3600
}
```

#### 3.5.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 资产ID | string |
| name | 资产名称 | string |
| alias | 别名，可能为null | string |
| description | 描述，可能为null | string |
| kind | 资产类型 | string |
| connection_id | 连接ID，可能为null | string |
| locator | 定位器对象 | object |
| schema_snapshot | Schema快照数组，包含列名、类型、是否主键等，可能为null | array |
| schema_synced_at | Schema同步时间，可能为null | datetime |
| primary_key | 主键列名数组，可能为null | array |
| profile | 数据画像统计，可能为null | object |
| document_source_type | 文档来源类型，仅document类型有值，可能为null | string |
| parsed_summary | 解析摘要，可能为null | string |
| embedding_index_ref | 向量索引引用，可能为null | string |
| refresh_policy | 刷新策略 | string |
| cache_ttl_seconds | 缓存TTL | int |
| sensitivity_tags | 敏感度标签，可能为null | object |
| domain | 业务域，可能为null | string |
| tags | 标签数组，可能为null | array |
| owner | 负责人，可能为null | string |
| status | 状态：active/deprecated | string |
| legacy_datasource_id | 遗留数据源ID，兼容旧版，可能为null | string |
| legacy_business_document_id | 遗留业务文档ID，兼容旧版，可能为null | string |
| created_at | 创建时间 | datetime |
| updated_at | 更新时间 | datetime |

#### 3.5.5 出参示例

**正确**
响应体：
```json
{
    "id": "asset-users-001",
    "name": "用户表",
    "alias": "Users",
    "description": "系统用户基础信息表",
    "kind": "table",
    "connection_id": "conn-mysql-001",
    "locator": {"table": "users"},
    "schema_snapshot": [
        {"name": "id", "type": "INT", "nullable": false, "primary_key": true},
        {"name": "username", "type": "VARCHAR(64)", "nullable": false, "primary_key": false},
        {"name": "email", "type": "VARCHAR(128)", "nullable": true, "primary_key": false},
        {"name": "created_at", "type": "DATETIME", "nullable": false, "primary_key": false}
    ],
    "schema_synced_at": "2026-12-15T14:25:00",
    "primary_key": ["id"],
    "profile": null,
    "document_source_type": null,
    "parsed_summary": null,
    "embedding_index_ref": null,
    "refresh_policy": "daily",
    "cache_ttl_seconds": 3600,
    "sensitivity_tags": {"level": "medium", "categories": ["PII"]},
    "domain": "user_management",
    "tags": ["core", "user"],
    "owner": "张三",
    "status": "active",
    "legacy_datasource_id": null,
    "legacy_business_document_id": null,
    "created_at": "2026-12-15T14:25:00",
    "updated_at": "2026-12-15T14:25:00"
}
```

**错误**
响应体：
```json
{
    "detail": "连接不存在"
}
```

---

### 3.6 POST http://ip:port/api/v1/assets/document/upload — 上传文档资产

#### 3.6.1 接口用途

上传文件并将其注册为文档资产。系统会将文件存储到MinIO对象存储，解析文件摘要（文本取前N行，Excel读取sheet名），并创建Asset记录。调用前需准备要上传的文件。文件大小受 storage.max_upload_mb 限制。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | multipart/form-data |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| file | file | 是 | form | 要上传的文件 |
| name | string | 否 | form | 资产名称，默认使用文件名 |
| description | string | 否 | form | 资产描述 |
| domain | string | 否 | form | 业务域标签 |
| tags | string | 否 | form | 标签，JSON字符串或逗号分隔，如 ["tag1","tag2"] 或 "tag1,tag2" |

#### 3.6.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW
```

请求体：multipart表单数据

#### 3.6.4 出参说明

同 3.5.4 AssetDetail 结构

#### 3.6.5 出参示例

**正确**
响应体：
```json
{
    "id": "asset-doc-001",
    "name": "用户手册.pdf",
    "alias": null,
    "description": "产品用户使用手册",
    "kind": "document",
    "connection_id": null,
    "locator": {"source_type": "file", "file_path": "minio://bucket/docs/user_manual.pdf"},
    "schema_snapshot": null,
    "schema_synced_at": null,
    "primary_key": null,
    "profile": null,
    "document_source_type": "file",
    "parsed_summary": "第一章 产品介绍\n第二章 快速入门\n第三章 功能详解",
    "embedding_index_ref": null,
    "refresh_policy": "on_demand",
    "cache_ttl_seconds": 0,
    "sensitivity_tags": null,
    "domain": "documentation",
    "tags": ["manual", "pdf"],
    "owner": null,
    "status": "active",
    "legacy_datasource_id": null,
    "legacy_business_document_id": null,
    "created_at": "2026-12-15T14:30:00",
    "updated_at": "2026-12-15T14:30:00"
}
```

**错误**
响应体：
```json
{
    "detail": "文件超过 storage.max_upload_mb 限制"
}
```

---

### 3.7 POST http://ip:port/api/v1/assets/document/oss — 注册OSS文档资产

#### 3.7.1 接口用途

注册外部OSS（对象存储）中的文件为文档资产。系统会存储外部指针而非复制文件，拉取文件抽样（限50KB）生成摘要，并将敏感凭据（access_key/secret_key）加密存储。调用前需准备OSS访问凭据和文件路径。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 是 | body | 资产名称 |
| endpoint | string | 是 | body | OSS端点URL，如 https://oss-cn-hangzhou.aliyuncs.com |
| bucket | string | 是 | body | Bucket名称 |
| access_key | string | 是 | body | 访问密钥，经加密存储 |
| secret_key | string | 是 | body | 秘密密钥，经加密存储 |
| prefix | string | 否 | body | 文件前缀路径，默认空字符串 |
| description | string | 否 | body | 资产描述 |
| domain | string | 否 | body | 业务域标签 |
| tags | array | 否 | body | 标签数组，默认空数组 |

#### 3.7.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "销售报表OSS",
    "endpoint": "https://oss-cn-hangzhou.aliyuncs.com",
    "bucket": "company-reports",
    "access_key": "LTAI5tXXXXXX",
    "secret_key": "xxxxxxxxxxxxxxxxxxxx",
    "prefix": "sales/2026/",
    "description": "2026年销售报表存储",
    "domain": "sales",
    "tags": ["report", "sales"]
}
```

#### 3.7.4 出参说明

同 3.5.4 AssetDetail 结构，其中 document_source_type="oss"

#### 3.7.5 出参示例

**正确**
响应体：
```json
{
    "id": "asset-oss-001",
    "name": "销售报表OSS",
    "alias": null,
    "description": "2026年销售报表存储",
    "kind": "document",
    "connection_id": null,
    "locator": {"source_type": "oss", "endpoint": "https://oss-cn-hangzhou.aliyuncs.com", "bucket": "company-reports", "prefix": "sales/2026/"},
    "schema_snapshot": null,
    "schema_synced_at": null,
    "primary_key": null,
    "profile": null,
    "document_source_type": "oss",
    "parsed_summary": "文件名: Q1_sales.xlsx\nSheet1: 一月销售\nSheet2: 二月销售",
    "embedding_index_ref": null,
    "refresh_policy": "on_demand",
    "cache_ttl_seconds": 0,
    "sensitivity_tags": null,
    "domain": "sales",
    "tags": ["report", "sales"],
    "owner": null,
    "status": "active",
    "legacy_datasource_id": null,
    "legacy_business_document_id": null,
    "created_at": "2026-12-15T14:35:00",
    "updated_at": "2026-12-15T14:35:00"
}
```

**错误**
响应体：
```json
{
    "detail": "OSS连接失败: InvalidAccessKeyId"
}
```

---

### 3.8 POST http://ip:port/api/v1/object-bindings — 创建对象绑定

#### 3.8.1 接口用途

创建本体对象（OntologyEntity）与物理资产（Asset）的强类型映射。支持三种角色：primary（主数据源，一个Entity只能有一个active primary）、enrichment（补充数据源）、document_evidence（文档证据）。调用前需确保 OntologyEntity 和 Asset 均已存在。创建成功后会触发兼容期反写和血缘事件。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| object_type_id | string | 是 | body | 本体对象类型ID |
| asset_id | string | 是 | body | 资产ID |
| role | string | 否 | body | 绑定角色，可选值：primary、enrichment、document_evidence，默认primary |
| field_mappings | array | 否 | body | 字段映射数组，默认空数组 |
| field_mappings[].attribute_id | string | 是 | body | 本体属性ID |
| field_mappings[].source_column | string | 是 | body | 源列名 |
| field_mappings[].transform | string | 否 | body | 转换函数，如 uppercase、lowercase |
| id_column | string | 否 | body | 主键列名，用于多源融合时的关联 |
| filter_expr | string | 否 | body | 过滤表达式，如 "status='active'" |
| primary_source_column | string | 否 | body | 主数据源关联列，用于join验证 |
| enrichment_source_column | string | 否 | body | 补充数据源关联列，用于join验证 |

#### 3.8.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "object_type_id": "entity-user-001",
    "asset_id": "asset-users-001",
    "role": "primary",
    "field_mappings": [
        {"attribute_id": "attr-user-id", "source_column": "id"},
        {"attribute_id": "attr-username", "source_column": "username"},
        {"attribute_id": "attr-email", "source_column": "email"}
    ],
    "id_column": "id",
    "filter_expr": null,
    "primary_source_column": "id",
    "enrichment_source_column": null
}
```

#### 3.8.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 绑定ID | string |
| object_type_id | 本体对象类型ID | string |
| asset_id | 资产ID | string |
| role | 绑定角色 | string |
| field_mappings | 字段映射数组 | array |
| field_mappings[].attribute_id | 属性ID | string |
| field_mappings[].source_column | 源列名 | string |
| field_mappings[].transform | 转换函数，可能为null | string |
| id_column | 主键列名，可能为null | string |
| filter_expr | 过滤表达式，可能为null | string |
| primary_source_column | 主数据源关联列，可能为null | string |
| enrichment_source_column | 补充数据源关联列，可能为null | string |
| status | 绑定状态：active/needs_review | string |
| review_reason | 审核原因，可能为null | string |
| created_at | 创建时间 | datetime |
| updated_at | 更新时间 | datetime |

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "id": "binding-001",
    "object_type_id": "entity-user-001",
    "asset_id": "asset-users-001",
    "role": "primary",
    "field_mappings": [
        {"attribute_id": "attr-user-id", "source_column": "id", "transform": null},
        {"attribute_id": "attr-username", "source_column": "username", "transform": null},
        {"attribute_id": "attr-email", "source_column": "email", "transform": null}
    ],
    "id_column": "id",
    "filter_expr": null,
    "primary_source_column": "id",
    "enrichment_source_column": null,
    "status": "active",
    "review_reason": null,
    "created_at": "2026-12-15T14:40:00",
    "updated_at": "2026-12-15T14:40:00"
}
```

**错误**
响应体：
```json
{
    "detail": "已存在同 (object_type_id, asset_id, role) 的 binding，请改用更新"
}
```

---

### 3.9 POST http://ip:port/api/v1/probes/row_count — 执行行数探针

#### 3.9.1 接口用途

对指定的结构化资产执行行数统计探针。系统会构建并执行 "SELECT COUNT(*) AS n FROM <table>" SQL语句，记录结果到 quality_metrics 表。调用前需确保资产为 table 或 sql_view 类型且状态为 active。用于监控数据量变化趋势。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| asset_id | string | 是 | body | 资产ID |
| column | string | 否 | body | 列名，row_count探针不需要此字段 |
| threshold | float | 否 | body | 阈值，用于判断是否异常 |

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "asset_id": "asset-users-001",
    "column": null,
    "threshold": null
}
```

#### 3.9.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 质量指标ID | string |
| asset_id | 资产ID | string |
| kind | 探针类型：row_count | string |
| column_name | 列名，可能为null | string |
| value_numeric | 数值结果，如行数 | float |
| value_text | 文本结果，可能为null | string |
| threshold | 阈值，可能为null | float |
| severity | 严重程度：healthy/warning/failure | string |
| measured_at | 测量时间 | datetime |

#### 3.9.5 出参示例

**正确**
响应体：
```json
{
    "id": "metric-001",
    "asset_id": "asset-users-001",
    "kind": "row_count",
    "column_name": null,
    "value_numeric": 15234.0,
    "value_text": null,
    "threshold": null,
    "severity": "healthy",
    "measured_at": "2026-12-15T14:45:00"
}
```

**错误**
响应体：
```json
{
    "detail": "资产不存在"
}
```

---

### 3.10 POST http://ip:port/api/v1/quality/rules — 创建质量规则

#### 3.10.1 接口用途

在资产上配置Palantir Foundry风格的质量规则。支持的规则类型包括：freshness（新鲜度）、row_count_min/max（行数上下限）、null_ratio_max（空值率上限）、pk_uniqueness（主键唯一性）、schema_stable（Schema稳定性）。调用前需确保资产存在且为结构化类型。规则创建后默认为启用状态。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| asset_id | string | 是 | body | 资产ID |
| name | string | 是 | body | 规则名称 |
| kind | string | 是 | body | 规则类型，可选值：freshness、row_count_min、row_count_max、null_ratio_max、pk_uniqueness、schema_stable |
| column_name | string | 条件 | body | 列名，freshness/null_ratio_max/pk_uniqueness规则必填 |
| params | object | 否 | body | 规则参数，不同规则有不同默认值 |
| severity | string | 否 | body | 严重程度，可选值：warning、failure，默认warning |
| description | string | 否 | body | 规则描述 |

#### 3.10.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "asset_id": "asset-users-001",
    "name": "用户表数据新鲜度",
    "kind": "freshness",
    "column_name": "updated_at",
    "params": {"max_age_seconds": 86400},
    "severity": "warning",
    "description": "确保用户表数据在24小时内有更新"
}
```

#### 3.10.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 规则ID | string |
| asset_id | 资产ID | string |
| name | 规则名称 | string |
| kind | 规则类型 | string |
| column_name | 列名，可能为null | string |
| params | 规则参数对象 | object |
| severity | 严重程度 | string |
| enabled | 是否启用 | boolean |
| description | 描述，可能为null | string |
| created_at | 创建时间 | datetime |
| updated_at | 更新时间 | datetime |

#### 3.10.5 出参示例

**正确**
响应体：
```json
{
    "id": "rule-freshness-001",
    "asset_id": "asset-users-001",
    "name": "用户表数据新鲜度",
    "kind": "freshness",
    "column_name": "updated_at",
    "params": {"max_age_seconds": 86400},
    "severity": "warning",
    "enabled": true,
    "description": "确保用户表数据在24小时内有更新",
    "created_at": "2026-12-15T14:50:00",
    "updated_at": "2026-12-15T14:50:00"
}
```

**错误**
响应体：
```json
{
    "detail": "规则 freshness 必须指定 column_name"
}
```

---

### 3.11 POST http://ip:port/api/v1/quality/rules/{rule_id}/evaluate — 评估规则

#### 3.11.1 接口用途

执行单个质量规则的评估。系统会根据规则类型构建探针SQL，执行查询并计算实际值与阈值的比较结果，写入 HealthStatus 留痕。调用前需确保规则已创建且处于启用状态。每次评估都会生成一条新的 HealthStatus 记录。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无请求体参数，规则ID通过URL路径传递。

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.11.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 健康状态ID | string |
| rule_id | 规则ID | string |
| asset_id | 资产ID | string |
| status | 状态：healthy/warning/failure/unknown | string |
| value_numeric | 数值结果 | float |
| message | 消息描述，可能为null | string |
| ran_at | 评估时间 | datetime |

#### 3.11.5 出参示例

**正确**
响应体：
```json
{
    "id": "health-001",
    "rule_id": "rule-freshness-001",
    "asset_id": "asset-users-001",
    "status": "warning",
    "value_numeric": 95400.0,
    "message": "数据已超过24小时未更新，当前延迟26.5小时",
    "ran_at": "2026-12-15T14:55:00"
}
```

**错误**
响应体：
```json
{
    "detail": "规则不存在"
}
```

---

### 3.12 GET http://ip:port/api/v1/quality/health/overview — 健康度总览

#### 3.12.1 接口用途

获取所有配置了质量规则的资产的全局健康度总览。返回每个资产的聚合状态（取所有启用规则的最差状态）、规则数量和按状态分布的统计。用于快速识别高风险资产。调用前无需特殊前置条件。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无请求体参数。

#### 3.12.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.12.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| asset_id | 资产ID | string |
| asset_name | 资产名称或别名 | string |
| asset_kind | 资产类型 | string |
| domain | 业务域，可能为null | string |
| status | 聚合状态：healthy/warning/failure/unknown | string |
| rule_count | 规则数量 | int |
| by_status | 按状态分布的对象，如 {"healthy": 3, "warning": 1} | object |

#### 3.12.5 出参示例

**正确**
响应体：
```json
[
    {
        "asset_id": "asset-orders-001",
        "asset_name": "订单表",
        "asset_kind": "table",
        "domain": "sales",
        "status": "failure",
        "rule_count": 5,
        "by_status": {"healthy": 3, "warning": 1, "failure": 1}
    },
    {
        "asset_id": "asset-users-001",
        "asset_name": "用户表",
        "asset_kind": "table",
        "domain": "user_management",
        "status": "warning",
        "rule_count": 4,
        "by_status": {"healthy": 3, "warning": 1}
    },
    {
        "asset_id": "asset-products-001",
        "asset_name": "商品表",
        "asset_kind": "table",
        "domain": "inventory",
        "status": "healthy",
        "rule_count": 3,
        "by_status": {"healthy": 3}
    }
]
```

**错误**
响应体：
```json
[]
```

---

### 3.13 GET http://ip:port/api/v1/lineage/overview — 全局血缘概览

#### 3.13.1 接口用途

获取全局血缘大图，包含所有非废弃的血缘边及其涉及的节点元数据。血缘边包括 Asset → ObjectType（通过绑定）和 ObjectType → Action（通过执行）。用于前端绘制完整的血缘关系图。调用前无需特殊前置条件。

#### 3.13.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无请求体参数。

#### 3.13.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.13.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| nodes | 节点数组 | array |
| nodes[].kind | 节点类型：asset/object_type/action | string |
| nodes[].id | 节点ID | string |
| nodes[].label | 节点标签（名称） | string |
| nodes[].sub_label | 子标签（类型或描述） | string |
| nodes[].extra | 额外元数据，可能为null | object |
| edges | 边数组 | array |
| edges[].source | 源节点对象 | object |
| edges[].source.kind | 源节点类型 | string |
| edges[].source.id | 源节点ID | string |
| edges[].target | 目标节点对象 | object |
| edges[].target.kind | 目标节点类型 | string |
| edges[].target.id | 目标节点ID | string |
| edges[].relation | 关系类型：binds_to/reads/writes | string |
| edges[].via_module | 来源模块，可能为null | string |
| edges[].via_purpose | 用途描述，可能为null | string |
| edges[].weight | 权重，重复emit时累加 | int |

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "nodes": [
        {"kind": "asset", "id": "asset-users-001", "label": "用户表", "sub_label": "table", "extra": null},
        {"kind": "object_type", "id": "entity-user-001", "label": "用户实体", "sub_label": "OntologyEntity", "extra": null},
        {"kind": "action", "id": "action-export-users", "label": "导出用户", "sub_label": "EntityAction", "extra": null}
    ],
    "edges": [
        {
            "source": {"kind": "asset", "id": "asset-users-001"},
            "target": {"kind": "object_type", "id": "entity-user-001"},
            "relation": "binds_to",
            "via_module": "binding",
            "via_purpose": null,
            "weight": 1
        },
        {
            "source": {"kind": "object_type", "id": "entity-user-001"},
            "target": {"kind": "action", "id": "action-export-users"},
            "relation": "reads",
            "via_module": "execution",
            "via_purpose": "export",
            "weight": 3
        }
    ]
}
```

**错误**
响应体：
```json
{
    "nodes": [],
    "edges": []
}
```

---

### 3.14 GET http://ip:port/api/v1/lineage — 查询血缘关系

#### 3.14.1 接口用途

查询指定资产或对象类型的血缘关系图，支持指定深度（1-5层）。可以追溯上游数据源或下游使用情况。调用时需传入 asset_id 或 object_type_id 其中之一。用于影响分析和变更管理。

#### 3.14.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| asset_id | string | 条件 | query | 资产ID，与 object_type_id 二选一 |
| object_type_id | string | 条件 | query | 对象类型ID，与 asset_id 二选一 |
| depth | int | 否 | query | 查询深度，范围1-5，默认2 |

#### 3.14.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.14.4 出参说明

同 3.13.4 LineageGraph 结构

#### 3.14.5 出参示例

**正确**
响应体：
```json
{
    "nodes": [
        {"kind": "asset", "id": "asset-users-001", "label": "用户表", "sub_label": "table", "extra": null},
        {"kind": "object_type", "id": "entity-user-001", "label": "用户实体", "sub_label": "OntologyEntity", "extra": null}
    ],
    "edges": [
        {
            "source": {"kind": "asset", "id": "asset-users-001"},
            "target": {"kind": "object_type", "id": "entity-user-001"},
            "relation": "binds_to",
            "via_module": "binding",
            "via_purpose": null,
            "weight": 1
        }
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "asset_id 与 object_type_id 二选一"
}
```

---

### 3.15 GET http://ip:port/api/v1/quality/dashboard — 质量仪表盘

#### 3.15.1 接口用途

获取质量仪表盘的综合数据，包括整体评分、各实体的质量卡片、7天趋势和最近的问题列表。用于管理层快速了解平台数据质量状况。调用前无需特殊前置条件。

#### 3.15.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

无请求体参数。

#### 3.15.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.15.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| overall_score | 整体评分（0-100） | int |
| summary | 按状态汇总的对象，如 {"healthy": 10, "warning": 3, "failure": 1, "unknown": 2} | object |
| entities | 实体质量卡片数组 | array |
| entities[].entity_id | 实体ID | string |
| entities[].entity_name | 实体名称 | string |
| entities[].score | 实体评分（0-100） | int |
| entities[].dimensions | 维度状态对象，如 {"null_ratio": "healthy", "pk_uniqueness": "warning"} | object |
| entities[].rule_count | 规则数量 | int |
| entities[].pass_count | 通过的规则数量 | int |
| trend | 7天趋势数组 | array |
| trend[].date | 日期（YYYY-MM-DD） | string |
| trend[].score | 当天评分 | int |
| trend[].evaluated_rules | 当天评估的规则数 | int |
| recent_issues | 最近问题列表（最多20条） | array |
| recent_issues[].id | 问题ID | string |
| recent_issues[].entity_name | 实体名称 | string |
| recent_issues[].asset_name | 资产名称 | string |
| recent_issues[].rule_kind | 规则类型 | string |
| recent_issues[].column_name | 列名，可能为null | string |
| recent_issues[].severity | 严重程度：warning/failure | string |
| recent_issues[].value | 实际值 | float |
| recent_issues[].threshold | 阈值，可能为null | float |
| recent_issues[].message | 问题消息 | string |
| recent_issues[].occurred_at | 发生时间 | datetime |

#### 3.15.5 出参示例

**正确**
响应体：
```json
{
    "overall_score": 85,
    "summary": {"healthy": 10, "warning": 3, "failure": 1, "unknown": 2},
    "entities": [
        {
            "entity_id": "entity-user-001",
            "entity_name": "用户实体",
            "score": 75,
            "dimensions": {"null_ratio": "healthy", "pk_uniqueness": "healthy", "freshness": "warning", "row_count": "healthy", "schema": "healthy"},
            "rule_count": 5,
            "pass_count": 4
        },
        {
            "entity_id": "entity-order-001",
            "entity_name": "订单实体",
            "score": 90,
            "dimensions": {"null_ratio": "healthy", "pk_uniqueness": "healthy", "freshness": "healthy", "row_count": "healthy", "schema": "healthy"},
            "rule_count": 4,
            "pass_count": 4
        }
    ],
    "trend": [
        {"date": "2026-12-09", "score": 82, "evaluated_rules": 15},
        {"date": "2026-12-10", "score": 84, "evaluated_rules": 16},
        {"date": "2026-12-11", "score": 83, "evaluated_rules": 16},
        {"date": "2026-12-12", "score": 85, "evaluated_rules": 16},
        {"date": "2026-12-13", "score": 86, "evaluated_rules": 16},
        {"date": "2026-12-14", "score": 85, "evaluated_rules": 16},
        {"date": "2026-12-15", "score": 85, "evaluated_rules": 16}
    ],
    "recent_issues": [
        {
            "id": "health-001",
            "entity_name": "用户实体",
            "asset_name": "用户表",
            "rule_kind": "freshness",
            "column_name": "updated_at",
            "severity": "warning",
            "value": 95400.0,
            "threshold": 86400.0,
            "message": "数据已超过24小时未更新",
            "occurred_at": "2026-12-15T14:55:00"
        }
    ]
}
```

**错误**
响应体：
```json
{
    "overall_score": 0,
    "summary": {"healthy": 0, "warning": 0, "failure": 0, "unknown": 0},
    "entities": [],
    "trend": [],
    "recent_issues": []
}
```

---

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 〔高风险·需人工补充〕§2 认证方式：从代码中可见使用 `require_user` 和 `require_platform_access` 依赖注入进行认证，但具体认证机制（JWT/OAuth/API Key）、Token有效期、刷新策略需从 auth 模块确认
- 〔未知〕§2 返回值包装：代码中未看到统一的 @ControllerAdvice/ResponseBodyAdvice 包装类，直接返回 Pydantic Schema，但 FastAPI 可能有默认的异常处理包装，需确认生产环境的实际返回格式
- 〔未知〕凭证加密算法：spec.md Open Questions 中提到 Credential Vault 当前使用 base64 编码（plain:// 前缀），是否为真正的加密（如 AES）需确认生产环境配置
- 〔未知〕文件大小限制：storage.max_upload_mb 的具体值未在代码中找到，需从配置文件或环境变量确认
- 〔未知〕连接池空闲超时：代码中硬编码为 `_MAX_IDLE_SECONDS = 300`，是否可配置需确认

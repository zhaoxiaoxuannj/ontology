---
capability_id: ontology-modeling
capability_name: 本体建模核心能力
api_type: rest
endpoint_count: 13
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限（如认证方式）的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下 <> 内的 Spring 注解示例为主示例；非 Java 项目请替换为等价物（如 Express router、Django views/urls、Go gin handler、FastAPI router）。 -->

# 接口画像：本体建模核心能力

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/api/v1/entities | REST | GET | 查询实体列表 |
| http://ip:port/api/v1/entities/data-layer | REST | GET | 查询数据层绑定信息 |
| http://ip:port/api/v1/entities/graph | REST | GET | 获取全量图谱数据 |
| http://ip:port/api/v1/entities/{entity_id}/lineage | REST | GET | 获取实体血缘关系 |
| http://ip:port/api/v1/entities/from-datasource | REST | POST | 从数据源创建实体 |
| http://ip:port/api/v1/entities/from-asset | REST | POST | 从资产创建实体并自动绑定 |
| http://ip:port/api/v1/entities/from-file | REST | POST | 从文件导入本体 |
| http://ip:port/api/v1/entities/preview-file | REST | POST | 预览本体文件结构 |
| http://ip:port/api/v1/entities/{entity_id} | REST | GET | 查询实体详情 |
| http://ip:port/api/v1/entities | REST | POST | 创建新实体 |
| http://ip:port/api/v1/entities/{entity_id} | REST | PUT | 更新实体信息 |
| http://ip:port/api/v1/entities/{entity_id}/attribute-mappings | REST | PUT | 更新属性映射关系 |
| http://ip:port/api/v1/entities/{entity_id} | REST | DELETE | 删除实体 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json
- **认证方式**：Bearer JWT（请求头 Authorization: Bearer <token>），Token有效期480分钟（8小时）〔高风险·需人工补充〕
- **返回值包装**：无统一包装，直接返回业务对象或标准HTTP状态码
- **日期格式**：ISO 8601格式（yyyy-MM-ddTHH:mm:ss）
- **示例地址格式**：http://ip:port/api/v1/<接口路径>

## 3. 接口详述

### 3.1 GET http://ip:port/api/v1/entities — 查询实体列表

#### 3.1.1 接口用途

查询本体中的实体列表，支持按层级、状态、命名空间和本体ID过滤。调用前需确认本体ID（可选）。返回实体的基本信息、属性数量、关系数量、函数数量、动作数量和质量规则数量。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| tier | int | 否 | query | 实体层级（1=核心/2=领域/3=场景） |
| status | string | 否 | query | 实体状态（active/draft/published） |
| search | string | 否 | query | 搜索关键词（匹配名称） |
| namespace | string | 否 | query | 命名空间过滤 |
| ontology_id | string | 否 | query | 本体ID，过滤特定本体的实体 |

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
| id | 实体唯一标识符 | string |
| name | 实体英文名称（PascalCase） | string |
| name_cn | 实体中文名称 | string |
| tier | 实体层级（1/2/3） | int |
| status | 实体状态（active/draft/published） | string |
| attr_count | 属性数量 | int |
| relation_count | 关系数量 | int |
| function_count | 函数数量 | int |
| action_count | 动作数量 | int |
| rule_count | 质量规则数量 | int |
| datasource_name | 数据源名称 | string |
| scenario_codes | 场景代码列表 | list[string] |
| is_shared | 是否为共享实体 | boolean |

#### 3.1.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "ent_001",
        "name": "Customer",
        "name_cn": "客户",
        "tier": 2,
        "status": "active",
        "attr_count": 5,
        "relation_count": 3,
        "function_count": 2,
        "action_count": 1,
        "rule_count": 2,
        "datasource_name": "CRM数据库",
        "scenario_codes": ["SCN_001"],
        "is_shared": false
    }
]
```

**错误**
响应体：
```json
{
    "detail": "认证失败"
}
```

---

### 3.2 POST http://ip:port/api/v1/entities — 创建新实体

#### 3.2.1 接口用途

在本体中创建新的实体定义，包含实体名称、层级、属性和配置信息。调用前需确认本体存在且用户有写入权限。创建成功后返回完整的实体详情，包括自动生成的实体ID和属性列表。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 是 | body | 本体ID，实体所属的本体 |
| name | string | 是 | body | 实体英文名称，PascalCase格式，最大100字符 |
| name_cn | string | 否 | body | 实体中文名称 |
| tier | int | 否 | body | 实体层级，默认1（1=核心/2=领域/3=场景） |
| status | string | 否 | body | 实体状态，默认active，不能设置为published |
| description | string | 否 | body | 实体描述信息 |
| config_json | object | 否 | body | 实体配置JSON对象 |
| scenario_codes | list[string] | 否 | body | 关联的场景代码列表 |
| attributes | list[object] | 否 | body | 属性列表，每个属性包含name、type、description等字段 |

#### 3.2.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "ontology_id": "ont_001",
    "name": "Customer",
    "name_cn": "客户",
    "tier": 2,
    "status": "active",
    "description": "客户实体，存储客户基本信息",
    "config_json": {"datasource_name": "CRM数据库"},
    "scenario_codes": ["SCN_001"],
    "attributes": [
        {
            "name": "customer_id",
            "type": "string",
            "description": "客户编号",
            "required": true
        },
        {
            "name": "customer_name",
            "type": "string",
            "description": "客户名称",
            "required": true
        },
        {
            "name": "email",
            "type": "string",
            "description": "邮箱地址",
            "required": false
        }
    ]
}
```

#### 3.2.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 实体唯一标识符 | string |
| ontology_id | 所属本体ID | string |
| name | 实体英文名称 | string |
| name_cn | 实体中文名称 | string |
| tier | 实体层级 | int |
| status | 实体状态 | string |
| description | 实体描述 | string |
| config_json | 实体配置JSON | object |
| scenario_codes | 场景代码列表 | list[string] |
| attributes | 属性列表，包含id、name、type、description、required等字段 | list[object] |
| relations | 关系列表 | list[object] |
| actions | 动作列表 | list[object] |
| functions | 函数列表 | list[object] |
| created_at | 创建时间 | string (ISO 8601) |
| updated_at | 更新时间 | string (ISO 8601) |
| created_by | 创建人ID | string |

#### 3.2.5 出参示例

**正确**
响应体：
```json
{
    "id": "ent_002",
    "ontology_id": "ont_001",
    "name": "Customer",
    "name_cn": "客户",
    "tier": 2,
    "status": "active",
    "description": "客户实体，存储客户基本信息",
    "config_json": {"datasource_name": "CRM数据库"},
    "scenario_codes": ["SCN_001"],
    "attributes": [
        {
            "id": "attr_001",
            "name": "customer_id",
            "type": "string",
            "description": "客户编号",
            "required": true
        },
        {
            "id": "attr_002",
            "name": "customer_name",
            "type": "string",
            "description": "客户名称",
            "required": true
        },
        {
            "id": "attr_003",
            "name": "email",
            "type": "string",
            "description": "邮箱地址",
            "required": false
        }
    ],
    "relations": [],
    "actions": [],
    "functions": [],
    "created_at": "2026-12-15T10:30:00",
    "updated_at": "2026-12-15T10:30:00",
    "created_by": "user_001"
}
```

**错误**
响应体：
```json
{
    "detail": "当前本体内已存在同名对象"
}
```

---

### 3.3 GET http://ip:port/api/v1/relations — 查询关系列表

#### 3.3.1 接口用途

查询实体间的关系列表，支持按实体ID或本体ID过滤。调用前需确认实体或本体ID。返回关系的详细信息，包括源实体、目标实体、关系类型和基数。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| entity_id | string | 否 | query | 实体ID，查询与该实体相关的所有关系 |
| ontology_id | string | 否 | query | 本体ID，查询该本体内的所有关系 |

#### 3.3.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL query 传递）

#### 3.3.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 关系唯一标识符 | string |
| from_entity_id | 源实体ID | string |
| from_entity_name | 源实体中文名称 | string |
| to_entity_id | 目标实体ID | string |
| to_entity_name | 目标实体中文名称 | string |
| name | 关系名称 | string |
| rel_type | 关系类型（has_one/has_many/belongs_to/many_to_many） | string |
| cardinality | 基数（1:1/1:N/N:1/N:N/M:N） | string |
| description | 关系描述 | string |
| source_field | 源实体关联字段 | string |
| target_field | 目标实体关联字段 | string |

#### 3.3.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "rel_001",
        "from_entity_id": "ent_001",
        "from_entity_name": "客户",
        "to_entity_id": "ent_002",
        "to_entity_name": "订单",
        "name": "has_order",
        "rel_type": "has_many",
        "cardinality": "1:N",
        "description": "客户拥有多个订单",
        "source_field": "customer_id",
        "target_field": "customer_id"
    }
]
```

**错误**
响应体：
```json
{
    "detail": "认证失败"
}
```

---

### 3.4 POST http://ip:port/api/v1/relations — 创建实体间关系

#### 3.4.1 接口用途

在两个实体之间创建有向关系，指定关系名称、类型和基数。调用前需确认源实体和目标实体存在且属于同一本体或通过共享引用关联。创建成功后返回关系详情。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| from_entity_id | string | 是 | body | 源实体ID |
| to_entity_id | string | 是 | body | 目标实体ID |
| name | string | 是 | body | 关系名称，不能为空 |
| rel_type | string | 否 | body | 关系类型，默认has_many（has_one/has_many/belongs_to/many_to_many） |
| cardinality | string | 否 | body | 基数，默认1:N（1:1/1:N/N:1/N:N/M:N） |
| description | string | 否 | body | 关系描述 |
| source_field | string | 条件 | body | 源实体关联字段，与target_field必须同时填写或清空 |
| target_field | string | 条件 | body | 目标实体关联字段，与source_field必须同时填写或清空 |

#### 3.4.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "from_entity_id": "ent_001",
    "to_entity_id": "ent_002",
    "name": "has_order",
    "rel_type": "has_many",
    "cardinality": "1:N",
    "description": "客户拥有多个订单",
    "source_field": "customer_id",
    "target_field": "customer_id"
}
```

#### 3.4.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 关系唯一标识符 | string |
| from_entity_id | 源实体ID | string |
| from_entity_name | 源实体中文名称 | string |
| to_entity_id | 目标实体ID | string |
| to_entity_name | 目标实体中文名称 | string |
| name | 关系名称 | string |
| rel_type | 关系类型 | string |
| cardinality | 基数 | string |
| description | 关系描述 | string |
| source_field | 源实体关联字段 | string |
| target_field | 目标实体关联字段 | string |

#### 3.4.5 出参示例

**正确**
响应体：
```json
{
    "id": "rel_001",
    "from_entity_id": "ent_001",
    "from_entity_name": "客户",
    "to_entity_id": "ent_002",
    "to_entity_name": "订单",
    "name": "has_order",
    "rel_type": "has_many",
    "cardinality": "1:N",
    "description": "客户拥有多个订单",
    "source_field": "customer_id",
    "target_field": "customer_id"
}
```

**错误**
响应体：
```json
{
    "detail": "源实体或目标实体不存在"
}
```

---

### 3.5 POST http://ip:port/api/v1/ontology-publish/versions — 创建新版本

#### 3.5.1 接口用途

为本体创建新的版本，初始状态为draft。调用前需确认本体存在。创建成功后返回版本摘要信息，包括版本号、名称和状态。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 是 | body | 版本名称，不能为空 |
| description | string | 否 | body | 版本描述 |
| ontology_id | string | 否 | body | 本体ID，版本所属的本体 |

#### 3.5.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "客户管理本体 v1.0",
    "description": "初始版本，包含客户和订单实体",
    "ontology_id": "ont_001"
}
```

#### 3.5.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 版本唯一标识符 | string |
| ontology_id | 所属本体ID | string |
| version_number | 版本号（自动递增） | int |
| name | 版本名称 | string |
| description | 版本描述 | string |
| status | 版本状态（draft/submitted/pending_approval/published/rejected） | string |
| entity_count | 实体数量 | int |
| created_by | 创建人ID | string |
| created_at | 创建时间 | string (ISO 8601) |
| submitted_at | 提交时间 | string (ISO 8601) |
| published_at | 发布时间 | string (ISO 8601) |
| is_active | 是否为活动版本 | boolean |
| rollback_from | 回滚来源版本号 | int |

#### 3.5.5 出参示例

**正确**
响应体：
```json
{
    "id": "ver_001",
    "ontology_id": "ont_001",
    "version_number": 1,
    "name": "客户管理本体 v1.0",
    "description": "初始版本，包含客户和订单实体",
    "status": "draft",
    "entity_count": 0,
    "created_by": "user_001",
    "created_at": "2026-12-15T10:30:00",
    "submitted_at": null,
    "published_at": null,
    "is_active": false,
    "rollback_from": null
}
```

**错误**
响应体：
```json
{
    "detail": "版本名称不能为空"
}
```

---

### 3.6 POST http://ip:port/api/v1/ontology-publish/versions/{version_id}/submit — 提交版本审批

#### 3.6.1 接口用途

将草稿状态的版本提交审批，触发组件快照冻结和一致性检查。调用前需确认版本处于draft状态且包含至少一个实体。提交后版本状态变为pending_approval，并冻结所有关联的函数和动作代码。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| version_id | string | 是 | path | 版本ID |

#### 3.6.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.6.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果消息 | string |
| status | 版本状态 | string |

#### 3.6.5 出参示例

**正确**
响应体：
```json
{
    "message": "已提交审批",
    "status": "pending_approval"
}
```

**错误**
响应体：
```json
{
    "detail": "只有草稿状态可以提交审批"
}
```

---

### 3.7 POST http://ip:port/api/v1/ontology-publish/versions/{version_id}/approve — 审批通过版本

#### 3.7.1 接口用途

管理员审批通过待审批的版本，将版本状态变更为published并设置is_active=true。调用前需确认版本处于pending_approval状态且用户具有管理员权限。审批通过后计算破坏性变更影响并标记受影响的下游Agent。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token（需要管理员权限） |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| version_id | string | 是 | path | 版本ID |

#### 3.7.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无

#### 3.7.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果消息 | string |
| status | 版本状态 | string |
| impact | 影响面分析结果，包含breaking_changes和affected_agents | object |

#### 3.7.5 出参示例

**正确**
响应体：
```json
{
    "message": "版本 v1 已发布",
    "status": "published",
    "impact": {
        "breaking_changes": [
            {
                "entity_name": "Customer",
                "change_type": "renamed",
                "new_name": "Client",
                "source_entity_id": "ent_001"
            }
        ],
        "affected_agents": [
            {
                "id": "agent_001",
                "name": "客户分析Agent"
            }
        ]
    }
}
```

**错误**
响应体：
```json
{
    "detail": "只有待审批状态可以通过"
}
```

---

### 3.8 POST http://ip:port/api/v1/ontology/{ontology_id}/share — 共享实体到其他本体

#### 3.8.1 接口用途

将一个本体的实体共享到另一个本体，创建OntologySharedRef记录。调用前需确认源实体属于当前本体且目标本体存在。共享后目标本体可以查询和使用该实体，但不可修改。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 是 | path | 源本体ID |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| target_ontology_id | string | 是 | body | 目标本体ID |
| entity_id | string | 是 | body | 要共享的实体ID |

#### 3.8.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "target_ontology_id": "ont_002",
    "entity_id": "ent_001"
}
```

#### 3.8.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 共享引用唯一标识符 | string |
| source_ontology_id | 源本体ID | string |
| target_ontology_id | 目标本体ID | string |
| entity_id | 被共享的实体ID | string |
| shared_at | 共享时间 | string (ISO 8601) |
| shared_by | 共享操作人ID | string |

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "id": "ref_001",
    "source_ontology_id": "ont_001",
    "target_ontology_id": "ont_002",
    "entity_id": "ent_001",
    "shared_at": "2026-12-15T10:30:00",
    "shared_by": "user_001"
}
```

**错误**
响应体：
```json
{
    "detail": "该实体已共享到目标本体"
}
```

---

### 3.9 GET http://ip:port/api/v1/shared-attributes — 查询共享属性列表

#### 3.9.1 接口用途

查询指定本体的共享属性列表。共享属性可在多个实体间复用，修改共享属性会同步更新所有引用该属性的实体属性。调用前需确认本体ID。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 是 | query | 本体ID |

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL query 传递）

#### 3.9.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 共享属性唯一标识符 | string |
| ontology_id | 所属本体ID | string |
| name | 属性英文名称 | string |
| name_cn | 属性中文名称 | string |
| data_type | 数据类型（string/number/boolean/date/json/ref/computed） | string |
| description | 属性描述 | string |
| config_json | 属性配置JSON | object |

#### 3.9.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "sa_001",
        "ontology_id": "ont_001",
        "name": "email",
        "name_cn": "邮箱",
        "data_type": "string",
        "description": "电子邮箱地址",
        "config_json": null
    }
]
```

**错误**
响应体：
```json
{
    "detail": "认证失败"
}
```

---

### 3.10 POST http://ip:port/api/v1/shared-attributes — 创建共享属性

#### 3.10.1 接口用途

在本体级别创建共享属性，供多个实体引用。调用前需确认本体存在且属性名称在该本体内唯一。创建成功后返回共享属性详情。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 是 | body | 本体ID |
| name | string | 是 | body | 属性英文名称 |
| name_cn | string | 否 | body | 属性中文名称 |
| data_type | string | 是 | body | 数据类型（string/number/boolean/date/json/ref/computed） |
| description | string | 否 | body | 属性描述 |
| config_json | object | 否 | body | 属性配置JSON |

#### 3.10.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "ontology_id": "ont_001",
    "name": "email",
    "name_cn": "邮箱",
    "data_type": "string",
    "description": "电子邮箱地址",
    "config_json": null
}
```

#### 3.10.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 共享属性唯一标识符 | string |
| ontology_id | 所属本体ID | string |
| name | 属性英文名称 | string |
| name_cn | 属性中文名称 | string |
| data_type | 数据类型 | string |
| description | 属性描述 | string |
| config_json | 属性配置JSON | object |

#### 3.10.5 出参示例

**正确**
响应体：
```json
{
    "id": "sa_001",
    "ontology_id": "ont_001",
    "name": "email",
    "name_cn": "邮箱",
    "data_type": "string",
    "description": "电子邮箱地址",
    "config_json": null
}
```

**错误**
响应体：
```json
{
    "detail": "该本体下已存在同名共享属性"
}
```

---

### 3.11 GET http://ip:port/api/v1/ontology-api/endpoints — 查询发布版本的API端点

#### 3.11.1 接口用途

查询已发布本体版本中所有实体的只读API端点列表。调用前需确认本体有已发布的版本。返回每个实体的CRUD端点信息，包括列表查询、详情查询、关联查询和创建实例接口。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 否 | query | 本体ID，过滤特定本体的端点 |

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL query 传递）

#### 3.11.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| groups | 实体端点分组列表 | list[object] |
| groups[].entity | 实体英文名称 | string |
| groups[].entityCn | 实体中文名称 | string |
| groups[].entity_id | 实体ID | string |
| groups[].ontology_id | 本体ID | string |
| groups[].version_id | 版本ID | string |
| groups[].id_property | ID属性名称 | string |
| groups[].instance_api_available | 实例API是否可用 | boolean |
| groups[].endpoints | 端点列表 | list[object] |
| groups[].endpoints[].method | HTTP方法（GET/POST） | string |
| groups[].endpoints[].path | 完整路径 | string |
| groups[].endpoints[].shortPath | 简化路径 | string |
| groups[].endpoints[].description | 端点描述 | string |
| groups[].endpoints[].params | 参数列表 | list[object] |

#### 3.11.5 出参示例

**正确**
响应体：
```json
{
    "groups": [
        {
            "entity": "Customer",
            "entityCn": "客户",
            "entity_id": "ent_001",
            "ontology_id": "ont_001",
            "version_id": "ver_001",
            "id_property": "customer_id",
            "instance_api_available": true,
            "endpoints": [
                {
                    "method": "GET",
                    "path": "/ontology-api/objects/Customer",
                    "shortPath": "/Customer",
                    "description": "客户 实例列表",
                    "params": []
                },
                {
                    "method": "GET",
                    "path": "/ontology-api/objects/Customer/{id}",
                    "shortPath": "/Customer/{id}",
                    "description": "客户 实例详情",
                    "params": []
                },
                {
                    "method": "GET",
                    "path": "/ontology-api/objects/Customer/{id}/relations",
                    "shortPath": "/Customer/{id}/relations",
                    "description": "客户 关联实例",
                    "params": []
                },
                {
                    "method": "POST",
                    "path": "/ontology-api/objects/Customer",
                    "shortPath": "/Customer",
                    "description": "客户 创建实例",
                    "params": []
                }
            ]
        }
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "认证失败"
}
```

---

### 3.12 GET http://ip:port/api/v1/ontology-api/objects/{entity_name} — 查询发布对象实例列表

#### 3.12.1 接口用途

查询已发布本体版本中某个实体的实例数据列表。调用前需确认本体已发布且实体存在。支持分页和过滤，返回实例的属性值列表。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| entity_name | string | 是 | path | 实体名称（英文名称） |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| limit | int | 否 | query | 每页数量，默认50，最大200 |
| offset | int | 否 | query | 偏移量，默认0 |
| filter | string | 否 | query | JSON格式的过滤条件，如{"customer_id":"C001"} |
| ontology_id | string | 否 | query | 本体ID |
| version_id | string | 否 | query | 版本ID，不传则使用活动版本 |

#### 3.12.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：无（参数通过 URL query 传递）

#### 3.12.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 实例ID（来自主键字段） | string |
| * | 其他动态字段，对应实体的各个属性 | any |

#### 3.12.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "C001",
        "customer_id": "C001",
        "customer_name": "张三",
        "email": "zhangsan@example.com",
        "phone": "13800138000"
    },
    {
        "id": "C002",
        "customer_id": "C002",
        "customer_name": "李四",
        "email": "lisi@example.com",
        "phone": "13900139000"
    }
]
```

**错误**
响应体：
```json
{
    "detail": "对象不在指定的已发布本体版本中"
}
```

---

### 3.13 POST http://ip:port/api/v1/ontology-api/objects/{entity_name} — 创建发布对象的新实例

#### 3.13.1 接口用途

向已发布本体版本的实体中创建新的实例数据。调用前需确认本体已发布且实体存在。系统会通过ObjectBinding将数据写入物理数据表，校验必填字段和类型约束。

#### 3.13.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| entity_name | string | 是 | path | 实体名称（英文名称） |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| * | 动态字段，对应实体的各个属性 | any | body | 根据实体属性定义提供对应的字段值 |

#### 3.13.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "customer_id": "C003",
    "customer_name": "王五",
    "email": "wangwu@example.com",
    "phone": "13700137000"
}
```

#### 3.13.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 新创建的实例ID | string |
| * | 其他动态字段，对应实体的各个属性 | any |

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "id": "C003",
    "customer_id": "C003",
    "customer_name": "王五",
    "email": "wangwu@example.com",
    "phone": "13700137000"
}
```

**错误**
响应体：
```json
{
    "detail": "必填属性 customer_id 不能为空"
}
```

---

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 〔高风险·需人工补充〕认证方式：Bearer JWT Token有效期480分钟，具体权限控制策略和角色划分需人工确认（§2 接口调用请求说明 - 认证方式）

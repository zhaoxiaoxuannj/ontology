---
capability_id: skill-library
capability_name: 技能库管理
api_type: rest
endpoint_count: 15
last_updated: 2026-12-15
---

# 接口画像：技能库管理

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/skills | REST | GET | 查询技能列表，支持按本体、状态和关键词筛选 |
| http://ip:port/skills/catalog | REST | GET | 查询技能构建所需的资源目录（本体、实体、函数、动作、资产） |
| http://ip:port/skills | REST | POST | 创建技能草稿 |
| http://ip:port/skills/{skill_id} | REST | GET | 获取技能详情 |
| http://ip:port/skills/{skill_id} | REST | PUT | 更新技能草稿 |
| http://ip:port/skills/{skill_id} | REST | DELETE | 删除技能及其关联数据 |
| http://ip:port/skills/{skill_id}/versions | REST | GET | 查询技能的所有版本列表 |
| http://ip:port/skills/{skill_id}/versions/{version} | REST | GET | 获取指定版本的快照详情 |
| http://ip:port/skills/{skill_id}/validate | REST | POST | 验证技能内容完整性和依赖有效性 |
| http://ip:port/skills/{skill_id}/test | REST | POST | 运行技能测试用例 |
| http://ip:port/skills/{skill_id}/publish | REST | POST | 发布技能新版本 |
| http://ip:port/skills/{skill_id}/archive | REST | POST | 归档技能 |
| http://ip:port/skills/{skill_id}/restore | REST | POST | 恢复已归档技能 |
| http://ip:port/skills/{skill_id}/references | REST | GET | 查询技能的引用关系（哪些智能体使用了该技能） |
| http://ip:port/skills/{skill_id}/test-runs | REST | GET | 查询技能的测试运行记录 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json
- **认证方式**：〔高风险·需人工补充〕Bearer JWT Token（通过 require_user 依赖注入，从请求头 Authorization 提取）
- **返回值包装**：无统一包装，直接返回业务对象或字典
- **日期格式**：ISO 8601 格式（如 2026-12-15T14:03:46）
- **示例地址格式**：http://ip:port/skills/{接口路径}

## 3. 接口详述

### 3.1 GET http://ip:port/skills — 查询技能列表

#### 3.1.1 接口用途

查询当前用户有权限访问的技能列表。调用前需要用户登录并具有活跃账号。返回的技能根据可见性过滤：管理员可见所有技能，普通用户仅可见自己创建的私有技能和工作区技能。支持按本体 ID、状态和关键词筛选。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**查询参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 否 | query | 本体 ID，筛选属于指定本体的技能 |
| status | string | 否 | query | 技能状态，可选值：draft（草稿）、active（活跃）、archived（已归档） |
| search | string | 否 | query | 搜索关键词，模糊匹配技能名称和描述 |

#### 3.1.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

查询参数：
```
?ontology_id=ont_abc123&status=draft&search=数据分析
```

#### 3.1.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 技能唯一标识 | string |
| name | 技能名称 | string |
| description | 技能描述 | string |
| prompt_template | 提示词模板 | string |
| input_schema | 输入 Schema（JSON Schema 格式） | object |
| output_schema | 输出 Schema（JSON Schema 格式） | object |
| tools | 工具引用列表 | array |
| tools[].type | 工具类型 | string |
| tools[].id | 工具 ID（函数或动作 ID） | string |
| test_cases | 测试用例列表 | array |
| test_cases[].id | 测试用例 ID | string |
| test_cases[].name | 测试用例名称 | string |
| test_cases[].input | 测试输入 | string/object |
| test_cases[].expected_keywords | 预期关键词列表 | array |
| test_cases[].expected_tools | 预期调用的工具列表 | array |
| asset_refs | 资产引用列表 | array |
| ontology_id | 关联的本体 ID | string/null |
| ontology_version_id | 关联的本体版本 ID | string/null |
| entity_ids | 关联的实体 ID 列表 | array |
| applicable_tasks | 适用任务描述 | string |
| excluded_tasks | 排除任务描述 | string |
| owner_team | 所属团队 | string |
| visibility | 可见性 | string |
| tags | 标签列表 | array |
| status | 技能状态 | string |
| current_version | 当前版本号 | integer |
| has_changes | 是否有未发布的变更 | boolean |
| ref_count | 被引用的次数 | integer |
| can_edit | 当前用户是否可编辑 | boolean |
| created_at | 创建时间 | string |
| updated_at | 更新时间 | string |
| ontology_name | 本体名称 | string/null |
| referenced_ontology_ids | 引用的本体 ID 列表 | array |

#### 3.1.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "skill_xyz789",
        "name": "客户数据分析",
        "description": "分析客户行为数据并生成洞察报告",
        "prompt_template": "你是一个数据分析专家...",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string"},
                "time_range": {"type": "string"}
            }
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "report": {"type": "string"}
            }
        },
        "tools": [
            {"type": "function", "id": "func_query_customer"}
        ],
        "test_cases": [
            {
                "id": "case_001",
                "name": "正常查询",
                "input": "查询客户 C001 的行为数据",
                "expected_keywords": ["购买记录", "浏览历史"],
                "expected_tools": ["query_customer"]
            }
        ],
        "asset_refs": ["asset_report_template"],
        "ontology_id": "ont_abc123",
        "ontology_version_id": "ver_def456",
        "entity_ids": ["ent_customer", "ent_order"],
        "applicable_tasks": "客户行为分析",
        "excluded_tasks": "",
        "owner_team": "data_team",
        "visibility": "workspace",
        "tags": ["数据分析", "客户"],
        "status": "draft",
        "current_version": 0,
        "has_changes": true,
        "ref_count": 2,
        "can_edit": true,
        "created_at": "2026-12-15T10:00:00",
        "updated_at": "2026-12-15T14:00:00",
        "ontology_name": "电商本体",
        "referenced_ontology_ids": ["ont_abc123"]
    }
]
```

**错误**
响应体：
```json
{
    "detail": "当前账号已停用"
}
```

---

### 3.2 GET http://ip:port/skills/catalog — 查询技能构建资源目录

#### 3.2.1 接口用途

查询技能构建时可选的资源目录，包括本体、本体版本、实体、函数、动作和资产。调用前需要用户登录。系统会根据本体范围过滤资源，确保技能只能引用其声明范围内的资源。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**查询参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| ontology_id | string | 否 | query | 本体 ID，筛选属于指定本体的资源 |
| ontology_version_id | string | 否 | query | 本体版本 ID，筛选在该版本中发布的资源 |

#### 3.2.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

查询参数：
```
?ontology_id=ont_abc123
```

#### 3.2.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| ontologies | 本体列表 | array |
| ontologies[].id | 本体 ID | string |
| ontologies[].code | 本体代码 | string |
| ontologies[].name | 本体名称 | string |
| ontology_versions | 本体版本列表（仅已发布版本） | array |
| ontology_versions[].id | 版本 ID | string |
| ontology_versions[].name | 版本名称 | string |
| ontology_versions[].status | 版本状态 | string |
| entities | 实体列表 | array |
| entities[].id | 实体 ID | string |
| entities[].name | 实体名称 | string |
| entities[].name_cn | 实体中文名 | string |
| functions | 函数列表（状态为 active） | array |
| functions[].id | 函数 ID | string |
| functions[].name | 函数名称 | string |
| functions[].description | 函数描述 | string |
| actions | 动作列表（状态为 active） | array |
| actions[].id | 动作 ID | string |
| actions[].name | 动作名称 | string |
| actions[].description | 动作描述 | string |
| assets | 资产列表（状态为 active） | array |
| assets[].id | 资产 ID | string |
| assets[].name | 资产名称 | string |
| assets[].type | 资产类型 | string |

#### 3.2.5 出参示例

**正确**
响应体：
```json
{
    "ontologies": [
        {"id": "ont_abc123", "code": "ecommerce", "name": "电商本体"}
    ],
    "ontology_versions": [
        {"id": "ver_def456", "name": "v1.0", "status": "published"}
    ],
    "entities": [
        {"id": "ent_customer", "name": "Customer", "name_cn": "客户"},
        {"id": "ent_order", "name": "Order", "name_cn": "订单"}
    ],
    "functions": [
        {"id": "func_query_customer", "name": "query_customer", "description": "查询客户信息"}
    ],
    "actions": [
        {"id": "act_send_email", "name": "send_email", "description": "发送邮件通知"}
    ],
    "assets": [
        {"id": "asset_report_template", "name": "报告模板", "type": "document"}
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "当前账号已停用"
}
```

---

### 3.3 POST http://ip:port/skills — 创建技能草稿

#### 3.3.1 接口用途

创建新的技能草稿。调用前需要用户具有 "rule:write" 权限（管理员或编辑者）。系统会校验所有依赖项（本体版本、实体、函数/动作、资产）的有效性，若依赖无效则回滚事务并返回错误。创建成功后技能状态为 "draft"，当前版本号为 0。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 是 | body | 技能名称，最大 100 字符，不能为空字符串 |
| description | string | 否 | body | 技能描述，默认空字符串 |
| prompt_template | string | 否 | body | 提示词模板，最大 50000 字符，默认空字符串 |
| input_schema | object | 否 | body | 输入 Schema（JSON Schema 格式），默认为空对象 |
| output_schema | object | 否 | body | 输出 Schema（JSON Schema 格式），默认为空对象 |
| tools | array | 否 | body | 工具引用列表，最多 100 个 |
| tools[].type | string | 是 | body | 工具类型：function（函数）或 action（动作） |
| tools[].id | string | 是 | body | 工具 ID，长度 1-36 字符 |
| test_cases | array | 否 | body | 测试用例列表，最多 50 个 |
| test_cases[].id | string | 是 | body | 测试用例 ID，长度 1-100 字符 |
| test_cases[].name | string | 是 | body | 测试用例名称，长度 1-200 字符 |
| test_cases[].input | string/object | 是 | body | 测试输入，可以是字符串或对象 |
| test_cases[].expected_keywords | array | 否 | body | 预期关键词列表，最多 100 个 |
| test_cases[].expected_tools | array | 否 | body | 预期调用的工具列表，最多 100 个 |
| asset_refs | array | 否 | body | 资产引用列表，最多 100 个 |
| ontology_id | string | 否 | body | 关联的本体 ID |
| ontology_version_id | string | 否 | body | 关联的本体版本 ID |
| entity_ids | array | 否 | body | 关联的实体 ID 列表，最多 100 个 |
| applicable_tasks | string | 否 | body | 适用任务描述，默认空字符串 |
| excluded_tasks | string | 否 | body | 排除任务描述，默认空字符串 |
| owner_team | string | 否 | body | 所属团队，最大 100 字符，默认空字符串 |
| visibility | string | 否 | body | 可见性：private（私有）或 workspace（工作区），默认 private |
| tags | array | 否 | body | 标签列表，最多 50 个 |

#### 3.3.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

请求体：
```json
{
    "name": "客户数据分析",
    "description": "分析客户行为数据并生成洞察报告",
    "prompt_template": "你是一个数据分析专家，请根据以下客户数据生成分析报告...",
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "客户 ID"},
            "time_range": {"type": "string", "description": "时间范围"}
        },
        "required": ["customer_id"]
    },
    "output_schema": {
        "type": "object",
        "properties": {
            "report": {"type": "string", "description": "分析报告"}
        }
    },
    "tools": [
        {"type": "function", "id": "func_query_customer"}
    ],
    "test_cases": [
        {
            "id": "case_001",
            "name": "正常查询",
            "input": "查询客户 C001 的行为数据",
            "expected_keywords": ["购买记录", "浏览历史"],
            "expected_tools": ["query_customer"]
        }
    ],
    "asset_refs": ["asset_report_template"],
    "ontology_id": "ont_abc123",
    "ontology_version_id": "ver_def456",
    "entity_ids": ["ent_customer", "ent_order"],
    "applicable_tasks": "客户行为分析",
    "excluded_tasks": "",
    "owner_team": "data_team",
    "visibility": "workspace",
    "tags": ["数据分析", "客户"]
}
```

#### 3.3.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 技能唯一标识 | string |
| name | 技能名称 | string |
| description | 技能描述 | string |
| prompt_template | 提示词模板 | string |
| input_schema | 输入 Schema | object |
| output_schema | 输出 Schema | object |
| tools | 工具引用列表 | array |
| test_cases | 测试用例列表 | array |
| asset_refs | 资产引用列表 | array |
| ontology_id | 关联的本体 ID | string/null |
| ontology_version_id | 关联的本体版本 ID | string/null |
| entity_ids | 关联的实体 ID 列表 | array |
| applicable_tasks | 适用任务描述 | string |
| excluded_tasks | 排除任务描述 | string |
| owner_team | 所属团队 | string |
| visibility | 可见性 | string |
| tags | 标签列表 | array |
| status | 技能状态，固定为 "draft" | string |
| current_version | 当前版本号，固定为 0 | integer |
| has_changes | 是否有未发布的变更 | boolean |
| ref_count | 被引用的次数 | integer |
| can_edit | 当前用户是否可编辑 | boolean |
| created_at | 创建时间 | string |
| updated_at | 更新时间 | string |

#### 3.3.5 出参示例

**正确**
响应体：
```json
{
    "id": "skill_xyz789",
    "name": "客户数据分析",
    "description": "分析客户行为数据并生成洞察报告",
    "prompt_template": "你是一个数据分析专家，请根据以下客户数据生成分析报告...",
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "客户 ID"},
            "time_range": {"type": "string", "description": "时间范围"}
        },
        "required": ["customer_id"]
    },
    "output_schema": {
        "type": "object",
        "properties": {
            "report": {"type": "string", "description": "分析报告"}
        }
    },
    "tools": [
        {"type": "function", "id": "func_query_customer"}
    ],
    "test_cases": [
        {
            "id": "case_001",
            "name": "正常查询",
            "input": "查询客户 C001 的行为数据",
            "expected_keywords": ["购买记录", "浏览历史"],
            "expected_tools": ["query_customer"]
        }
    ],
    "asset_refs": ["asset_report_template"],
    "ontology_id": "ont_abc123",
    "ontology_version_id": "ver_def456",
    "entity_ids": ["ent_customer", "ent_order"],
    "applicable_tasks": "客户行为分析",
    "excluded_tasks": "",
    "owner_team": "data_team",
    "visibility": "workspace",
    "tags": ["数据分析", "客户"],
    "status": "draft",
    "current_version": 0,
    "has_changes": true,
    "ref_count": 0,
    "can_edit": true,
    "created_at": "2026-12-15T14:03:46",
    "updated_at": "2026-12-15T14:03:46"
}
```

**错误**
响应体：
```json
{
    "detail": "需要管理员或编辑者权限"
}
```

---

### 3.4 GET http://ip:port/skills/{skill_id} — 获取技能详情

#### 3.4.1 接口用途

获取指定技能的详细信息。调用前需要用户登录，且对技能有读取权限。私有技能仅创建者可读，工作区技能对所有活跃用户可见。若技能不存在或无权访问，返回 404 且不暴露技能存在性。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.4.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

路径参数：
```
/skills/skill_xyz789
```

#### 3.4.4 出参说明

与 3.3.4 出参说明相同。

#### 3.4.5 出参示例

**正确**
响应体：同 3.3.5 正确示例。

**错误**
响应体：
```json
{
    "detail": "技能不存在或无权访问"
}
```

---

### 3.5 PUT http://ip:port/skills/{skill_id} — 更新技能草稿

#### 3.5.1 接口用途

更新技能草稿的内容。调用前需要用户登录且对技能有编辑权限（仅创建者或管理员可编辑）。已归档的技能不能编辑，需先恢复。系统会校验更新后的依赖有效性。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

**请求体参数**

所有字段均为可选，只更新提供的字段。字段定义与 3.3.2 请求体参数相同。

#### 3.5.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

路径参数：
```
/skills/skill_xyz789
```

请求体：
```json
{
    "name": "客户数据分析（优化版）",
    "description": "分析客户行为数据并生成更详细的洞察报告"
}
```

#### 3.5.4 出参说明

与 3.3.4 出参说明相同。

#### 3.5.5 出参示例

**正确**
响应体：同 3.3.5 正确示例（字段值已更新）。

**错误**
响应体：
```json
{
    "detail": "请先恢复已归档技能再编辑"
}
```

---

### 3.6 DELETE http://ip:port/skills/{skill_id} — 删除技能

#### 3.6.1 接口用途

删除技能及其关联的测试运行记录、版本记录和工具记录。调用前需要用户登录且对技能有编辑权限。若技能被智能体引用（draft 或 published 绑定），则拒绝删除以保护引用完整性。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.6.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789
```

#### 3.6.4 出参说明

成功删除返回 HTTP 204，无响应体。

#### 3.6.5 出参示例

**正确**
HTTP 204 No Content

**错误**
响应体：
```json
{
    "detail": "技能仍被智能体引用，请先移除引用或归档"
}
```

---

### 3.7 GET http://ip:port/skills/{skill_id}/versions — 查询技能版本列表

#### 3.7.1 接口用途

查询技能的所有已发布版本列表。调用前需要用户登录且对技能有读取权限。返回的版本按版本号升序排列。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.7.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/versions
```

#### 3.7.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 版本唯一标识 | string |
| version | 版本号 | integer |
| description | 版本描述 | string |
| created_at | 创建时间 | string |
| fingerprint | 内容指纹（SHA256） | string |

#### 3.7.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "sv_001",
        "version": 1,
        "description": "初始版本",
        "created_at": "2026-12-10T10:00:00",
        "fingerprint": "a1b2c3d4e5f6..."
    },
    {
        "id": "sv_002",
        "version": 2,
        "description": "优化了提示词模板",
        "created_at": "2026-12-12T14:00:00",
        "fingerprint": "f6e5d4c3b2a1..."
    }
]
```

**错误**
响应体：
```json
{
    "detail": "技能不存在或无权访问"
}
```

---

### 3.8 GET http://ip:port/skills/{skill_id}/versions/{version} — 获取版本快照

#### 3.8.1 接口用途

获取指定版本的完整快照详情，包括发布时的所有内容字段和依赖关系。调用前需要用户登录且对技能有读取权限。快照是不可变的，可用于回溯历史版本。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |
| version | integer | 是 | path | 版本号 |

#### 3.8.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/versions/1
```

#### 3.8.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 版本唯一标识 | string |
| version | 版本号 | integer |
| description | 版本描述 | string |
| created_at | 创建时间 | string |
| fingerprint | 内容指纹（SHA256） | string |
| snapshot_json | 完整的技能快照（包含所有字段） | object |

snapshot_json 内部结构与 3.3.4 出参说明相同。

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "id": "sv_001",
    "version": 1,
    "description": "初始版本",
    "created_at": "2026-12-10T10:00:00",
    "fingerprint": "a1b2c3d4e5f6...",
    "snapshot_json": {
        "id": "skill_xyz789",
        "name": "客户数据分析",
        "description": "分析客户行为数据并生成洞察报告",
        "prompt_template": "你是一个数据分析专家...",
        "input_schema": {...},
        "output_schema": {...},
        "tools": [...],
        "test_cases": [...],
        "asset_refs": [...],
        "ontology_id": "ont_abc123",
        "ontology_version_id": "ver_def456",
        "entity_ids": ["ent_customer", "ent_order"],
        "applicable_tasks": "客户行为分析",
        "excluded_tasks": "",
        "owner_team": "data_team",
        "visibility": "workspace",
        "tags": ["数据分析", "客户"],
        "status": "active",
        "current_version": 1,
        "created_at": "2026-12-10T10:00:00",
        "updated_at": "2026-12-10T10:00:00"
    }
}
```

**错误**
响应体：
```json
{
    "detail": "技能不存在或无权访问"
}
```

---

### 3.9 POST http://ip:port/skills/{skill_id}/validate — 验证技能

#### 3.9.1 接口用途

对技能内容进行静态验证，检查必填字段、Schema 格式、依赖完整性和测试用例合理性，并计算内容指纹（SHA256）。调用前需要用户登录且对技能有读取权限。验证通过后返回 valid=true 和依赖详情，用于发布前的预检查。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/validate
```

#### 3.9.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| valid | 验证是否通过 | boolean |
| errors | 错误列表 | array |
| warnings | 警告列表 | array |
| fingerprint | 内容指纹（SHA256） | string |
| dependencies | 依赖详情 | object |
| dependencies.ontology_version | 本体版本信息 | object/null |
| dependencies.entities | 实体列表 | array |
| dependencies.functions | 函数列表 | array |
| dependencies.actions | 动作列表 | array |
| dependencies.assets | 资产列表 | array |

#### 3.9.5 出参示例

**正确**
响应体：
```json
{
    "valid": true,
    "errors": [],
    "warnings": [],
    "fingerprint": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6",
    "dependencies": {
        "ontology_version": {
            "id": "ver_def456",
            "name": "v1.0",
            "status": "published"
        },
        "entities": [
            {"id": "ent_customer", "name": "Customer", "name_cn": "客户"}
        ],
        "functions": [
            {"id": "func_query_customer", "name": "query_customer"}
        ],
        "actions": [],
        "assets": [
            {"id": "asset_report_template", "name": "报告模板"}
        ]
    }
}
```

**错误**
响应体：
```json
{
    "valid": false,
    "errors": ["技能名称不能为空", "请选择关联本体"],
    "warnings": [],
    "fingerprint": null,
    "dependencies": {}
}
```

---

### 3.10 POST http://ip:port/skills/{skill_id}/test — 运行技能测试

#### 3.10.1 接口用途

通过 AgentService 执行真实的测试用例，验证技能的回答、工具调用和预期结果。调用前需要用户登录且对技能有编辑权限。测试用例可以全部运行或指定部分用例。测试结果保存为 SkillTestRun 记录，validation_level 为 "runtime"。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| test_case_ids | array | 否 | body | 要运行的测试用例 ID 列表，不传则运行所有用例 |

#### 3.10.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/test
```

请求体：
```json
{
    "test_case_ids": ["case_001", "case_002"]
}
```

#### 3.10.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 测试运行记录 ID | string |
| skill_id | 技能 ID | string |
| fingerprint | 内容指纹 | string |
| validation_level | 验证级别，固定为 "runtime" | string |
| status | 测试状态：passed（通过）、failed（失败）、not_run（未运行） | string |
| passed | 是否全部通过 | boolean |
| case_results | 每个测试用例的结果 | array |
| case_results[].id | 测试用例 ID | string |
| case_results[].name | 测试用例名称 | string |
| case_results[].passed | 是否通过 | boolean |
| case_results[].answer | 智能体回答 | string |
| case_results[].errors | 错误列表 | array |
| case_results[].tool_runs | 工具调用记录 | array |
| errors | 整体错误列表 | array |
| created_at | 创建时间 | string |

#### 3.10.5 出参示例

**正确**
响应体：
```json
{
    "id": "str_001",
    "skill_id": "skill_xyz789",
    "fingerprint": "a1b2c3d4e5f6...",
    "validation_level": "runtime",
    "status": "passed",
    "passed": true,
    "case_results": [
        {
            "id": "case_001",
            "name": "正常查询",
            "passed": true,
            "answer": "客户 C001 的购买记录显示...",
            "errors": [],
            "tool_runs": [
                {"tool": "query_customer", "arguments": {"customer_id": "C001"}, "success": true}
            ]
        }
    ],
    "errors": [],
    "created_at": "2026-12-15T14:10:00"
}
```

**错误**
响应体：
```json
{
    "id": "str_002",
    "skill_id": "skill_xyz789",
    "fingerprint": "a1b2c3d4e5f6...",
    "validation_level": "runtime",
    "status": "failed",
    "passed": false,
    "case_results": [
        {
            "id": "case_001",
            "name": "正常查询",
            "passed": false,
            "answer": "",
            "errors": ["回答缺少预期关键词：购买记录"],
            "tool_runs": []
        }
    ],
    "errors": [],
    "created_at": "2026-12-15T14:10:00"
}
```

---

### 3.11 POST http://ip:port/skills/{skill_id}/publish — 发布技能版本

#### 3.11.1 接口用途

在通过所有测试后创建不可变的版本快照，更新技能的 current_version 和 status。调用前需要用户登录且对技能有编辑权限。系统会检查：1）所有测试用例是否在 runtime 级别通过；2）当前内容指纹是否与最新版本不同；3）技能状态是否为 draft 或 active。满足条件后创建 SkillVersion 记录，版本号自动递增。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| description | string | 否 | body | 版本描述，最大 2000 字符，默认空字符串 |

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/publish
```

请求体：
```json
{
    "description": "优化了提示词模板，增加了异常处理逻辑"
}
```

#### 3.11.4 出参说明

与 3.3.4 出参说明相同，但 status 更新为 "active"，current_version 递增。

#### 3.11.5 出参示例

**正确**
响应体：
```json
{
    "id": "skill_xyz789",
    "name": "客户数据分析",
    "description": "分析客户行为数据并生成洞察报告",
    "prompt_template": "你是一个数据分析专家...",
    "input_schema": {...},
    "output_schema": {...},
    "tools": [...],
    "test_cases": [...],
    "asset_refs": [...],
    "ontology_id": "ont_abc123",
    "ontology_version_id": "ver_def456",
    "entity_ids": ["ent_customer", "ent_order"],
    "applicable_tasks": "客户行为分析",
    "excluded_tasks": "",
    "owner_team": "data_team",
    "visibility": "workspace",
    "tags": ["数据分析", "客户"],
    "status": "active",
    "current_version": 1,
    "has_changes": false,
    "ref_count": 0,
    "can_edit": true,
    "created_at": "2026-12-15T14:03:46",
    "updated_at": "2026-12-15T14:15:00",
    "reviewed_by": "user_admin"
}
```

**错误**
响应体：
```json
{
    "detail": "请先完成当前草稿及依赖指纹的全部真实测试"
}
```

---

### 3.12 POST http://ip:port/skills/{skill_id}/archive — 归档技能

#### 3.12.1 接口用途

将技能标记为归档状态，阻止新挂载和编辑，但保留已有引用。调用前需要用户登录且对技能有编辑权限。归档后技能不能被发布或编辑，但可以被已绑定的智能体继续使用。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.12.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/archive
```

#### 3.12.4 出参说明

与 3.3.4 出参说明相同，但 status 更新为 "archived"。

#### 3.12.5 出参示例

**正确**
响应体：
```json
{
    "id": "skill_xyz789",
    "name": "客户数据分析",
    "description": "分析客户行为数据并生成洞察报告",
    "prompt_template": "你是一个数据分析专家...",
    "input_schema": {...},
    "output_schema": {...},
    "tools": [...],
    "test_cases": [...],
    "asset_refs": [...],
    "ontology_id": "ont_abc123",
    "ontology_version_id": "ver_def456",
    "entity_ids": ["ent_customer", "ent_order"],
    "applicable_tasks": "客户行为分析",
    "excluded_tasks": "",
    "owner_team": "data_team",
    "visibility": "workspace",
    "tags": ["数据分析", "客户"],
    "status": "archived",
    "current_version": 1,
    "has_changes": false,
    "ref_count": 2,
    "can_edit": false,
    "created_at": "2026-12-15T14:03:46",
    "updated_at": "2026-12-15T14:20:00"
}
```

**错误**
响应体：
```json
{
    "detail": "仅技能创建者或管理员可以修改"
}
```

---

### 3.13 POST http://ip:port/skills/{skill_id}/restore — 恢复已归档技能

#### 3.13.1 接口用途

恢复已归档的技能为草稿或活跃状态。调用前需要用户登录且对技能有编辑权限。若技能从未发布过（current_version = 0），恢复为 "draft"；否则恢复为 "active"。

#### 3.13.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.13.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/restore
```

#### 3.13.4 出参说明

与 3.3.4 出参说明相同，但 status 更新为 "active" 或 "draft"。

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "id": "skill_xyz789",
    "name": "客户数据分析",
    "description": "分析客户行为数据并生成洞察报告",
    "prompt_template": "你是一个数据分析专家...",
    "input_schema": {...},
    "output_schema": {...},
    "tools": [...],
    "test_cases": [...],
    "asset_refs": [...],
    "ontology_id": "ont_abc123",
    "ontology_version_id": "ver_def456",
    "entity_ids": ["ent_customer", "ent_order"],
    "applicable_tasks": "客户行为分析",
    "excluded_tasks": "",
    "owner_team": "data_team",
    "visibility": "workspace",
    "tags": ["数据分析", "客户"],
    "status": "active",
    "current_version": 1,
    "has_changes": false,
    "ref_count": 2,
    "can_edit": true,
    "created_at": "2026-12-15T14:03:46",
    "updated_at": "2026-12-15T14:25:00"
}
```

**错误**
响应体：
```json
{
    "detail": "仅技能创建者或管理员可以修改"
}
```

---

### 3.14 GET http://ip:port/skills/{skill_id}/references — 查询技能引用关系

#### 3.14.1 接口用途

查询哪些智能体引用了该技能（包括 draft 和 published 绑定）。调用前需要用户登录且对技能有读取权限。用于删除前的引用检查，确保不会破坏引用完整性。

#### 3.14.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.14.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/references
```

#### 3.14.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 引用记录 ID | string |
| agent_id | 智能体 ID | string |
| agent_name | 智能体名称 | string |
| source | 引用来源：draft（草稿绑定）或 published（发布版本绑定） | string |
| version | 绑定的技能版本号 | integer |
| status | 智能体状态 | string |
| has_update | 是否有新版本可用 | boolean |

#### 3.14.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "ref_001",
        "agent_id": "agent_abc",
        "agent_name": "客服助手",
        "source": "published",
        "version": 1,
        "status": "active",
        "has_update": false
    },
    {
        "id": "ref_002",
        "agent_id": "agent_def",
        "agent_name": "数据分析助手",
        "source": "draft",
        "version": 0,
        "status": "draft",
        "has_update": true
    }
]
```

**错误**
响应体：
```json
{
    "detail": "技能不存在或无权访问"
}
```

---

### 3.15 GET http://ip:port/skills/{skill_id}/test-runs — 查询测试运行记录

#### 3.15.1 接口用途

查询技能的所有测试运行记录。调用前需要用户登录且对技能有读取权限。返回的记录按创建时间降序排列，用于追溯测试历史和诊断问题。

#### 3.15.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| skill_id | string | 是 | path | 技能唯一标识 |

#### 3.15.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

路径参数：
```
/skills/skill_xyz789/test-runs
```

#### 3.15.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 测试运行记录 ID | string |
| skill_id | 技能 ID | string |
| fingerprint | 内容指纹 | string |
| validation_level | 验证级别：runtime（运行时）或 static（静态） | string |
| status | 测试状态：passed、failed、not_run | string |
| passed | 是否全部通过 | boolean |
| case_results | 每个测试用例的结果 | array |
| case_results[].id | 测试用例 ID | string |
| case_results[].name | 测试用例名称 | string |
| case_results[].passed | 是否通过 | boolean |
| case_results[].answer | 智能体回答 | string |
| case_results[].errors | 错误列表 | array |
| case_results[].tool_runs | 工具调用记录 | array |
| errors | 整体错误列表 | array |
| created_at | 创建时间 | string |

#### 3.15.5 出参示例

**正确**
响应体：
```json
[
    {
        "id": "str_001",
        "skill_id": "skill_xyz789",
        "fingerprint": "a1b2c3d4e5f6...",
        "validation_level": "runtime",
        "status": "passed",
        "passed": true,
        "case_results": [
            {
                "id": "case_001",
                "name": "正常查询",
                "passed": true,
                "answer": "客户 C001 的购买记录显示...",
                "errors": [],
                "tool_runs": [
                    {"tool": "query_customer", "arguments": {"customer_id": "C001"}, "success": true}
                ]
            }
        ],
        "errors": [],
        "created_at": "2026-12-15T14:10:00"
    },
    {
        "id": "str_002",
        "skill_id": "skill_xyz789",
        "fingerprint": "a1b2c3d4e5f6...",
        "validation_level": "static",
        "status": "not_run",
        "passed": false,
        "case_results": [],
        "errors": ["未配置真实测试执行器；仅完成静态依赖校验，没有验证技能行为"],
        "created_at": "2026-12-15T14:05:00"
    }
]
```

**错误**
响应体：
```json
{
    "detail": "技能不存在或无权访问"
}
```

---

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。

- 〔高风险·需人工补充〕§2 认证方式：代码中通过 `require_user` 依赖注入实现认证，但未明确展示具体的 JWT 签名算法、Token 有效期和刷新机制。需确认：1）JWT 使用的签名密钥和算法（HS256/RS256）；2）Token 有效期（config.py 中 ACCESS_TOKEN_EXPIRE_MINUTES=480，即 8 小时）；3）是否需要 Refresh Token 机制。
- 〔未知〕§3.10 测试超时时间：前端 skills.ts 第 128 行设置了 timeout: 600000（10 分钟），但后端未明确测试执行的超时限制。需确认 AgentService.ask() 是否有内置超时机制。
- 〔未知〕§3.11 并发发布冲突处理：spec.md 提到通过数据库唯一约束防止同一技能同一版本号的重复插入，但代码中未展示具体的 IntegrityError 捕获和重试逻辑。需确认高并发场景下的用户体验优化策略。
- 〔未知〕SkillTool 模型的实际用途：backend/app/models/skill_tool.py 定义了 SkillTool 模型，但在 skill_service.py 中仅在删除技能时级联删除 SkillTool 记录，未见创建或使用 SkillTool 的逻辑。需确认该模型是预留功能还是已被废弃。
- 〔未知〕execute_generated_skill() 的具体实现：skill_executor.py 第 56 行调用 execute_generated_skill(skill, params, db)，但该函数未在文件中定义。需确认该函数是否在其他文件中实现，或是待实现的功能。
- 〔未知〕沙箱执行的具体安全策略：skill_sandbox.py 仅封装了 UnifiedSandbox，但未展示具体的限制策略（如允许的导入模块列表、超时时间、内存限制等）。需查看 function_runtime/sandbox.py 的实现才能了解完整的安全机制。

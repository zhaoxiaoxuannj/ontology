---
capability_id: ontology-builder
capability_name: 本体自动构建器
api_type: rest
endpoint_count: 20
last_updated: 2026-12-15
---

# 接口画像：本体自动构建器

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/api/v1/builder/extract | REST | POST | 从文档流式抽取本体草稿 |
| http://ip:port/api/v1/builder/chat | REST | POST | 对话引导生成本体草稿 |
| http://ip:port/api/v1/builder/suggest-attributes | REST | POST | AI 补全对象属性建议 |
| http://ip:port/api/v1/builder/suggest-relations | REST | POST | AI 推断对象间关系建议 |
| http://ip:port/api/v1/builder/auto-map | REST | POST | 智能映射本体属性到数据列 |
| http://ip:port/api/v1/builder/suggest-columns | REST | POST | 给定资产推荐字段候选 |
| http://ip:port/api/v1/builder/hydrate | REST | POST | 四阶段水合验证演练 |
| http://ip:port/api/v1/builder/finalize | REST | POST | 发布草稿到本体工作室 |
| http://ip:port/api/v1/doc-builder/template | REST | GET | 下载本体建模业务文档模板 |
| http://ip:port/api/v1/doc-builder/upload | REST | POST | 上传文档并创建构建会话 |
| http://ip:port/api/v1/doc-builder/sessions/{session_id} | REST | GET | 查询文档构建会话状态 |
| http://ip:port/api/v1/doc-builder/chat | REST | POST | 多轮对话完善本体草稿 |
| http://ip:port/api/v1/doc-builder/mapping/preview | REST | POST | 预览本体属性与数据列映射 |
| http://ip:port/api/v1/doc-builder/mapping/apply | REST | POST | 应用映射关系到数据库 |
| http://ip:port/api/v1/ai-builder/tables | REST | GET | 列出已注册数据表 |
| http://ip:port/api/v1/ai-builder/tables/{table_name}/schema | REST | GET | 获取指定表的 schema |
| http://ip:port/api/v1/ai-builder/recommend-tables | REST | POST | 根据业务描述推荐相关表 |
| http://ip:port/api/v1/ai-builder/documents | REST | GET | 列出可用业务文档 |
| http://ip:port/api/v1/ai-builder/documents/content | REST | GET | 获取文档内容（截断为5000字符） |
| http://ip:port/api/v1/ai-builder/extract-ontology | REST | POST | 基于表和文档流式提取本体 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json（POST 请求体），multipart/form-data（文件上传）
- **认证方式**：〔高风险·需人工补充〕Bearer JWT（请求头 Authorization: Bearer <token>），Token有效期480分钟，从 config.py ACCESS_TOKEN_EXPIRE_MINUTES 配置
- **返回值包装**：无统一包装，直接返回业务对象或 SSE 事件流
- **日期格式**：ISO 8601（如 2026-12-15T14:03:46）
- **示例地址格式**：http://ip:port/api/v1/<接口路径>

## 3. 接口详述

### 3.1 POST http://ip:port/api/v1/builder/extract — 从文档流式抽取本体草稿

#### 3.1.1 接口用途

从用户上传的 Word/PDF/Excel/CSV/MD/TXT 文档中通过 LLM 流式抽取本体草稿（对象、属性、关系、规则、动作）。调用前需准备业务文档文件，调用后返回 SSE 事件流，逐个发送 entity_proposed、attr_proposed、relation_proposed、rule_suggested、action_suggested 事件。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | multipart/form-data |
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| session_id | string | 否 | form | 构建会话 ID，用于关联前端会话 |
| scenario | string | 否 | form | 场景标识 |
| files | file[] | 是 | form | 上传的业务文档文件列表，支持 .docx/.pdf/.xlsx/.csv/.md/.txt 格式，单文件最大大小由存储策略配置决定 |

#### 3.1.3 入参示例

请求头：
```
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```
-- 通过表单提交，files 字段包含一个或多个文件 --
```

#### 3.1.4 出参说明

SSE 事件流，每个事件为一行 JSON：

| 事件类型 | 说明 | 数据结构 |
|----------|------|---------|
| extract_started | 抽取开始 | {type: "extract_started", session_id: string, file_count: number} |
| file_parsing | 文件解析中 | {type: "file_parsing", file_name: string} |
| file_parsed | 文件解析完成 | {type: "file_parsed", file_name: string, text_length: number} |
| file_failed | 文件解析失败 | {type: "file_failed", file_name: string, error: string} |
| entity_proposed | 对象建议 | {type: "entity_proposed", name: string, display_name: string, tier: 1\|2\|3, primary_key: string, description: string, icon: string} |
| attr_proposed | 属性建议 | {type: "attr_proposed", entity_name: string, name: string, display_name: string, type: "string"\|"number"\|"date"\|"boolean"\|"enum", required: boolean, description: string} |
| relation_proposed | 关系建议 | {type: "relation_proposed", name: string, display_name: string, from_entity: string, to_entity: string, cardinality: "1:1"\|"1:N"\|"N:N", description: string} |
| rule_suggested | 规则建议 | {type: "rule_suggested", name: string, description: string, condition_hint: string, action_hint: string, target_entity: string, source_file: string} |
| action_suggested | 动作建议 | {type: "action_suggested", name: string, description: string, trigger_hint: string, effect_hint: string, target_entity: string, source_file: string} |
| extract_finished | 抽取完成 | {type: "extract_finished"} |
| error | 错误 | {type: "error", content: string} |

#### 3.1.5 出参示例

**正确**
响应体（SSE 事件流）：
```
data: {"type":"extract_started","session_id":"sess_abc123","file_count":1}

data: {"type":"file_parsing","file_name":"业务流程.docx"}

data: {"type":"file_parsed","file_name":"业务流程.docx","text_length":3521}

data: {"type":"entity_proposed","name":"Customer","display_name":"客户","tier":1,"primary_key":"id","description":"企业客户实体","icon":"👤"}

data: {"type":"attr_proposed","entity_name":"Customer","name":"customer_name","display_name":"客户名称","type":"string","required":true,"description":"客户全称"}

data: {"type":"attr_proposed","entity_name":"Customer","name":"contact_phone","display_name":"联系电话","type":"string","required":false,"description":"主要联系人电话"}

data: {"type":"relation_proposed","name":"places_order","display_name":"下单","from_entity":"Customer","to_entity":"Order","cardinality":"1:N","description":"客户可以下多个订单"}

data: {"type":"extract_finished"}

data: [DONE]
```

**错误**
响应体：
```
data: {"type":"error","content":"文档没有生成有效对象事件"}

data: [DONE]
```

---

### 3.2 POST http://ip:port/api/v1/builder/chat — 对话引导生成本体草稿

#### 3.2.1 接口用途

通过多轮对话引导用户从业务场景出发，联动数据资产与业务文档，生成本体对象、属性、关系、规则建议、动作建议。调用前需初始化构建会话，调用后返回 SSE 事件流，按四阶段推进（business-clarify → asset-select → doc-select → synthesize）。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/x-www-form-urlencoded |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| session_id | string | 否 | form | 构建会话 ID |
| message | string | 否 | form | 用户输入的消息，为空时系统会引导用户描述业务场景 |

#### 3.2.3 入参示例

请求头：
```
Content-Type: application/x-www-form-urlencoded
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```
session_id=sess_abc123&message=我需要管理客户订单和售后服务
```

#### 3.2.4 出参说明

SSE 事件流，包含以下类型：

| 事件类型 | 说明 | 数据结构 |
|----------|------|---------|
| thinking | LLM 思考中 | {type: "thinking", content: string} |
| assistant_reply | 助手回复 | {type: "assistant_reply", content: string} |
| tool_call | 工具调用 | {type: "tool_call", tool: string, args: object} |
| tool_result | 工具结果 | {type: "tool_result", tool: string, result: object, display_card?: string} |
| error | 错误 | {type: "error", content: string} |

#### 3.2.5 出参示例

**正确**
响应体（SSE 事件流）：
```
data: {"type":"assistant_reply","content":"为你匹配到了候选数据源，请勾选要纳入本体的资产"}

data: {"type":"tool_call","tool":"list_business_datasources","args":{"domain":"客户订单","keywords":["客户","订单"]}}

data: {"type":"tool_result","tool":"list_business_datasources","result":{"datasources":[{"id":"asset_001","name":"customers"},{"id":"asset_002","name":"orders"}]},"display_card":"asset_picker"}

data: [DONE]
```

**错误**
响应体：
```
data: {"type":"error","content":"LLM 调用失败: Connection timeout"}

data: [DONE]
```

---

### 3.3 POST http://ip:port/api/v1/builder/suggest-attributes — AI 补全对象属性建议

#### 3.3.1 接口用途

根据对象信息和已有属性，让 LLM 建议缺失的重要属性。调用前需提供对象基本信息和已有属性列表，调用后返回建议的属性数组。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| object_name | string | 是 | body | 对象英文名称（PascalCase） |
| display_name | string | 否 | body | 对象中文名称 |
| tier | int | 否 | body | 对象层级（1=T1核心，2=T2领域，3=T3场景），默认 2 |
| description | string | 否 | body | 对象业务描述 |
| existing_properties | array | 否 | body | 已有属性列表，每个元素包含 name（属性英文名）、displayName（中文名）、type（类型）、required（是否必填） |

#### 3.3.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "object_name": "Customer",
    "display_name": "客户",
    "tier": 1,
    "description": "企业客户实体，记录客户基本信息",
    "existing_properties": [
        {
            "name": "id",
            "displayName": "客户ID",
            "type": "string",
            "required": true
        },
        {
            "name": "customer_name",
            "displayName": "客户名称",
            "type": "string",
            "required": true
        }
    ]
}
```

#### 3.3.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| suggested_properties | 建议的属性列表，每个元素包含 name（属性英文名）、displayName（中文名）、type（类型：string/number/date/boolean/enum）、required（是否必填）、description（说明） | array |

#### 3.3.5 出参示例

**正确**
响应体：
```json
{
    "suggested_properties": [
        {
            "name": "contact_phone",
            "displayName": "联系电话",
            "type": "string",
            "required": false,
            "description": "主要联系人手机号码"
        },
        {
            "name": "email",
            "displayName": "电子邮箱",
            "type": "string",
            "required": false,
            "description": "客户联系邮箱"
        },
        {
            "name": "registration_date",
            "displayName": "注册日期",
            "type": "date",
            "required": true,
            "description": "客户注册时间"
        }
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "模型没有返回有效建议数组，请重试"
}
```

---

### 3.4 POST http://ip:port/api/v1/builder/suggest-relations — AI 推断对象间关系建议

#### 3.4.1 接口用途

根据一组业务对象及其属性，让 LLM 推断对象之间可能存在的关系。调用前需提供对象列表和已有关系列表，调用后返回建议的关系数组。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| objects | array | 是 | body | 对象列表，每个元素包含 name（对象英文名）、displayName（中文名）、tier（层级）、properties（属性名数组） |
| existing_relations | array | 否 | body | 已有关系列表，每个元素包含 source（源对象）、target（目标对象）、name（关系名） |

#### 3.4.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "objects": [
        {
            "name": "Customer",
            "displayName": "客户",
            "tier": 1,
            "properties": ["id", "customer_name", "contact_phone"]
        },
        {
            "name": "Order",
            "displayName": "订单",
            "tier": 2,
            "properties": ["id", "order_no", "amount", "customer_id"]
        }
    ],
    "existing_relations": []
}
```

#### 3.4.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| suggested_relations | 建议的关系列表，每个元素包含 name（关系英文名）、displayName（中文名）、source（源对象）、target（目标对象）、cardinality（基数：1:1/1:N/N:N）、relationType（关系类型：ObjectProperty/SymmetricProperty/TransitiveProperty/FunctionalProperty）、semanticType（语义类型：composition/event/inheritance/dependency/association）、description（说明） | array |

#### 3.4.5 出参示例

**正确**
响应体：
```json
{
    "suggested_relations": [
        {
            "name": "places_order",
            "displayName": "下单",
            "source": "Customer",
            "target": "Order",
            "cardinality": "1:N",
            "relationType": "ObjectProperty",
            "semanticType": "association",
            "description": "客户可以下多个订单"
        }
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "模型返回了无效关系建议，请重试"
}
```

---

### 3.5 POST http://ip:port/api/v1/builder/auto-map — 智能映射本体属性到数据列

#### 3.5.1 接口用途

根据 scope 或 asset_ids 匹配最优表和列，实现三层匹配逻辑：确定候选资产范围 → 对象名匹配表名 → 属性匹配列名。调用前需提供本体对象列表和可选的资产范围，调用后返回每个对象的映射结果。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| objects | array | 是 | body | 对象列表，每个元素包含 id（对象ID）、name（英文名）、displayName（中文名）、properties（属性列表，每个属性包含 name、type、description） |
| asset_ids | array | 否 | body | 指定资产 ID 列表，优先使用 |
| scope | string | 否 | body | 连接 ID，用于筛选该连接下的所有资产 |

#### 3.5.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "objects": [
        {
            "id": "obj_customer",
            "name": "Customer",
            "displayName": "客户",
            "properties": [
                {"name": "customer_name", "type": "string", "description": "客户名称"},
                {"name": "contact_phone", "type": "string", "description": "联系电话"}
            ]
        }
    ],
    "scope": "conn_mysql_prod"
}
```

#### 3.5.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| mappings | 映射结果字典，key 为对象 ID，value 包含 asset_id（匹配的资产 ID）、matched_tables（相关表列表，每个包含 asset_id、table_name、columns、score）、property_mappings（属性映射字典，key 为属性名，value 包含 column、score、asset_id） | object |

#### 3.5.5 出参示例

**正确**
响应体：
```json
{
    "mappings": {
        "obj_customer": {
            "asset_id": "asset_customers_table",
            "matched_tables": [
                {
                    "asset_id": "asset_customers_table",
                    "table_name": "customers",
                    "columns": ["id", "customer_name", "contact_phone", "email"],
                    "score": 2.85
                }
            ],
            "property_mappings": {
                "customer_name": {
                    "column": "customer_name",
                    "score": 0.95,
                    "asset_id": "asset_customers_table"
                },
                "contact_phone": {
                    "column": "contact_phone",
                    "score": 0.92,
                    "asset_id": "asset_customers_table"
                }
            }
        }
    }
}
```

---

### 3.6 POST http://ip:port/api/v1/builder/suggest-columns — 给定资产推荐字段候选

#### 3.6.1 接口用途

给定属性列表和资产 ID，返回每个属性的字段推荐排序。调用前需提供资产 ID 和属性列表，调用后返回每属性的候选字段列表（按分数降序排列，最多返回 top 5）。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| asset_id | string | 是 | body | 资产 ID |
| properties | array | 是 | body | 属性列表，每个元素包含 name（属性名）、type（类型）、description（描述） |

#### 3.6.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "asset_id": "asset_customers_table",
    "properties": [
        {"name": "customer_name", "type": "string", "description": "客户名称"},
        {"name": "contact_phone", "type": "string", "description": "联系电话"}
    ]
}
```

#### 3.6.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| suggestions | 建议列表，每个元素包含 property_name（属性名）、candidates（候选字段列表，每个包含 column、column_type、comment、score、tier（high/medium/low）、reason） | array |

#### 3.6.5 出参示例

**正确**
响应体：
```json
{
    "suggestions": [
        {
            "property_name": "customer_name",
            "candidates": [
                {
                    "column": "customer_name",
                    "column_type": "varchar(128)",
                    "comment": "客户名称",
                    "score": 0.95,
                    "tier": "high",
                    "reason": "名称完全匹配"
                },
                {
                    "column": "name",
                    "column_type": "varchar(128)",
                    "comment": "名称",
                    "score": 0.65,
                    "tier": "medium",
                    "reason": "部分匹配"
                }
            ]
        }
    ]
}
```

---

### 3.7 POST http://ip:port/api/v1/builder/hydrate — 四阶段水合验证演练

#### 3.7.1 接口用途

执行四阶段流式水合验证，验证本体草稿与真实数据的映射关系。四个阶段依次为：ingest（连接验证+schema同步+预览+画像）、instantiate（属性↔列映射验证）、match（关系JOIN key验证+样本JOIN）、strategy（PK唯一性+必填字段空值率检查）。调用前需完成映射配置并选择参与验证的数据源，调用后返回 SSE 事件流。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| session_id | string | 否 | body | 构建会话 ID |
| asset_ids | array | 是 | body | 参与验证的资产 ID 列表 |
| objects | array | 是 | body | 本体对象列表，每个包含 name、properties（含 source_asset_id、source_column）、backing_asset_ids |
| relations | array | 否 | body | 关系列表，每个包含 name、source、target、sourceField、targetField |

#### 3.7.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "session_id": "sess_abc123",
    "asset_ids": ["asset_customers_table", "asset_orders_table"],
    "objects": [
        {
            "name": "Customer",
            "properties": [
                {"name": "id", "source_asset_id": "asset_customers_table", "source_column": "id"},
                {"name": "customer_name", "source_asset_id": "asset_customers_table", "source_column": "customer_name"}
            ],
            "backing_asset_ids": ["asset_customers_table"]
        }
    ],
    "relations": []
}
```

#### 3.7.4 出参说明

SSE 事件流，包含以下类型：

| 事件类型 | 说明 | 数据结构 |
|----------|------|---------|
| hydrate_started | 演练开始 | {type: "hydrate_started", session_id: string} |
| phase_log | 阶段日志 | {type: "phase_log", phase: string, level: "INFO"\|"WARN"\|"ERR", msg: string} |
| phase_complete | 阶段完成 | {type: "phase_complete", phase: "ingest"\|"instantiate"\|"match"\|"strategy", status: "pass"\|"warn"\|"error", metrics: array} |
| drill_complete | 演练完成 | {type: "drill_complete", result: object, status: "pass"\|"warn"\|"error"} |
| error | 错误 | {type: "error", content: string} |

#### 3.7.5 出参示例

**正确**
响应体（SSE 事件流）：
```
data: {"type":"hydrate_started","session_id":"sess_abc123"}

data: {"type":"phase_log","phase":"ingest","level":"INFO","msg":"正在验证连接..."}

data: {"type":"phase_log","phase":"ingest","level":"INFO","msg":"连接验证通过"}

data: {"type":"phase_complete","phase":"ingest","status":"pass","metrics":[{"asset_id":"asset_customers_table","row_count":1523,"null_rate":0.02}]}

data: {"type":"phase_complete","phase":"instantiate","status":"pass","matches":[{"property":"customer_name","column":"customer_name","score":0.95}]}

data: {"type":"phase_complete","phase":"match","status":"pass","join_result":{"success":true,"sample_count":10}}

data: {"type":"phase_complete","phase":"strategy","status":"pass","result":{"pk_unique":true,"required_null_rate":0.01}}

data: {"type":"drill_complete","result":{"overall_status":"pass"},"status":"pass"}

data: [DONE]
```

**错误**
响应体：
```
data: {"type":"phase_log","phase":"ingest","level":"ERR","msg":"未找到可用数据资产，请在映射页绑定数据源"}

data: {"type":"drill_complete","result":{"overall_status":"error"},"status":"error"}

data: [DONE]
```

---

### 3.8 POST http://ip:port/api/v1/builder/finalize — 发布草稿到本体工作室

#### 3.8.1 接口用途

将 builder 草稿一次性落库：每个对象创建 OntologyEntity + EntityAttribute；若 backing_asset_ids 非空，自动创建 primary ObjectBinding（含 field_mappings）。调用前需完成三步流程（抽取/审核→映射→水合验证），调用后在本体工作室创建正式的本体版本。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| objects | array | 是 | body | 对象列表，每个包含 name（对象英文名）、displayName（中文名）、tier（层级）、namespace（命名空间）、description（描述）、primaryKey（主键属性名）、properties（属性列表，每个包含 name、displayName、type、required、description、source_asset_id、source_column、transform）、backing_asset_ids（绑定的资产 ID 列表）、enrichment_bindings（补充绑定规则列表） |
| relations | array | 否 | body | 关系列表，每个包含 name（关系英文名）、displayName（中文名）、source（源对象名）、target（目标对象名）、cardinality（基数）、relationType（关系类型）、sourceField（源字段）、targetField（目标字段）、description（描述） |
| scenario_codes | array | 否 | body | 场景 code 列表，本批发布对象统一归属的场景 |
| ontology_id | string | 否 | body | 归属本体 ID，从本体详情新建对象时传入 |
| actions | array | 否 | body | 动作列表 |
| document_session_id | string | 否 | body | 文档会话 ID |

#### 3.8.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "objects": [
        {
            "name": "Customer",
            "displayName": "客户",
            "tier": 1,
            "namespace": "crm",
            "description": "企业客户实体",
            "primaryKey": "id",
            "properties": [
                {
                    "name": "id",
                    "displayName": "客户ID",
                    "type": "string",
                    "required": true,
                    "description": "客户唯一标识",
                    "source_asset_id": "asset_customers_table",
                    "source_column": "id"
                },
                {
                    "name": "customer_name",
                    "displayName": "客户名称",
                    "type": "string",
                    "required": true,
                    "description": "客户全称",
                    "source_asset_id": "asset_customers_table",
                    "source_column": "customer_name"
                }
            ],
            "backing_asset_ids": ["asset_customers_table"],
            "enrichment_bindings": []
        }
    ],
    "relations": [],
    "scenario_codes": ["customer_management"],
    "ontology_id": "ontology_001",
    "actions": [],
    "document_session_id": "doc_sess_123"
}
```

#### 3.8.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| created_entities | 创建的实体数量 | int |
| created_bindings | 创建的绑定数量 | int |
| created_relations | 创建的关系数量 | int |
| created_actions | 创建的动作数量 | int |
| warnings | 警告信息列表 | array |
| skipped | 跳过的实体数量（已存在） | int |
| total | 总对象数 | int |
| entity_ids | 对象名到实际 entity.id 的映射字典 | object |
| ontology_id | 本体 ID | string |
| state | 状态，固定为 "saved" | string |

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "created_entities": 1,
    "created_bindings": 1,
    "created_relations": 0,
    "created_actions": 0,
    "warnings": [],
    "skipped": 0,
    "total": 1,
    "entity_ids": {
        "Customer": "e5d8a3b1-4c2f-5a6e-8d9c-1b2a3c4d5e6f"
    },
    "ontology_id": "ontology_001",
    "state": "saved"
}
```

**错误**
响应体：
```json
{
    "detail": "资产不可用: asset_invalid_id"
}
```

---

### 3.9 GET http://ip:port/api/v1/doc-builder/template — 下载本体建模业务文档模板

#### 3.9.1 接口用途

下载本体建模业务文档模板 Markdown 文件，供用户填写业务信息后上传。调用前无需任何参数，调用后返回 Markdown 文件。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

无

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：无（GET 请求）

#### 3.9.4 出参说明

返回 Markdown 文件，文件名：本体建模业务文档模板.md

#### 3.9.5 出参示例

**正确**
响应体：Markdown 文件内容

---

### 3.10 POST http://ip:port/api/v1/doc-builder/upload — 上传文档并创建构建会话

#### 3.10.1 接口用途

上传业务文档并创建构建会话，解析文档内容为纯文本后保存到数据库。调用前需准备业务文档文件，调用后返回会话 ID 和文件列表。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | multipart/form-data |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| files | file[] | 是 | form | 上传的业务文档文件列表，支持 .docx/.pdf/.xlsx/.csv/.md/.txt 格式 |

#### 3.10.3 入参示例

请求头：
```
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```
-- 通过表单提交，files 字段包含一个或多个文件 --
```

#### 3.10.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| session_id | 会话 ID | string |
| files | 文件列表，每个包含 name（文件名）、size（文件大小）、type（文件类型）、content_preview（内容预览，前200字符） | array |

#### 3.10.5 出参示例

**正确**
响应体：
```json
{
    "session_id": "doc_sess_abc123",
    "files": [
        {
            "name": "业务流程.docx",
            "size": 45678,
            "type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "content_preview": "第一章 客户管理\n\n客户是企业的重要资产..."
        }
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "文档 业务流程.docx 无法解析: Invalid zip file"
}
```

---

### 3.11 GET http://ip:port/api/v1/doc-builder/sessions/{session_id} — 查询文档构建会话状态

#### 3.11.1 接口用途

查询指定会话的历史对话记录和当前本体状态。调用前需提供会话 ID，调用后返回会话的 history 和 current_ontology。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| session_id | string | 是 | 会话 ID |

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3.11.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| session_id | 会话 ID | string |
| history | 对话历史数组，每个元素包含 role（user/assistant）、content（消息内容） | array |
| current_ontology | 当前本体状态，包含 objects、attributes、relations 等 | object |

#### 3.11.5 出参示例

**正确**
响应体：
```json
{
    "session_id": "doc_sess_abc123",
    "history": [
        {"role": "user", "content": "请帮我识别客户相关的业务对象"},
        {"role": "assistant", "content": "我识别到以下对象：客户、订单..."}
    ],
    "current_ontology": {
        "objects": [
            {"name": "Customer", "display_name": "客户", "tier": 1}
        ]
    }
}
```

**错误**
响应体：
```json
{
    "detail": "文档构建会话不存在或不可访问"
}
```

---

### 3.12 POST http://ip:port/api/v1/doc-builder/chat — 多轮对话完善本体草稿

#### 3.12.1 接口用途

在已有会话基础上进行多轮对话，逐步完善本体草稿。调用前需提供会话 ID 和用户消息，调用后返回 SSE 事件流。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| session_id | string | 是 | body | 会话 ID |
| message | string | 否 | body | 用户消息，为空时使用业务描述 |
| business_desc | string | 否 | body | 业务描述 |

#### 3.12.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "session_id": "doc_sess_abc123",
    "message": "请增加一个客户等级属性",
    "business_desc": "客户管理系统"
}
```

#### 3.12.4 出参说明

SSE 事件流，事件类型同 3.2 节。

#### 3.12.5 出参示例

**正确**
响应体（SSE 事件流）：
```
data: {"type":"assistant_reply","content":"已为客户对象增加 customer_level 属性"}

data: {"type":"current_ontology","objects":[{"name":"Customer","properties":[{"name":"customer_level","type":"string"}]}]}

data: [DONE]
```

---

### 3.13 POST http://ip:port/api/v1/doc-builder/mapping/preview — 预览本体属性与数据列映射

#### 3.13.1 接口用途

预览本体属性与数据列的映射关系，在用户确认前展示映射结果。调用前需提供映射结果和本体 ID，调用后返回预览结果。

#### 3.13.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| session_id | string | 是 | body | 会话 ID |
| mapping_result | object | 是 | body | 映射结果，包含 entities（实体列表）、relations（关系列表） |
| ontology_id | string | 否 | body | 本体 ID |

#### 3.13.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "session_id": "doc_sess_abc123",
    "mapping_result": {
        "entities": [
            {
                "name": "Customer",
                "displayName": "客户",
                "primaryKey": "id",
                "properties": [
                    {"name": "id", "source_asset_id": "asset_001", "source_column": "id"},
                    {"name": "customer_name", "source_asset_id": "asset_001", "source_column": "name"}
                ]
            }
        ],
        "relations": []
    },
    "ontology_id": "ontology_001"
}
```

#### 3.13.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| items | 预览项列表，每个包含 entity_name（实体名）、entity_id（实体 ID）、asset_id（资产 ID）、field_mappings（字段映射列表，每个包含 attribute_id、source_column） | array |

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "items": [
        {
            "entity_name": "Customer",
            "entity_id": "e5d8a3b1-4c2f-5a6e-8d9c-1b2a3c4d5e6f",
            "asset_id": "asset_001",
            "field_mappings": [
                {"attribute_id": "attr_001", "source_column": "id"},
                {"attribute_id": "attr_002", "source_column": "name"}
            ]
        }
    ]
}
```

---

### 3.14 POST http://ip:port/api/v1/doc-builder/mapping/apply — 应用映射关系到数据库

#### 3.14.1 接口用途

将预览后的映射关系应用到数据库，创建或更新 ObjectBinding 记录。调用前需先调用 preview 接口，调用后持久化映射关系。

#### 3.14.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| session_id | string | 是 | body | 会话 ID |
| items | array | 是 | body | 映射项列表，每个包含 entity_name（实体名）、entity_id（实体 ID）、asset_id（资产 ID）、conflict_action（冲突处理：overwrite/keep）、field_mappings（字段映射列表） |
| ontology_id | string | 否 | body | 本体 ID |
| mapping_result | object | 否 | body | 映射结果，用于校验一致性 |

#### 3.14.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "session_id": "doc_sess_abc123",
    "items": [
        {
            "entity_name": "Customer",
            "entity_id": "e5d8a3b1-4c2f-5a6e-8d9c-1b2a3c4d5e6f",
            "asset_id": "asset_001",
            "conflict_action": "overwrite",
            "field_mappings": [
                {"attribute_id": "attr_001", "source_column": "id"},
                {"attribute_id": "attr_002", "source_column": "name"}
            ]
        }
    ],
    "ontology_id": "ontology_001"
}
```

#### 3.14.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| applied | 应用的映射数量 | int |
| items | 应用后的映射项列表，结构与 preview 相同 | array |

#### 3.14.5 出参示例

**正确**
响应体：
```json
{
    "applied": 1,
    "items": [
        {
            "entity_name": "Customer",
            "entity_id": "e5d8a3b1-4c2f-5a6e-8d9c-1b2a3c4d5e6f",
            "asset_id": "asset_001",
            "field_mappings": [
                {"attribute_id": "attr_001", "source_column": "id"},
                {"attribute_id": "attr_002", "source_column": "name"}
            ]
        }
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "资产与当前映射结果不一致，请重新预览"
}
```

---

### 3.15 GET http://ip:port/api/v1/ai-builder/tables — 列出已注册数据表

#### 3.15.1 接口用途

列出系统中所有已注册的数据表资产。调用前无需参数，调用后返回表列表。

#### 3.15.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

#### 3.15.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3.15.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| tables | 表列表，每个包含 id（资产 ID）、name（表名）、alias（别名）、connection_id（连接 ID） | array |

#### 3.15.5 出参示例

**正确**
响应体：
```json
{
    "tables": [
        {"id": "asset_001", "name": "customers", "alias": "客户表", "connection_id": "conn_mysql_prod"},
        {"id": "asset_002", "name": "orders", "alias": "订单表", "connection_id": "conn_mysql_prod"}
    ]
}
```

---

### 3.16 GET http://ip:port/api/v1/ai-builder/tables/{table_name}/schema — 获取指定表的 schema

#### 3.16.1 接口用途

获取指定表的字段 schema 信息。调用前需提供表名，调用后返回字段列表。

#### 3.16.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**路径参数**

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| table_name | string | 是 | 表名 |

#### 3.16.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3.16.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| table_name | 表名 | string |
| fields | 字段列表，每个包含 name（字段名）、type（字段类型）、comment（注释） | array |

#### 3.16.5 出参示例

**正确**
响应体：
```json
{
    "table_name": "customers",
    "fields": [
        {"name": "id", "type": "bigint", "comment": "主键"},
        {"name": "customer_name", "type": "varchar(128)", "comment": "客户名称"},
        {"name": "contact_phone", "type": "varchar(20)", "comment": "联系电话"}
    ]
}
```

**错误**
响应体：
```json
{
    "detail": "表 customers 不存在或未注册"
}
```

---

### 3.17 POST http://ip:port/api/v1/ai-builder/recommend-tables — 根据业务描述推荐相关表

#### 3.17.1 接口用途

根据用户输入的业务描述，用 LLM 从候选数据表中推荐相关的表。调用前需提供业务描述，调用后返回推荐的表 ID 列表。

#### 3.17.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| business_desc | string | 是 | body | 业务描述，如"客户订单管理" |

#### 3.17.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "business_desc": "客户订单管理"
}
```

#### 3.17.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| tables | 所有候选表列表 | array |
| recommended | 推荐的表 ID 列表 | array |

#### 3.17.5 出参示例

**正确**
响应体：
```json
{
    "tables": [
        {"id": "asset_001", "name": "customers"},
        {"id": "asset_002", "name": "orders"},
        {"id": "asset_003", "name": "products"}
    ],
    "recommended": ["asset_001", "asset_002"]
}
```

**错误**
响应体：
```json
{
    "detail": "模型未返回有效的资产推荐 JSON，请重试"
}
```

---

### 3.18 GET http://ip:port/api/v1/ai-builder/documents — 列出可用业务文档

#### 3.18.1 接口用途

列出系统中可用的业务文档，包括已注册的文档资产和 MinIO 文档库中的文档。调用前可选 prefix 参数过滤，调用后返回文档列表。

#### 3.18.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**查询参数**

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| prefix | string | 否 | 文件名前缀过滤 |

#### 3.18.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3.18.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| documents | 文档列表，每个包含 key（文档键）、title（标题）、size（文件大小）、last_modified（最后修改时间） | array |
| warning | 警告信息，MinIO 不可用时返回 | string |

#### 3.18.5 出参示例

**正确**
响应体：
```json
{
    "documents": [
        {"key": "asset:asset_doc_001", "title": "业务流程文档", "size": 45678, "last_modified": "2026-12-15T10:00:00"},
        {"key": "docs/customer_guide.pdf", "title": "客户指南", "size": 123456, "last_modified": "2026-12-14T15:30:00"}
    ],
    "warning": null
}
```

---

### 3.19 GET http://ip:port/api/v1/ai-builder/documents/content — 获取文档内容（截断为5000字符）

#### 3.19.1 接口用途

获取指定文档的内容，内容被截断为前 5000 字符以平衡上下文长度和响应速度。调用前需提供文档 key，调用后返回文档内容。

#### 3.19.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token |

**查询参数**

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| key | string | 是 | 文档键，如 "asset:asset_doc_001" 或 "docs/file.pdf" |

#### 3.19.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3.19.4 出参说明

| 字段 | 说明 | 数据类型 |
|------|------|---------|
| key | 文档键 | string |
| content | 文档内容（前5000字符） | string |
| truncated | 是否被截断 | boolean |
| total_chars | 总字符数 | int |

#### 3.19.5 出参示例

**正确**
响应体：
```json
{
    "key": "asset:asset_doc_001",
    "content": "第一章 客户管理\n\n客户是企业的重要资产...",
    "truncated": true,
    "total_chars": 8523
}
```

**错误**
响应体：
```json
{
    "detail": "文档不存在或无权访问"
}
```

---

### 3.20 POST http://ip:port/api/v1/ai-builder/extract-ontology — 基于表和文档流式提取本体

#### 3.20.1 接口用途

结合表 schema 和文档内容，流式输出生成的本体草稿。调用前需选择数据表和文档，调用后返回 SSE 事件流。

#### 3.20.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |
| Authorization | string | 是 | header | Bearer JWT Token |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| table_names | array | 是 | body | 表名列表 |
| document_keys | array | 否 | body | 文档键列表 |
| business_desc | string | 是 | body | 业务描述 |

#### 3.20.3 入参示例

请求头：
```
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

请求体：
```json
{
    "table_names": ["customers", "orders"],
    "document_keys": ["asset:asset_doc_001"],
    "business_desc": "客户订单管理系统"
}
```

#### 3.20.4 出参说明

SSE 事件流，事件类型同 3.1 节的 extract 接口。

#### 3.20.5 出参示例

**正确**
响应体（SSE 事件流）：
```
data: {"type":"entity_proposed","name":"Customer","display_name":"客户","tier":1,"primary_key":"id","description":"客户实体","icon":"👤"}

data: {"type":"attr_proposed","entity_name":"Customer","name":"customer_name","display_name":"客户名称","type":"string","required":true,"description":"客户全称"}

data: {"type":"extract_finished"}

data: [DONE]
```

---

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 〔高风险·需人工补充〕第 2 节"认证方式"：Bearer JWT Token 有效期为 480 分钟（从 config.py ACCESS_TOKEN_EXPIRE_MINUTES 配置），但具体的 JWT 签发规则、刷新机制、权限校验逻辑需人工补充
- 端点机制覆盖情况：
  - 机制 A（FastAPI Router）：已覆盖所有端点，包括 builder.py（8个端点）、doc_builder.py（6个端点）、ai_builder_v2.py（6个端点）
  - 机制 B/C/D：本项目未使用配置/XML路由、约定路由或代码注册机制

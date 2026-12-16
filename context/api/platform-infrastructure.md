---
capability_id: platform-infrastructure
capability_name: 平台共享基础设施
api_type: rest
endpoint_count: 21
last_updated: 2026-12-15
---

# 接口画像：平台共享基础设施

## 1. 接口清单

| 接口路径 | 协议 | 方法 | 用途一句话 |
|---------|------|------|-----------|
| http://ip:port/api/v1/auth/login | REST | POST | 用户登录认证 |
| http://ip:port/api/v1/auth/refresh | REST | POST | Token刷新 |
| http://ip:port/api/v1/auth/logout | REST | POST | 用户登出 |
| http://ip:port/api/v1/auth/me | REST | GET | 获取当前用户信息 |
| http://ip:port/api/v1/auth/users | REST | GET | 查询用户列表 |
| http://ip:port/api/v1/auth/users | REST | POST | 创建新用户 |
| http://ip:port/api/v1/auth/users/{user_id} | REST | PUT | 更新用户信息 |
| http://ip:port/api/v1/auth/users/{user_id}/status | REST | PUT | 切换用户启用状态 |
| http://ip:port/api/v1/auth/users/{user_id}/reset-password | REST | POST | 重置用户密码 |
| http://ip:port/api/v1/auth/roles | REST | GET | 查询角色列表 |
| http://ip:port/api/v1/auth/permissions/modules | REST | GET | 查询权限模块列表 |
| http://ip:port/api/v1/auth/roles/{role_key}/permissions | REST | PUT | 更新角色权限配置 |
| http://ip:port/api/v1/auth/sso/config | REST | GET | 查询SSO配置状态 |
| http://ip:port/api/v1/auth/sso/start | REST | GET | 发起SSO单点登录 |
| http://ip:port/api/v1/auth/sso/callback | REST | GET | SSO回调处理 |
| http://ip:port/api/v1/auth/sso/exchange | REST | POST | SSO票据交换Token |
| http://ip:port/api/v1/system-config | REST | GET | 获取全部系统配置 |
| http://ip:port/api/v1/system-config | REST | PUT | 批量保存系统配置 |
| http://ip:port/api/v1/system-config/ai/models | REST | GET | 获取AI模型列表 |
| http://ip:port/api/v1/system-config/ai/models | REST | PUT | 保存AI模型列表 |
| http://ip:port/api/v1/system-config/ai/models/test | REST | POST | 测试AI模型连通性 |

## 2. 接口调用请求说明

- **风格**：RESTful
- **编码**：UTF-8
- **Content-Type**：application/json
- **认证方式**：Bearer JWT（请求头 Authorization: Bearer <token>），Access Token有效期由系统配置的auth.session_timeout决定（默认30分钟），Refresh Token有效期7天
- **返回值包装**：无统一包装，直接返回业务对象或Pydantic Schema定义的结构
- **日期格式**：ISO 8601格式（如2024-01-15T10:30:00）
- **示例地址格式**：http://ip:port/api/v1/<接口路径>

## 3. 接口详述

### 3.1 POST http://ip:port/api/v1/auth/login — 用户登录认证

#### 3.1.1 接口用途

验证用户名和密码后签发access token和refresh token。调用前需确保用户账号已创建且处于激活状态。成功后返回JWT令牌和用户信息，同时更新用户的最后登录时间。

#### 3.1.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| username | string | 是 | body | 用户名，用于身份验证 |
| password | string | 是 | body | 密码，明文传输后在服务端进行bcrypt哈希比对 |

#### 3.1.3 入参示例

请求头：
```
Content-Type: application/json
```

请求体：
```json
{
    "username": "admin",
    "password": "Admin@123456"
}
```

#### 3.1.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| token | access JWT令牌，用于后续API调用的身份认证|string|
| refresh_token | refresh JWT令牌，用于token过期时换取新的access token|string|
| user.id | 用户唯一标识|string|
| user.username | 用户名|string|
| user.name | 用户显示名称|string|
| user.role | 用户角色，可选值：admin、viewer、operator|string|
| user.permissions | 用户拥有的权限列表|array[string]|

#### 3.1.5 出参示例

**正确**
响应体：
```json
{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQ4NjY0MDAsInR5cGUiOiJyZWZyZXNoIn0.yyyyy",
    "user": {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "username": "admin",
        "name": "系统管理员",
        "role": "admin",
        "permissions": ["admin:users", "entity:read", "entity:write", "rule:read", "rule:write", "strategy:read", "strategy:execute", "audit:read"]
    }
}
```

**错误**
响应体：
```json
{
    "detail": "用户名或密码错误"
}
```

---

### 3.2 POST http://ip:port/api/v1/auth/refresh — Token刷新

#### 3.2.1 接口用途

使用未过期的refresh token换取新的access token和refresh token。调用前需确保refresh token有效且未被吊销。成功后返回新的双令牌对，前端应更新本地存储的token。

#### 3.2.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| refresh_token | string | 是 | body | 当前有效的refresh token |

#### 3.2.3 入参示例

请求头：
```
Content-Type: application/json
```

请求体：
```json
{
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQ4NjY0MDAsInR5cGUiOiJyZWZyZXNoIn0.yyyyy"
}
```

#### 3.2.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| token | 新签发的access JWT令牌|string|
| refresh_token | 新签发的refresh JWT令牌|string|

#### 3.2.5 出参示例

**正确**
响应体：
```json
{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjUyMDAsInR5cGUiOiJhY2Nlc3MifQ.zzzzz",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQ4NzAwMDAsInR5cGUiOiJyZWZyZXNoIn0.wwwww"
}
```

**错误**
响应体：
```json
{
    "detail": "refresh token 无效或已过期"
}
```

---

### 3.3 POST http://ip:port/api/v1/auth/logout — 用户登出

#### 3.3.1 接口用途

将当前用户的token_version递增，使所有旧token立即失效。调用前需携带有效的access token。成功后该用户的所有会话将被强制退出，需重新登录。

#### 3.3.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

无

#### 3.3.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.3.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果提示|string|

#### 3.3.5 出参示例

**正确**
响应体：
```json
{
    "message": "所有会话已退出"
}
```

---

### 3.4 GET http://ip:port/api/v1/auth/me — 获取当前用户信息

#### 3.4.1 接口用途

获取当前登录用户的详细信息及权限列表。调用前需携带有效的access token。成功返回用户基本资料和基于角色的权限集合。

#### 3.4.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

无

#### 3.4.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.4.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 用户唯一标识|string|
| username | 用户名|string|
| name | 用户显示名称|string|
| role | 用户角色，可选值：admin、viewer、operator|string|
| permissions | 用户拥有的权限列表|array[string]|

#### 3.4.5 出参示例

**正确**
响应体：
```json
{
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "username": "admin",
    "name": "系统管理员",
    "role": "admin",
    "permissions": ["admin:users", "entity:read", "entity:write", "rule:read", "rule:write", "strategy:read", "strategy:execute", "audit:read"]
}
```

---

### 3.5 GET http://ip:port/api/v1/auth/users — 查询用户列表

#### 3.5.1 接口用途

分页查询系统中的用户列表，支持按关键词、角色、激活状态筛选。需要admin权限。返回用户基本信息和分页元数据。

#### 3.5.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| page | int | 否 | query | 页码，从1开始，默认1 |
| page_size | int | 否 | query | 每页数量，范围5-100，默认20 |
| keyword | string | 否 | query | 搜索关键词，匹配用户名、姓名或邮箱 |
| role | string | 否 | query | 按角色筛选，可选值：admin、viewer、operator |
| is_active | boolean | 否 | query | 按激活状态筛选 |

#### 3.5.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无（参数通过 URL path/query 传递）

#### 3.5.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| items | 用户列表|array[object]|
| items[].id | 用户唯一标识|string|
| items[].username | 用户名|string|
| items[].name | 用户显示名称|string|
| items[].email | 邮箱地址，可能为null|string|null|
| items[].role | 用户角色|string|
| items[].is_active | 是否激活|boolean|
| items[].last_login_at | 最后登录时间，ISO 8601格式，可能为null|string|null|
| items[].created_at | 创建时间，ISO 8601格式，可能为null|string|null|
| total | 总记录数|int|
| page | 当前页码|int|
| page_size | 每页数量|int|

#### 3.5.5 出参示例

**正确**
响应体：
```json
{
    "items": [
        {
            "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "username": "admin",
            "name": "系统管理员",
            "email": "admin@example.com",
            "role": "admin",
            "is_active": true,
            "last_login_at": "2024-12-15T10:30:00",
            "created_at": "2024-01-01T00:00:00"
        },
        {
            "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
            "username": "viewer01",
            "name": "张三",
            "email": "zhangsan@example.com",
            "role": "viewer",
            "is_active": true,
            "last_login_at": "2024-12-14T15:20:00",
            "created_at": "2024-06-15T08:00:00"
        }
    ],
    "total": 2,
    "page": 1,
    "page_size": 20
}
```

---

### 3.6 POST http://ip:port/api/v1/auth/users — 创建新用户

#### 3.6.1 接口用途

创建新用户账号。需要admin权限。密码必须符合系统配置的复杂度要求（默认至少8位，包含大小写字母和数字）。创建成功后返回用户基本信息。

#### 3.6.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| username | string | 是 | body | 用户名，必须唯一 |
| password | string | 是 | body | 密码，需满足复杂度要求 |
| name | string | 是 | body | 用户显示名称 |
| email | string | 否 | body | 邮箱地址 |
| role | string | 是 | body | 用户角色，可选值：admin、viewer、operator |

#### 3.6.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "username": "operator01",
    "password": "Operator@123",
    "name": "李四",
    "email": "lisi@example.com",
    "role": "operator"
}
```

#### 3.6.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 用户唯一标识|string|
| username | 用户名|string|
| name | 用户显示名称|string|
| email | 邮箱地址，可能为null|string|null|
| role | 用户角色|string|
| is_active | 是否激活，默认为true|boolean|
| last_login_at | 最后登录时间，新建用户为null|string|null|
| created_at | 创建时间，ISO 8601格式|string|

#### 3.6.5 出参示例

**正确**
响应体：
```json
{
    "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "username": "operator01",
    "name": "李四",
    "email": "lisi@example.com",
    "role": "operator",
    "is_active": true,
    "last_login_at": null,
    "created_at": "2024-12-15T14:00:00"
}
```

**错误**
响应体：
```json
{
    "detail": "用户名已存在"
}
```

---

### 3.7 PUT http://ip:port/api/v1/auth/users/{user_id} — 更新用户信息

#### 3.7.1 接口用途

更新指定用户的基本信息。需要admin权限。可修改姓名、邮箱、角色和激活状态。修改角色或激活状态时会递增token_version使旧token失效。系统会确保至少保留一个拥有admin:users权限的激活账号。

#### 3.7.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| user_id | string | 是 | path | 用户唯一标识 |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| name | string | 否 | body | 用户显示名称 |
| email | string | 否 | body | 邮箱地址 |
| role | string | 否 | body | 用户角色，可选值：admin、viewer、operator |
| is_active | boolean | 否 | body | 是否激活 |

#### 3.7.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "name": "张三（更新）",
    "email": "zhangsan_new@example.com",
    "role": "operator",
    "is_active": true
}
```

#### 3.7.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 用户唯一标识|string|
| username | 用户名|string|
| name | 用户显示名称|string|
| email | 邮箱地址，可能为null|string|null|
| role | 用户角色|string|
| is_active | 是否激活|boolean|
| last_login_at | 最后登录时间，ISO 8601格式，可能为null|string|null|
| created_at | 创建时间，ISO 8601格式|string|

#### 3.7.5 出参示例

**正确**
响应体：
```json
{
    "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "username": "viewer01",
    "name": "张三（更新）",
    "email": "zhangsan_new@example.com",
    "role": "operator",
    "is_active": true,
    "last_login_at": "2024-12-14T15:20:00",
    "created_at": "2024-06-15T08:00:00"
}
```

---

### 3.8 PUT http://ip:port/api/v1/auth/users/{user_id}/status — 切换用户启用状态

#### 3.8.1 接口用途

快速切换用户的激活/禁用状态。需要admin权限。禁用用户会递增token_version使其所有token失效。系统会确保至少保留一个拥有admin:users权限的激活账号。

#### 3.8.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| user_id | string | 是 | path | 用户唯一标识 |

**请求体参数**

无

#### 3.8.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.8.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| id | 用户唯一标识|string|
| is_active | 切换后的激活状态|boolean|

#### 3.8.5 出参示例

**正确**
响应体：
```json
{
    "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "is_active": false
}
```

---

### 3.9 POST http://ip:port/api/v1/auth/users/{user_id}/reset-password — 重置用户密码

#### 3.9.1 接口用途

管理员为用户重置密码。需要admin权限。新密码必须符合系统配置的复杂度要求。重置后会递增token_version使该用户的所有旧token失效。

#### 3.9.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| user_id | string | 是 | path | 用户唯一标识 |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| new_password | string | 是 | body | 新密码，需满足复杂度要求 |

#### 3.9.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "new_password": "NewPass@123"
}
```

#### 3.9.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果提示|string|

#### 3.9.5 出参示例

**正确**
响应体：
```json
{
    "message": "密码已重置"
}
```

---

### 3.10 GET http://ip:port/api/v1/auth/roles — 查询角色列表

#### 3.10.1 接口用途

获取系统中所有角色的详细信息，包括角色名称、描述、权限列表和关联用户数。需要admin权限。

#### 3.10.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

无

#### 3.10.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.10.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| [].key | 角色标识，可选值：admin、viewer、operator|string|
| [].label | 角色显示名称|string|
| [].description | 角色描述|string|
| [].permissions | 角色拥有的权限列表|array[string]|
| [].user_count | 拥有该角色的用户数量|int|
| [].is_system | 是否为系统内置角色，内置角色不可删除|boolean|

#### 3.10.5 出参示例

**正确**
响应体：
```json
[
    {
        "key": "admin",
        "label": "管理员",
        "description": "系统管理员，拥有所有权限",
        "permissions": ["admin:users", "entity:read", "entity:write", "rule:read", "rule:write", "strategy:read", "strategy:execute", "audit:read"],
        "user_count": 1,
        "is_system": true
    },
    {
        "key": "viewer",
        "label": "查看者",
        "description": "只读权限，可查看本体和数据",
        "permissions": ["entity:read", "rule:read", "strategy:read"],
        "user_count": 5,
        "is_system": true
    },
    {
        "key": "operator",
        "label": "操作员",
        "description": "可执行操作和修改数据",
        "permissions": ["entity:read", "entity:write", "rule:read", "rule:write", "rule:execute", "strategy:read", "strategy:execute"],
        "user_count": 3,
        "is_system": true
    }
]
```

---

### 3.11 GET http://ip:port/api/v1/auth/permissions/modules — 查询权限模块列表

#### 3.11.1 接口用途

获取系统中所有权限模块的定义，包括模块名称、显示名称和该模块下的所有权限项。用于前端动态渲染权限配置界面。需要admin权限。

#### 3.11.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

无

#### 3.11.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.11.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| [].key | 模块标识|string|
| [].label | 模块显示名称|string|
| [].permissions | 该模块下的权限列表|array[string]|

#### 3.11.5 出参示例

**正确**
响应体：
```json
[
    {
        "key": "admin",
        "label": "系统管理",
        "permissions": ["admin:users"]
    },
    {
        "key": "entity",
        "label": "本体实体",
        "permissions": ["entity:read", "entity:write"]
    },
    {
        "key": "rule",
        "label": "规则与函数",
        "permissions": ["rule:read", "rule:write", "rule:execute"]
    },
    {
        "key": "strategy",
        "label": "智能体策略",
        "permissions": ["strategy:read", "strategy:execute"]
    },
    {
        "key": "audit",
        "label": "审计与监控",
        "permissions": ["audit:read"]
    }
]
```

---

### 3.12 PUT http://ip:port/api/v1/auth/roles/{role_key}/permissions — 更新角色权限配置

#### 3.12.1 接口用途

自定义角色的权限配置。需要admin权限。权限配置会持久化到数据库，后续请求立即生效。系统会校验权限值的合法性并确保至少保留一个拥有admin:users权限的角色。

#### 3.12.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**路径参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| role_key | string | 是 | path | 角色标识，可选值：admin、viewer、operator |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| permissions | array[string] | 是 | body | 权限列表，每个元素必须是有效的权限标识 |

#### 3.12.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "permissions": ["entity:read", "entity:write", "rule:read", "rule:write", "strategy:read"]
}
```

#### 3.12.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果提示|string|
| permissions | 更新后的权限列表|array[string]|

#### 3.12.5 出参示例

**正确**
响应体：
```json
{
    "message": "权限已更新",
    "permissions": ["entity:read", "entity:write", "rule:read", "rule:write", "strategy:read"]
}
```

**错误**
响应体：
```json
{
    "detail": "无效权限: invalid:perm"
}
```

---

### 3.13 GET http://ip:port/api/v1/auth/sso/config — 查询SSO配置状态

#### 3.13.1 接口用途

查询单点登录功能的启用状态和提供商类型。公开接口，无需认证。

#### 3.13.2 入参说明

**请求头参数**

无

**请求体参数**

无

#### 3.13.3 入参示例

请求头：无

请求体：无

#### 3.13.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| enabled | SSO是否启用|boolean|
| provider | SSO提供商类型，当前仅支持oidc|string|

#### 3.13.5 出参示例

**正确**
响应体：
```json
{
    "enabled": true,
    "provider": "oidc"
}
```

---

### 3.14 GET http://ip:port/api/v1/auth/sso/start — 发起SSO单点登录

#### 3.14.1 接口用途

启动OIDC单点登录流程，生成PKCE挑战码并重定向到身份提供商。需要系统已配置SSO相关参数。成功后返回302重定向响应。

#### 3.14.2 入参说明

**请求头参数**

无

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| redirect | string | 否 | query | 登录成功后跳转的本地页面路径，必须以/开头，默认/dashboard |

#### 3.14.3 入参示例

请求头：无

请求体：无（参数通过 URL path/query 传递）

#### 3.14.4 出参说明

此接口返回302重定向响应，Location头指向身份提供商的授权URL。

#### 3.14.5 出参示例

**正确**
响应头：
```
HTTP/1.1 302 Found
Location: https://idp.example.com/authorize?response_type=code&scope=openid+profile+email&client_id=xxx&redirect_uri=https%3A%2F%2Fapp.example.com%2Fapi%2Fv1%2Fauth%2Fsso%2Fcallback&state=xxx&nonce=xxx&code_challenge=xxx&code_challenge_method=S256
Set-Cookie: ontology_oidc_state=xxx; Max-Age=600; HttpOnly; Secure; SameSite=Lax; Path=/api/v1/auth/sso
```

---

### 3.15 GET http://ip:port/api/v1/auth/sso/callback — SSO回调处理

#### 3.15.1 接口用途

处理身份提供商的回调，验证授权码并交换ID Token。验证通过后生成一次性登录票据并重定向到前端登录页。

#### 3.15.2 入参说明

**请求头参数**

Cookie会自动携带ontology_oidc_state用于state校验

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| state | string | 是 | query | OIDC state参数，用于防CSRF |
| code | string | 是 | query | 授权码 |
| error | string | 否 | query | 错误信息，若存在则表示登录失败 |

#### 3.15.3 入参示例

请求头：
```
Cookie: ontology_oidc_state=xxx
```

请求体：无（参数通过 URL path/query 传递）

#### 3.15.4 出参说明

此接口返回302重定向响应，Location头指向前端登录页并携带一次性票据。

#### 3.15.5 出参示例

**正确**
响应头：
```
HTTP/1.1 302 Found
Location: /login?sso_code=ticket_xxx&redirect=%2Fdashboard
Referrer-Policy: no-referrer
Cache-Control: no-store
```

**错误**
响应体：
```json
{
    "detail": "OIDC state 校验失败"
}
```

---

### 3.16 POST http://ip:port/api/v1/auth/sso/exchange — SSO票据交换Token

#### 3.16.1 接口用途

使用SSO回调生成的一次性票据交换JWT令牌。票据有效期120秒且只能使用一次。成功后返回与常规登录相同的token结构。

#### 3.16.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| code | string | 是 | body | 一次性登录票据 |

#### 3.16.3 入参示例

请求头：
```
Content-Type: application/json
```

请求体：
```json
{
    "code": "ticket_xxx"
}
```

#### 3.16.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| token | access JWT令牌|string|
| refresh_token | refresh JWT令牌|string|
| user.id | 用户唯一标识|string|
| user.username | SSO生成的用户名，格式sso_xxx|string|
| user.name | 用户显示名称|string|
| user.role | 用户角色，SSO新用户默认为viewer|string|
| user.permissions | 用户拥有的权限列表|array[string]|

#### 3.16.5 出参示例

**正确**
响应体：
```json
{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzc29feHh4IiwidHYiOjEsImV4cCI6MTczNDI2MTYwMCwidHlwZSI6ImFjY2VzcyJ9.xxx",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzc29feHh4IiwidHYiOjEsImV4cCI6MTczNDg2NjQwMCwidHlwZSI6InJlZnJlc2gifQ.yyy",
    "user": {
        "id": "d4e5f6a7-b8c9-0123-defg-234567890123",
        "username": "sso_a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0",
        "name": "John Doe",
        "role": "viewer",
        "permissions": ["entity:read", "rule:read", "strategy:read"]
    }
}
```

**错误**
响应体：
```json
{
    "detail": "登录请求已使用或过期，请重新开始"
}
```

---

### 3.17 GET http://ip:port/api/v1/system-config — 获取全部系统配置

#### 3.17.1 接口用途

获取所有系统配置项，按分组组织返回。需要admin权限。敏感字段（如API Key、密码）的值会被脱敏显示（前4位+****+后4位）。

#### 3.17.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

无

#### 3.17.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.17.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| groups | 按分组组织的配置项|object|
| groups.basic | 基础配置组|array[object]|
| groups.basic[].key | 配置键|string|
| groups.basic[].value | 配置值，敏感字段已脱敏|string|null|
| groups.basic[].description | 配置描述|string|null|
| groups.basic[].is_sensitive | 是否为敏感字段|boolean|
| groups.auth | 认证配置组|array[object]|
| groups.ai | AI配置组|array[object]|
| groups.notification | 通知配置组|array[object]|
| groups.storage | 存储配置组|array[object]|

#### 3.17.5 出参示例

**正确**
响应体：
```json
{
    "groups": {
        "basic": [
            {
                "key": "system_name",
                "value": "本体管理平台",
                "description": "系统名称",
                "is_sensitive": false
            },
            {
                "key": "language",
                "value": "zh-CN",
                "description": "界面语言",
                "is_sensitive": false
            },
            {
                "key": "timezone",
                "value": "Asia/Shanghai",
                "description": "系统时区",
                "is_sensitive": false
            }
        ],
        "auth": [
            {
                "key": "password_min_length",
                "value": "8",
                "description": "密码最小长度",
                "is_sensitive": false
            },
            {
                "key": "session_timeout",
                "value": "30",
                "description": "会话超时（分钟）",
                "is_sensitive": false
            },
            {
                "key": "client_secret",
                "value": "abcd****wxyz",
                "description": "SSO Client Secret",
                "is_sensitive": true
            }
        ],
        "ai": [
            {
                "key": "api_key",
                "value": "sk-p****1234",
                "description": "API Key",
                "is_sensitive": true
            },
            {
                "key": "base_url",
                "value": "https://api.anthropic.com",
                "description": "API Base URL",
                "is_sensitive": false
            }
        ]
    }
}
```

---

### 3.18 PUT http://ip:port/api/v1/system-config — 批量保存系统配置

#### 3.18.1 接口用途

批量保存某一组的配置项。需要admin权限。配置修改会写入数据库并记录审计日志。敏感字段的掩码值会被识别并跳过更新以保持原值。

#### 3.18.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| group | string | 是 | body | 配置组名，可选值：basic、auth、ai、notification、storage |
| items | array[object] | 是 | body | 配置项列表 |
| items[].key | string | 是 | body | 配置键 |
| items[].value | string | 是 | body | 配置值，敏感字段的掩码值会被识别并保持原值 |

#### 3.18.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "group": "basic",
    "items": [
        {
            "key": "system_name",
            "value": "新平台名称"
        },
        {
            "key": "language",
            "value": "en"
        },
        {
            "key": "timezone",
            "value": "UTC"
        }
    ]
}
```

#### 3.18.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果提示|string|

#### 3.18.5 出参示例

**正确**
响应体：
```json
{
    "message": "保存成功"
}
```

**错误**
响应体：
```json
{
    "detail": "系统名称必须为1到100个字符"
}
```

---

### 3.19 GET http://ip:port/api/v1/system-config/ai/models — 获取AI模型列表

#### 3.19.1 接口用途

获取已配置的AI模型列表及使用场景定义。需要admin权限。模型的API Key会被脱敏显示。

#### 3.19.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |

**请求体参数**

无

#### 3.19.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
```

请求体：无

#### 3.19.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| models | AI模型列表|array[object]|
| models[].id | 模型唯一标识|string|
| models[].name | 模型显示名称|string|
| models[].provider | 提供商名称|string|
| models[].model_id | 模型技术ID|string|
| models[].api_key | API密钥，已脱敏|string|
| models[].base_url | API基础URL|string|
| models[].temperature | 温度参数，范围0.0-2.0|number|
| models[].max_tokens | 最大token数|int|
| models[].scenes | 使用场景列表，可选值：ontology、agent、data、general|array[string]|
| models[].is_default | 是否为默认模型|boolean|
| scenes | 场景定义列表|array[object]|
| scenes[].key | 场景标识|string|
| scenes[].label | 场景显示名称|string|
| scenes[].desc | 场景描述|string|

#### 3.19.5 出参示例

**正确**
响应体：
```json
{
    "models": [
        {
            "id": "claude-sonnet",
            "name": "Claude Sonnet 4",
            "provider": "Anthropic",
            "model_id": "claude-sonnet-4-20250514",
            "api_key": "sk-p****1234",
            "base_url": "https://api.anthropic.com",
            "temperature": 0.7,
            "max_tokens": 4096,
            "scenes": ["ontology", "agent", "general"],
            "is_default": true
        },
        {
            "id": "qwen-plus",
            "name": "通义千问 Plus",
            "provider": "阿里云",
            "model_id": "qwen-plus",
            "api_key": "sk-a****5678",
            "base_url": "https://dashscope.aliyuncs.com/v1",
            "temperature": 0.8,
            "max_tokens": 8192,
            "scenes": ["data", "general"],
            "is_default": false
        }
    ],
    "scenes": [
        {
            "key": "ontology",
            "label": "本体构建",
            "desc": "用于本体自动构建、实体抽取、关系推理"
        },
        {
            "key": "agent",
            "label": "智能体",
            "desc": "用于智能体对话、问答、任务执行"
        },
        {
            "key": "data",
            "label": "数据处理",
            "desc": "用于数据清洗、转换、质量检测"
        },
        {
            "key": "general",
            "label": "通用",
            "desc": "默认模型，未指定场景时使用"
        }
    ]
}
```

---

### 3.20 PUT http://ip:port/api/v1/system-config/ai/models — 保存AI模型列表

#### 3.20.1 接口用途

保存或更新AI模型配置。需要admin权限。模型ID必须唯一。提交时若API Key为脱敏后的掩码值，系统会自动还原为原有值。配置变更会记录审计日志。

#### 3.20.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| models | array[object] | 是 | body | 模型列表 |
| models[].id | string | 是 | body | 模型唯一标识，不能重复 |
| models[].name | string | 是 | body | 模型显示名称 |
| models[].provider | string | 是 | body | 提供商名称 |
| models[].model_id | string | 是 | body | 模型技术ID |
| models[].api_key | string | 是 | body | API密钥，可为脱敏后的掩码值以保留原值 |
| models[].base_url | string | 是 | body | API基础URL |
| models[].temperature | number | 否 | body | 温度参数，范围0.0-2.0，默认0.7 |
| models[].max_tokens | int | 否 | body | 最大token数，范围1-1000000，默认4096 |
| models[].scenes | array[string] | 否 | body | 使用场景列表，可选值：ontology、agent、data、general |
| models[].is_default | boolean | 否 | body | 是否为默认模型，默认false |

#### 3.20.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "models": [
        {
            "id": "claude-sonnet",
            "name": "Claude Sonnet 4",
            "provider": "Anthropic",
            "model_id": "claude-sonnet-4-20250514",
            "api_key": "sk-p****1234",
            "base_url": "https://api.anthropic.com",
            "temperature": 0.7,
            "max_tokens": 4096,
            "scenes": ["ontology", "agent", "general"],
            "is_default": true
        }
    ]
}
```

#### 3.20.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| message | 操作结果提示|string|

#### 3.20.5 出参示例

**正确**
响应体：
```json
{
    "message": "保存成功"
}
```

**错误**
响应体：
```json
{
    "detail": "模型 id 不能重复"
}
```

---

### 3.21 POST http://ip:port/api/v1/system-config/ai/models/test — 测试AI模型连通性

#### 3.21.1 接口用途

测试指定AI模型的API连通性。需要admin权限。若提交的API Key为脱敏后的掩码值，系统会从数据库中读取真实密钥进行测试。

#### 3.21.2 入参说明

**请求头参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| Authorization | string | 是 | header | Bearer JWT Token，格式 Bearer <token> |
| Content-Type | string | 是 | header | application/json |

**请求体参数**

| 参数名 | 类型 | 必填 | 参数位置 | 描述 |
|--------|------|------|---------|------|
| id | string | 否 | body | 已保存模型的ID，若提供则从数据库读取真实凭据 |
| api_key | string | 是 | body | API密钥 |
| base_url | string | 是 | body | API基础URL |
| model_id | string | 是 | body | 模型技术ID |

#### 3.21.3 入参示例

请求头：
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInR2IjoxLCJleHAiOjE3MzQyNjE2MDAsInR5cGUiOiJhY2Nlc3MifQ.xxxxx
Content-Type: application/json
```

请求体：
```json
{
    "id": "claude-sonnet",
    "api_key": "sk-p****1234",
    "base_url": "https://api.anthropic.com",
    "model_id": "claude-sonnet-4-20250514"
}
```

#### 3.21.4 出参说明

| 标签 | 说明 | 数据类型 |
|------|------|---------|
| success | 测试是否成功|boolean|
| message | 测试结果描述|string|

#### 3.21.5 出参示例

**正确**
响应体：
```json
{
    "success": true,
    "message": "连接成功，模型 claude-sonnet-4-20250514 可用"
}
```

**错误**
响应体：
```json
{
    "success": false,
    "message": "请先填写 API Key"
}
```

---

## 4. 需人工校验/补充

> 汇总正文中所有 〔未知〕（无法从代码确认）与 〔高风险·需人工补充〕（涉及加密/并发锁/资金/权限，如认证方式）标记对应的条目及其位置，供 CP6 人工校验。无则写"无"。

- 无

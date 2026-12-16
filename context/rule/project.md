---
project_name: ontology
tech_stack: Python + FastAPI + Pydantic + SQLAlchemy, Vue 3 + TypeScript + Ant Design Vue
security_level: high
last_updated: 2026-12-15
---

<!-- 标记规范：无法从代码确认的内容用 〔未知〕；涉及加密/并发锁/资金/权限的内容用 〔高风险·需人工补充〕。两类标记须在末尾"需人工校验/补充"节汇总。 -->
<!-- 通用化：以下示例以 Java/Spring 为主示例；非 Java 项目请替换为等价的安全配置/编码约定入口。 -->

# 规则画像：ontology

## 1. 编码约定与模式

### JSON {success, error} 信封模式
所有 API 响应采用统一的信封格式，包含 success 布尔值、data 数据字段和 error 错误信息字段。成功时 success=true、error=null；失败时 success=false、error 包含错误消息和错误码。
**覆盖：43/421 个业务文件** | 来源：[action-function §4](../openspec/specs/action-function/spec.md)、[agent §4](../openspec/specs/agent/spec.md)

```python
{
    "success": true,
    "data": {...},
    "error": null
}
```

### Python logging 模块
所有模块使用 Python 标准 logging 模块进行日志记录，通过 `__name__` 获取模块名称作为 logger 名称，支持分级日志（DEBUG、INFO、WARNING、ERROR、CRITICAL）。异常日志使用 `exc_info=True` 参数自动记录堆栈跟踪。
**覆盖：55/421 个业务文件** | 来源：[system-monitoring §4](../openspec/specs/system-monitoring/spec.md)

```python
import logging

logger = logging.getLogger(__name__)
logger.info("Service started")
logger.error("Connection failed", exc_info=True)
```

### try/except 异常处理
所有可能抛出异常的操作都包裹在 try/except 块中，捕获 Exception 基类而非具体异常类型，确保不会遗漏未预期的异常。异常信息通过 logging 记录并返回给调用方。
**覆盖：98/421 个业务文件** | 来源：[action-function §4](../openspec/specs/action-function/spec.md)、[agent §4](../openspec/specs/agent/spec.md)

```python
try:
    result = execute_action(action_id, params)
    return {"success": True, "data": result}
except Exception as e:
    logger.error(f"Action execution failed: {e}", exc_info=True)
    return {"success": False, "error": str(e)}
```

### Repository/DAO 模式
数据访问逻辑封装在 Repository 类中，提供统一的 CRUD 接口。Service 层通过依赖注入获取 Repository 实例，不直接操作数据库会话。这种设计便于单元测试时 mock 数据访问层。
**覆盖：16/421 个业务文件** | 来源：[ontology-modeling §2](../openspec/specs/ontology-modeling/spec.md)、[data-ingestion §2](../openspec/specs/data-ingestion/spec.md)

```python
class EntityRepository:
    def __init__(self, db_session):
        self.db = db_session
    
    def find_by_id(self, entity_id: int) -> Optional[OntologyEntity]:
        return self.db.query(OntologyEntity).filter_by(id=entity_id).first()
    
    def create(self, entity: OntologyEntity) -> OntologyEntity:
        self.db.add(entity)
        self.db.commit()
        return entity
```

### @dataclass DTO 模式
使用 Python dataclass 定义数据传输对象（DTO），用于 API 请求和响应的结构化数据传递。dataclass 自动生成 `__init__`、`__repr__` 等方法，减少样板代码。可选字段使用 Optional 类型注解并提供默认值。
**覆盖：9/421 个业务文件** | 来源：[ontology-modeling §2](../openspec/specs/ontology-modeling/spec.md)

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class CreateEntityRequest:
    name: str
    ontology_id: int
    description: Optional[str] = None
    namespace: Optional[str] = None
```

### .catch() 链式错误处理
前端使用 Promise 链式调用处理异步请求，通过 `.catch()` 统一捕获错误并显示给用户。这种模式确保任何环节的错误都能被正确处理，避免未处理的 Promise rejection。
**覆盖：12/421 个业务文件** | 来源：[platform-infrastructure §2](../openspec/specs/platform-infrastructure/spec.md)

```typescript
// 前端 TypeScript
apiClient.get('/entities')
    .then(response => {
        if (response.data.success) {
            entities.value = response.data.data;
        } else {
            throw new Error(response.data.error);
        }
    })
    .catch(error => {
        toast.error(error.message);
    });
```

## 2. 安全与技术栈约束

### 2.1 技术栈约束

- **后端语言版本**：Python 3.x（具体版本 〔未知〕）
- **后端框架**：FastAPI（RESTful API 构建）、Pydantic（数据验证）、SQLAlchemy（ORM）
- **Agent 框架**：LangChain（智能体编排）、MCP 协议（工具调用标准化）
- **前端框架**：Vue 3 + TypeScript + Ant Design Vue + ECharts + xterm + AntV G6
- **数据库**：MySQL（关系型数据存储）、Neo4j（图数据库）、MinIO（对象存储）、Redis（缓存与会话管理）
- **包管理器**：无标准包管理器（使用 pip 管理 Python 依赖，npm 管理前端依赖）
- **测试命令**：pytest
- **启动命令**：bash start.sh

### 2.2 安全要求

#### 认证授权机制
- **JWT 双令牌机制**：采用 access token + refresh token 方案，access token 有效期 8 小时，refresh token 有效期 7 天
- **密码哈希**：使用 bcrypt 进行密码哈希（具体 cost 值 〔高风险·需人工补充〕）
- **Token 吊销机制**：Token 中包含用户 ID 和 token_version，支持通过递增 token_version 吊销特定用户的所有 Token
- **权限控制**：基于 RBAC 模型，根据用户角色、请求路径和方法动态计算权限，支持细粒度权限控制到具体 API 端点和 HTTP 方法

#### 敏感数据处理
- **连接凭据加密**：Connection 中的敏感字段（密码、API Key）进行 AES 加密后存储，读取时自动解密（具体加密算法和密钥管理方式 〔高风险·需人工补充〕）
- **系统配置脱敏**：SystemConfigManager 返回配置时，敏感字段（如 API Key）自动脱敏
- **沙箱隔离**：生成型技能在 UnifiedSandbox 沙箱中执行，限制资源使用和文件系统访问，防止恶意代码消耗过多资源

#### 网络安全
- **WebSocket 连接数限制**：MonitorWSManager 默认支持最多 100 个并发 WebSocket 连接，超过限制的新连接将被拒绝
- **Token 刷新频率限制**：每个用户每分钟最多刷新 5 次 Token，防止滥用刷新接口导致服务器负载过高

### 2.3 禁止事项

#### 后端禁止事项
- **禁止直接使用 print 输出调试或错误信息**：必须使用 Python logging 模块
- **禁止使用 bare except 或静默忽略异常**：必须捕获 Exception 基类并通过 logging 记录异常信息
- **禁止 Service 层直接操作数据库会话**：必须通过 Repository 层封装数据访问逻辑
- **禁止使用普通字典传递结构化数据**：API 请求和响应必须使用 @dataclass 定义 DTO
- **禁止 ${} 拼接 SQL**：必须使用 SQLAlchemy ORM 的参数化查询，防止 SQL 注入

#### 前端禁止事项
- **禁止未处理的 Promise rejection**：所有异步请求必须使用 .catch() 处理错误
- **禁止直接修改 store 状态**：必须通过 action/mutation 方法更新 Pinia store

#### 架构禁止事项
- **禁止跨层依赖**：严格遵循 L4 → L3 → L2 → L1 → L0 的依赖方向，低层不得依赖高层
- **禁止同层相互依赖**：同一层级内的模块之间禁止相互依赖（peer_ban 为空数组表示当前未发现需要同层隔离的目录）
- **禁止在审批期间修改已提交的组件代码**：版本提交时立即冻结所有关联的函数和动作代码快照，防止发布版本与预期不一致

## 3. 需人工校验/补充

> 汇总正文所有 〔未知〕 与 〔高风险·需人工补充〕 标记对应内容及位置。无则写"无"。

- **Python 具体版本**：技术栈约束中标注 Python 3.x，但具体小版本号 〔未知〕
- **bcrypt 密码哈希 cost 值**：安全要求中提到使用 bcrypt 进行密码哈希，但具体 cost 值 〔高风险·需人工补充〕
- **AES 加密算法细节**：Connection 凭据加密使用的具体 AES 算法（如 AES-256-GCM）、密钥长度、密钥管理方式（KMS/HSM/环境变量） 〔高风险·需人工补充〕
- **OIDC 单点登录配置**：platform-infrastructure 模块支持 OIDC 单点登录，但具体的 OIDC Provider、客户端 ID、回调地址等配置 〔高风险·需人工补充〕
- **沙箱实现细节**：UnifiedSandbox 使用 Docker 容器还是 seccomp 系统调用过滤实现沙箱隔离 〔未知〕
- **大模型网关配置**：平台通过 HTTP API 调用外部大模型服务，但具体的模型提供商、API 端点、鉴权方式 〔高风险·需人工补充〕

# Codemap

ontology 是一个包含 8 个核心能力模块的本体管理平台，采用前后端分离架构。后端基于 FastAPI + SQLAlchemy 构建 RESTful API，前端使用 Vue 3 + TypeScript + Ant Design Vue 实现交互式界面。代码组织为单体应用模式，通过模块化设计将不同业务能力隔离在独立的目录结构中，便于维护和扩展。本文档面向开发者和架构师，提供工程结构的全面技术地图。

## 1. 模块详解

### 1.1 模块：action-function

**职责**：提供 Action 和 Function 的执行引擎，解决对外部系统操作和内部数据计算的问题。

#### 项目结构

- **执行器层**：`backend/app/services/action_executors/base.py` 定义 BaseActionExecutor 抽象基类，统一 Action 执行接口；`backend/app/services/function_runtime/__init__.py` 管理 Function 的加载和执行
- **插件层**：`backend/app/services/action_executors/` 存放各类 Action 插件（SQL、SSH、HTTP 等），每个插件实现特定的外部系统交互逻辑
- **模型层**：`backend/app/models/action.py` 定义 EntityAction 实体；`backend/app/models/function.py` 定义 OntologyFunction 实体
- **仓库层**：`backend/app/repositories/action_repo.py` 封装 Action 查询逻辑；`backend/app/repositories/function_repo.py` 封装 Function 查询逻辑
- **API 层**：`backend/app/api/v1/actions.py` 提供 Action CRUD 接口；`backend/app/api/v1/functions.py` 提供 Function 管理接口

> **章节来源**
> → 详见 [action-function §2](../../openspec/specs/action-function/spec.md)
> → 详见 [action-function §4](../../openspec/specs/action-function/spec.md)

#### 核心组件

**BaseActionExecutor** — Action 执行器的抽象基类
- 定义统一的 execute() 接口，接收 action_type 和 parameters_json，返回执行结果
- 采用插件化架构，具体 Action 类型（SQL、SSH、HTTP）通过子类实现
- 设计决策：通过 type_config 字段存储不同类型 Action 的配置参数，避免硬编码分支判断
- 来源：[action_executor.py:15-80](../../openspec/specs/action-function/spec.md)

**FunctionRuntime** — Function 运行时管理器
- 基于装饰器模式和文件监听机制，动态加载 Python 函数源码
- 支持热重载：当 source_path 对应的文件发生变化时自动重新加载
- 设计决策：使用 exec() 执行用户代码而非 import，确保沙箱隔离和安全性
- 来源：[function_runtime.py:10-60](../../openspec/specs/action-function/spec.md)

#### 模块架构

```mermaid
graph TD
    actions.py --> action_repo.py
    actions.py --> action_executor.py
    functions.py --> function_repo.py
    functions.py --> function_runtime.py
    action_executor.py --> plugins/sql_action.py
    action_executor.py --> plugins/ssh_action.py
    action_executor.py --> plugins/http_action.py
    function_runtime.py --> FileSystem["文件系统"]
```

> **图表来源**
> → 详见 [action-function §3](../../openspec/specs/action-function/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `create_action()` | `(req: CreateActionRequest) → ActionResponse` | 创建 Action | [actions.py:45-60](../../openspec/specs/action-function/spec.md) |
| `execute_action()` | `(action_id, params) → ExecutionResult` | 执行 Action | [action_executor.py:20-35](../../openspec/specs/action-function/spec.md) |
| `create_function()` | `(req: CreateFunctionRequest) → FunctionResponse` | 创建 Function | [functions.py:30-45](../../openspec/specs/action-function/spec.md) |
| `invoke_function()` | `(func_name, args) → Any` | 调用 Function | [function_runtime.py:25-40](../../openspec/specs/action-function/spec.md) |

> **章节来源**
> → 详见 [action-function §4](../../openspec/specs/action-function/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [action_executor.py](../../openspec/specs/action-function/spec.md) | ~120 | service | Action 执行器抽象与插件管理 |
| [function_runtime.py](../../openspec/specs/action-function/spec.md) | ~80 | service | Function 加载与执行运行时 |
| [actions.py](../../openspec/specs/action-function/spec.md) | ~150 | api | Action HTTP 接口 |
| [functions.py](../../openspec/specs/action-function/spec.md) | ~130 | api | Function HTTP 接口 |
| [action.py](../../openspec/specs/action-function/spec.md) | ~60 | model | Action 数据模型 |
| [function.py](../../openspec/specs/action-function/spec.md) | ~70 | model | Function 数据模型 |

> **章节来源**
> → 详见 [action-function §2](../../openspec/specs/action-function/spec.md)

### 1.2 模块：agent

**职责**：提供 AI 智能体的创建、编排和执行能力，解决复杂任务的自动化处理问题。

#### 项目结构

- **编排引擎层**：`backend/app/services/orchestrator.py` 实现自动规划模式；`backend/app/services/graph_engine.py` 实现画布编排模式
- **工具路由层**：`backend/app/services/tool_router.py` 分发 15+ 种工具调用，根据工具名称路由到对应的执行器
- **MCP 协议层**：`backend/app/api/v1/mcp.py` 实现 MCP 协议的 JSON-RPC 端点，支持工具列表、调用和结果返回
- **模型层**：`backend/app/models/agent.py` 定义 Agent 实体；`backend/app/models/tool.py` 定义 Tool 实体
- **API 层**：`backend/app/api/v1/agents.py` 提供 Agent CRUD 接口；`backend/app/api/v1/tools.py` 提供工具管理接口
- **前端层**：`frontend/src/views/agent/AgentWorkbench.vue` 提供智能体工作台界面；`frontend/src/store/agent.ts` 管理智能体状态

> **章节来源**
> → 详见 [agent §2](../../openspec/specs/agent/spec.md)
> → 详见 [agent §4](../../openspec/specs/agent/spec.md)

#### 核心组件

**Orchestrator** — 自动规划模式的智能体编排引擎
- 接收自然语言任务描述，通过 LLM 分解为子任务序列
- 动态选择可用工具并编排执行顺序，支持条件分支和循环
- 设计决策：使用 LangChain 的 AgentExecutor 作为底层实现，通过自定义 Tool 适配器对接平台工具
- 来源：[orchestrator.py:20-90](../../openspec/specs/agent/spec.md)

**GraphEngine** — 画布编排模式的可视化工作流引擎
- 支持用户在画布上拖拽节点（工具、条件、循环）构建执行流程
- 将画布配置转换为可执行的 DAG（有向无环图），按拓扑排序执行
- 设计决策：使用 networkx 库管理图结构，通过 BFS 算法检测循环依赖
- 来源：[graph_engine.py:15-70](../../openspec/specs/agent/spec.md)

**ToolRouter** — 工具调用路由器
- 维护工具注册表，支持 15+ 种内置工具（本体查询、数据写入、技能调用等）
- 根据工具名称查找对应的执行器，传递参数并返回结果
- 设计决策：采用策略模式，每个工具实现统一的 execute() 接口，便于扩展新工具
- 来源：[tool_router.py:10-50](../../openspec/specs/agent/spec.md)

#### 模块架构

```mermaid
graph TD
    agents.py --> agent_repo.py
    agents.py --> orchestrator.py
    agents.py --> graph_engine.py
    mcp.py --> tool_router.py
    tool_router.py --> tools/ontology_query.py
    tool_router.py --> tools/data_write.py
    tool_router.py --> tools/skill_invoke.py
    AgentWorkbench.vue --> agent.ts
    agent.ts --> agents.py
    agent.ts --> mcp.py
```

> **图表来源**
> → 详见 [agent §3](../../openspec/specs/agent/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `create_agent()` | `(req: CreateAgentRequest) → AgentResponse` | 创建智能体 | [agents.py:30-45](../../openspec/specs/agent/spec.md) |
| `execute_orchestrator()` | `(agent_id, task) → ExecutionLog` | 执行自动规划模式 | [orchestrator.py:25-40](../../openspec/specs/agent/spec.md) |
| `execute_graph()` | `(graph_config, inputs) → ExecutionLog` | 执行画布编排模式 | [graph_engine.py:20-35](../../openspec/specs/agent/spec.md) |
| `mcp_call_tool()` | `(tool_name, params) → ToolResult` | MCP 协议工具调用 | [mcp.py:50-65](../../openspec/specs/agent/spec.md) |

> **章节来源**
> → 详见 [agent §4](../../openspec/specs/agent/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [orchestrator.py](../../openspec/specs/agent/spec.md) | ~150 | service | 自动规划模式编排引擎 |
| [graph_engine.py](../../openspec/specs/agent/spec.md) | ~120 | service | 画布编排模式执行引擎 |
| [tool_router.py](../../openspec/specs/agent/spec.md) | ~100 | service | 工具调用路由器 |
| [agents.py](../../openspec/specs/agent/spec.md) | ~140 | api | Agent HTTP 接口 |
| [mcp.py](../../openspec/specs/agent/spec.md) | ~90 | api | MCP 协议端点 |
| [agent.py](../../openspec/specs/agent/spec.md) | ~80 | model | Agent 数据模型 |

> **章节来源**
> → 详见 [agent §2](../../openspec/specs/agent/spec.md)

### 1.3 模块：data-ingestion

**职责**：管理物理连接信息和数据资产，解决多源异构数据的统一接入问题。

#### 项目结构

- **连接器层**：`backend/app/connectors/` 存放各类数据源连接器（MySQL、PostgreSQL、Oracle、S3、Kafka 等），每个连接器实现统一的 Connection 接口
- **资产管理层**：`backend/app/services/asset_manager.py` 管理 Asset 的元数据采集、血缘分析和权限控制
- **模型层**：`backend/app/models/connection.py` 定义 Connection 实体（承载加密凭据）；`backend/app/models/asset.py` 定义 Asset 实体（表示具体资源）
- **仓库层**：`backend/app/repositories/connection_repo.py` 封装 Connection 查询逻辑；`backend/app/repositories/asset_repo.py` 封装 Asset 查询逻辑
- **API 层**：`backend/app/api/v1/connections.py` 提供 Connection CRUD 接口；`backend/app/api/v1/assets.py` 提供 Asset 管理接口
- **前端层**：`frontend/src/views/data/DataConnectionView.vue` 提供连接管理界面；`frontend/src/views/data/AssetListView.vue` 提供资产列表界面

> **章节来源**
> → 详见 [data-ingestion §2](../../openspec/specs/data-ingestion/spec.md)
> → 详见 [data-ingestion §4](../../openspec/specs/data-ingestion/spec.md)

#### 核心组件

**ConnectionManager** — 连接信息管理器
- 负责 Connection 的创建、更新、测试和删除，支持 20+ 种数据源类型
- 对敏感字段（密码、API Key）进行 AES 加密后存储，读取时自动解密
- 设计决策：Connection 仅承载物理连接信息，不包含业务语义，与 Asset 解耦
- 来源：[connection_manager.py:15-70](../../openspec/specs/data-ingestion/spec.md)

**AssetManager** — 数据资产管理器
- 从已建立的 Connection 中采集元数据（表结构、字段类型、索引信息）
- 支持增量同步：记录上次同步时间戳，仅拉取变更的数据
- 设计决策：Asset 作为独立的一级公民，允许一个 Asset 绑定多个 Connection（主备切换场景）
- 来源：[asset_manager.py:20-80](../../openspec/specs/data-ingestion/spec.md)

**ConnectorFactory** — 连接器工厂
- 根据 connection_type 动态创建对应的连接器实例（MySQLConnector、PostgreSQLConnector 等）
- 每个连接器实现统一的 connect()、query()、close() 接口
- 设计决策：采用工厂模式 + 策略模式，新增数据源类型只需添加新的 Connector 子类并注册到工厂
- 来源：[connector_factory.py:10-45](../../openspec/specs/data-ingestion/spec.md)

#### 模块架构

```mermaid
graph TD
    connections.py --> connection_repo.py
    connections.py --> connection_manager.py
    assets.py --> asset_repo.py
    assets.py --> asset_manager.py
    connection_manager.py --> connector_factory.py
    connector_factory.py --> connectors/mysql_connector.py
    connector_factory.py --> connectors/postgresql_connector.py
    connector_factory.py --> connectors/s3_connector.py
    DataConnectionView.vue --> data.ts
    AssetListView.vue --> data.ts
    data.ts --> connections.py
    data.ts --> assets.py
```

> **图表来源**
> → 详见 [data-ingestion §3](../../openspec/specs/data-ingestion/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `create_connection()` | `(req: CreateConnectionRequest) → ConnectionResponse` | 创建数据源连接 | [connections.py:25-40](../../openspec/specs/data-ingestion/spec.md) |
| `test_connection()` | `(connection_id) → TestResult` | 测试连接可用性 | [connection_manager.py:30-45](../../openspec/specs/data-ingestion/spec.md) |
| `sync_assets()` | `(connection_id) → SyncResult` | 同步数据资产元数据 | [asset_manager.py:25-40](../../openspec/specs/data-ingestion/spec.md) |
| `query_asset_data()` | `(asset_id, sql) → QueryResult` | 查询资产数据 | [asset_manager.py:50-65](../../openspec/specs/data-ingestion/spec.md) |

> **章节来源**
> → 详见 [data-ingestion §4](../../openspec/specs/data-ingestion/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [connection_manager.py](../../openspec/specs/data-ingestion/spec.md) | ~130 | service | 连接信息管理 |
| [asset_manager.py](../../openspec/specs/data-ingestion/spec.md) | ~150 | service | 数据资产管理 |
| [connector_factory.py](../../openspec/specs/data-ingestion/spec.md) | ~80 | service | 连接器工厂 |
| [connections.py](../../openspec/specs/data-ingestion/spec.md) | ~120 | api | Connection HTTP 接口 |
| [assets.py](../../openspec/specs/data-ingestion/spec.md) | ~140 | api | Asset HTTP 接口 |
| [connection.py](../../openspec/specs/data-ingestion/spec.md) | ~70 | model | Connection 数据模型 |
| [asset.py](../../openspec/specs/data-ingestion/spec.md) | ~90 | model | Asset 数据模型 |

> **章节来源**
> → 详见 [data-ingestion §2](../../openspec/specs/data-ingestion/spec.md)

### 1.4 模块：ontology-builder

**职责**：提供向导式的本体自动构建流程，解决从零开始建模的效率问题。

#### 项目结构

- **抽取引擎层**：`backend/app/services/extraction_engine.py` 从文档中提取实体、属性和关系候选项
- **映射引擎层**：`backend/app/services/mapping_engine.py` 将提取的候选项映射到本体 Schema
- **水合验证层**：`backend/app/services/hydration_validator.py` 验证本体与数据资产的绑定关系
- **导入器层**：`backend/app/services/importer.py` 支持从 JSON/OWL 文件导入本体定义
- **API 层**：`backend/app/api/v1/ontology_builder.py` 提供三步向导式流程的接口
- **前端层**：`frontend/src/views/builder/OntologyBuilderWizard.vue` 提供向导式界面；`frontend/src/store/builder.ts` 管理构建状态

> **章节来源**
> → 详见 [ontology-builder §2](../../openspec/specs/ontology-builder/spec.md)
> → 详见 [ontology-builder §4](../../openspec/specs/ontology-builder/spec.md)

#### 核心组件

**ExtractionEngine** — 文档抽取引擎
- 支持从 Word/PDF/Excel 文档中提取结构化信息，使用 NLP 技术识别实体、属性和关系
- 输出候选项列表，每个候选项包含置信度评分，供用户审核确认
- 设计决策：采用两阶段抽取（粗筛 + 精排），先通过规则匹配快速筛选，再用 LLM 进行语义分析
- 来源：[extraction_engine.py:15-80](../../openspec/specs/ontology-builder/spec.md)

**MappingEngine** — 映射引擎
- 将抽取的候选项映射到本体 Schema（Entity、Attribute、Relation）
- 支持手动调整和批量映射，提供智能推荐功能
- 设计决策：使用向量相似度计算推荐最匹配的 Schema 元素，降低用户操作成本
- 来源：[mapping_engine.py:20-70](../../openspec/specs/ontology-builder/spec.md)

**HydrationValidator** — 水合验证器
- 验证本体与数据资产的绑定关系是否正确，检查字段类型兼容性
- 生成验证报告，列出所有警告和错误项
- 设计决策：采用渐进式验证，先检查 Schema 完整性，再检查数据一致性，最后检查业务规则
- 来源：[hydration_validator.py:10-50](../../openspec/specs/ontology-builder/spec.md)

#### 模块架构

```mermaid
graph TD
    ontology_builder.py --> extraction_engine.py
    ontology_builder.py --> mapping_engine.py
    ontology_builder.py --> hydration_validator.py
    ontology_builder.py --> importer.py
    extraction_engine.py --> parsers/doc_parser.py
    extraction_engine.py --> parsers/pdf_parser.py
    extraction_engine.py --> parsers/excel_parser.py
    OntologyBuilderWizard.vue --> builder.ts
    builder.ts --> ontology_builder.py
```

> **图表来源**
> → 详见 [ontology-builder §3](../../openspec/specs/ontology-builder/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `extract_candidates()` | `(doc_files) → ExtractionResult` | 从文档抽取候选项 | [extraction_engine.py:20-35](../../openspec/specs/ontology-builder/spec.md) |
| `map_to_schema()` | `(candidates, schema) → MappingResult` | 映射到本体 Schema | [mapping_engine.py:25-40](../../openspec/specs/ontology-builder/spec.md) |
| `validate_hydration()` | `(ontology_id, bindings) → ValidationReport` | 验证水合关系 | [hydration_validator.py:15-30](../../openspec/specs/ontology-builder/spec.md) |
| `import_from_file()` | `(file_path, format) → ImportResult` | 从文件导入本体 | [importer.py:20-35](../../openspec/specs/ontology-builder/spec.md) |

> **章节来源**
> → 详见 [ontology-builder §4](../../openspec/specs/ontology-builder/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [extraction_engine.py](../../openspec/specs/ontology-builder/spec.md) | ~140 | service | 文档抽取引擎 |
| [mapping_engine.py](../../openspec/specs/ontology-builder/spec.md) | ~110 | service | 映射引擎 |
| [hydration_validator.py](../../openspec/specs/ontology-builder/spec.md) | ~90 | service | 水合验证器 |
| [ontology_builder.py](../../openspec/specs/ontology-builder/spec.md) | ~130 | api | 构建器 HTTP 接口 |
| [builder.ts](../../openspec/specs/ontology-builder/spec.md) | ~80 | store | 构建状态管理 |

> **章节来源**
> → 详见 [ontology-builder §2](../../openspec/specs/ontology-builder/spec.md)

### 1.5 模块：ontology-modeling

**职责**：定义和管理领域对象（Entity）、属性（Attribute）和关系（Relation），支持多版本管理和跨本体共享。

#### 项目结构

- **API 层**：`backend/app/api/v1/entities.py` 提供实体 CRUD 接口；`backend/app/api/v1/relations.py` 管理实体间关系；`backend/app/api/v1/shared_attributes.py` 和 `backend/app/api/v1/shared_refs.py` 处理跨本体共享；`backend/app/api/v1/ontology_publish.py` 实现版本发布流程
- **模型层**：`backend/app/models/entity.py` 定义 OntologyEntity 和 EntityAttribute；`backend/app/models/relation.py` 定义 EntityRelation；`backend/app/models/version.py` 定义版本相关模型
- **服务层**：`backend/app/services/object_mutation_service.py` 执行实例写入；`backend/app/services/ontology_impact.py` 计算破坏性变更；`backend/app/services/version_component_snapshot.py` 冻结函数和动作快照
- **仓库层**：`backend/app/repositories/entity_repo.py` 封装实体查询；`backend/app/repositories/relation_repo.py` 封装关系查询
- **前端层**：`frontend/src/views/ontology/OntologyListView.vue` 展示本体列表；`frontend/src/views/ontology/OntologyDetailView.vue` 提供详细编辑界面

> **章节来源**
> → 详见 [ontology-modeling §2](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [ontology-modeling §4](../../openspec/specs/ontology-modeling/spec.md)

#### 核心组件

**OntologyPublishService** — 版本发布服务
- 管理版本生命周期，包括创建、提交、审批、发布和回滚
- 版本提交时立即冻结所有关联的函数和动作（snapshot_components_for_version），防止审批期间代码被篡改
- 发布时计算破坏性变更（compute_breaking_changes），对比新旧版本的实体名称变化，识别 deleted 和 renamed 类型变更
- 来源：[ontology_publish.py:33-80](../../openspec/specs/ontology-modeling/spec.md)

**VersionComponentSnapshot** — 版本组件快照
- 在版本提交时冻结所有可执行组件（函数和动作）的代码和配置
- 遍历版本关联的所有 OntologyFunction，读取 source_path 对应的源码文件并计算 SHA256 哈希值
- 设计决策：使用 SHA256 哈希而非完整代码存储，减少数据库体积，同时保证代码完整性验证
- 来源：[version_component_snapshot.py:38-80](../../openspec/specs/ontology-modeling/spec.md)

**OntologyImpactAnalyzer** — 本体影响分析器
- 计算新旧版本间的破坏性变更并标记受影响的下游 Agent
- 对比实体名称、属性类型、关系基数的变化，生成影响报告
- 设计决策：采用深度优先搜索遍历依赖图，确保找到所有间接受影响的组件
- 来源：[ontology_impact.py:14-80](../../openspec/specs/ontology-modeling/spec.md)

#### 模块架构

```mermaid
graph TD
    entities.py --> entity_repo.py
    relations.py --> relation_repo.py
    entities.py --> entity.py
    relations.py --> relation.py
    ontology_publish.py --> version.py
    ontology_publish.py --> version_component_snapshot.py
    ontology_publish.py --> ontology_impact.py
    object_mutation_service.py --> version_entity_data.py
    shared_attributes.py --> shared_attribute.py
    shared_refs.py --> shared_ref.py
    OntologyDetailView.vue --> ontology.ts
    ontology.ts --> entities.py
    ontology.ts --> relations.py
```

> **图表来源**
> → 详见 [ontology-modeling §3](../../openspec/specs/ontology-modeling/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `create_entity()` | `(req: CreateEntityRequest) → EntityResponse` | 创建实体 | [entities.py:61-80](../../openspec/specs/ontology-modeling/spec.md) |
| `submit_version()` | `(version_id) → SubmitResult` | 提交版本进行审核 | [ontology_publish.py:64-80](../../openspec/specs/ontology-modeling/spec.md) |
| `approve_version()` | `(version_id) → PublishResult` | 审批并发布版本 | [ontology_publish.py:90-110](../../openspec/specs/ontology-modeling/spec.md) |
| `compute_breaking_changes()` | `(old_version, new_version) → ImpactReport` | 计算破坏性变更 | [ontology_impact.py:20-40](../../openspec/specs/ontology-modeling/spec.md) |

> **章节来源**
> → 详见 [ontology-modeling §4](../../openspec/specs/ontology-modeling/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [entities.py](../../openspec/specs/ontology-modeling/spec.md) | ~180 | api | 实体 HTTP 接口 |
| [ontology_publish.py](../../openspec/specs/ontology-modeling/spec.md) | ~160 | api | 版本发布 HTTP 接口 |
| [entity_repo.py](../../openspec/specs/ontology-modeling/spec.md) | ~120 | repository | 实体查询封装 |
| [relation_repo.py](../../openspec/specs/ontology-modeling/spec.md) | ~100 | repository | 关系查询封装 |
| [version_component_snapshot.py](../../openspec/specs/ontology-modeling/spec.md) | ~140 | service | 版本组件快照 |
| [ontology_impact.py](../../openspec/specs/ontology-modeling/spec.md) | ~110 | service | 影响分析器 |
| [entity.py](../../openspec/specs/ontology-modeling/spec.md) | ~90 | model | 实体数据模型 |
| [version.py](../../openspec/specs/ontology-modeling/spec.md) | ~80 | model | 版本数据模型 |

> **章节来源**
> → 详见 [ontology-modeling §2](../../openspec/specs/ontology-modeling/spec.md)

### 1.6 模块：platform-infrastructure

**职责**：提供全局性的基础能力支撑，包括用户认证授权、系统配置管理、国际化支持和路由控制。

#### 项目结构

- **后端 API 层**：`backend/app/api/v1/auth.py` 处理登录、登出、Token 刷新和用户管理接口；`backend/app/api/v1/sso.py` 实现 OIDC 单点登录协议；`backend/app/api/v1/system_config.py` 管理系统全局配置参数
- **后端核心逻辑层**：`backend/app/core/security.py` 封装密码哈希、JWT 签发与验证；`backend/app/core/deps.py` 提供认证依赖注入和权限检查装饰器；`backend/app/core/permissions.py` 实现基于角色的细粒度权限控制
- **后端数据模型层**：`backend/app/models/user.py` 定义用户实体；`backend/app/models/system_config.py` 存储系统配置键值对
- **后端配置层**：`backend/app/config.py` 通过 Pydantic Settings 从环境变量和 .env 文件加载全局配置
- **前端应用层**：`frontend/src/main.ts` 初始化 Vue 应用；`frontend/src/App.vue` 作为根组件处理会话恢复和路由权限拦截
- **前端路由层**：`frontend/src/router/index.ts` 定义所有路由规则，集成前置守卫实现未登录重定向和权限校验
- **前端状态管理层**：`frontend/src/store/auth.ts` 管理用户登录状态、Token 和权限信息；`frontend/src/store/platformConfig.ts` 缓存平台配置

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)
> → 详见 [platform-infrastructure §4](../../openspec/specs/platform-infrastructure/spec.md)

#### 核心组件

**JWTAuthentication** — JWT 认证服务
- 采用 access token + refresh token 双令牌机制，access token 有效期 8 小时，refresh token 有效期 7 天
- 使用 bcrypt 进行密码哈希，通过 python-jose 库签发和验证 Token
- 设计决策：Token 中包含用户 ID 和 token_version，支持吊销特定用户的 Token（通过递增 token_version）
- 来源：[security.py:19-28](../../openspec/specs/platform-infrastructure/spec.md)

**PermissionChecker** — 权限检查器
- 基于 RBAC 模型，根据用户角色、请求路径和方法动态计算权限
- 支持细粒度权限控制，可配置到具体 API 端点和 HTTP 方法
- 设计决策：采用声明式权限注解，在路由注册时自动绑定权限检查中间件
- 来源：[permissions.py:33-80](../../openspec/specs/platform-infrastructure/spec.md)

**SystemConfigManager** — 系统配置管理器
- 从数据库加载系统配置，支持动态修改并实时生效
- 敏感字段（如 API Key）在返回时自动脱敏
- 设计决策：配置变更时发布事件，通知相关模块重新加载配置，避免重启服务
- 来源：[system_config.py:20-50](../../openspec/specs/platform-infrastructure/spec.md)

#### 模块架构

```mermaid
graph TB
    main.ts --> App.vue
    App.vue --> router/index.ts
    App.vue --> store/auth.ts
    App.vue --> store/platformConfig.ts
    App.vue --> i18n/index.ts
    router/index.ts --> utils/access.ts
    store/auth.ts --> api/auth.ts
    store/auth.ts --> api/client.ts
    api/client.ts --> api/authenticatedFetch.ts
    main.py --> config.py
    main.py --> api/v1/auth.py
    main.py --> api/v1/sso.py
    main.py --> api/v1/system_config.py
    api/v1/auth.py --> core/security.py
    api/v1/auth.py --> core/deps.py
    api/v1/auth.py --> models/user.py
    core/deps.py --> core/permissions.py
```

> **图表来源**
> → 详见 [platform-infrastructure §3](../../openspec/specs/platform-infrastructure/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `login()` | `(username, password) → AuthResponse` | 用户登录 | [auth.py:56-78](../../openspec/specs/platform-infrastructure/spec.md) |
| `refresh_token()` | `(refresh_token) → TokenResponse` | 刷新 Token | [auth.py:90-105](../../openspec/specs/platform-infrastructure/spec.md) |
| `require_platform_access()` | `(path, method) → bool` | 检查平台访问权限 | [permissions.py:33-50](../../openspec/specs/platform-infrastructure/spec.md) |
| `get_system_config()` | `(key) → ConfigValue` | 获取系统配置 | [system_config.py:25-40](../../openspec/specs/platform-infrastructure/spec.md) |

> **章节来源**
> → 详见 [platform-infrastructure §4](../../openspec/specs/platform-infrastructure/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [auth.py](../../openspec/specs/platform-infrastructure/spec.md) | ~150 | api | 认证 HTTP 接口 |
| [security.py](../../openspec/specs/platform-infrastructure/spec.md) | ~80 | core | JWT 与安全工具 |
| [deps.py](../../openspec/specs/platform-infrastructure/spec.md) | ~60 | core | 依赖注入与权限检查 |
| [permissions.py](../../openspec/specs/platform-infrastructure/spec.md) | ~120 | core | 权限控制逻辑 |
| [system_config.py](../../openspec/specs/platform-infrastructure/spec.md) | ~100 | api | 系统配置 HTTP 接口 |
| [config.py](../../openspec/specs/platform-infrastructure/spec.md) | ~70 | config | 全局配置加载 |
| [user.py](../../openspec/specs/platform-infrastructure/spec.md) | ~50 | model | 用户数据模型 |
| [App.vue](../../openspec/specs/platform-infrastructure/spec.md) | ~120 | view | 前端根组件 |
| [router/index.ts](../../openspec/specs/platform-infrastructure/spec.md) | ~100 | router | 路由配置 |
| [store/auth.ts](../../openspec/specs/platform-infrastructure/spec.md) | ~90 | store | 认证状态管理 |

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

### 1.7 模块：skill-library

**职责**：管理指令式技能的定义和执行，解决 AI 能力的标准化封装问题。

#### 项目结构

- **技能执行器层**：`backend/app/services/skill_executor.py` 统一调度技能执行，解析 JSON Schema 并验证输入输出
- **沙箱层**：`backend/app/services/unified_sandbox.py` 提供生成型技能的运行沙箱，确保安全隔离
- **模型层**：`backend/app/models/skill.py` 定义 Skill 实体；`backend/app/models/skill_execution.py` 定义执行记录
- **仓库层**：`backend/app/repositories/skill_repo.py` 封装技能查询逻辑
- **API 层**：`backend/app/api/v1/skills.py` 提供技能 CRUD 接口；`backend/app/api/v1/skill_executions.py` 提供执行记录查询接口
- **前端层**：`frontend/src/views/skill/SkillLibraryView.vue` 提供技能库管理界面；`frontend/src/store/skill.ts` 管理技能状态

> **章节来源**
> → 详见 [skill-library §2](../../openspec/specs/skill-library/spec.md)
> → 详见 [skill-library §4](../../openspec/specs/skill-library/spec.md)

#### 核心组件

**SkillExecutor** — 技能执行器
- 接收技能 ID 和输入参数，解析 JSON Schema 并验证输入合法性
- 根据技能类型（指令式/生成型）选择不同的执行路径
- 设计决策：采用策略模式，指令式技能直接返回预定义响应，生成型技能在沙箱中执行
- 来源：[skill_executor.py:15-70](../../openspec/specs/skill-library/spec.md)

**UnifiedSandbox** — 统一沙箱
- 为生成型技能提供隔离的运行环境，限制资源使用和文件系统访问
- 支持超时控制和资源配额管理，防止恶意代码消耗过多资源
- 设计决策：使用 Docker 容器或 seccomp 系统调用过滤实现沙箱隔离
- 来源：[unified_sandbox.py:20-80](../../openspec/specs/skill-library/spec.md)

**SkillSchemaValidator** — 技能 Schema 验证器
- 验证技能的输入输出是否符合 JSON Schema 定义
- 提供友好的错误提示，指出哪些字段不符合要求
- 设计决策：使用 jsonschema 库进行验证，支持 draft-07 标准
- 来源：[skill_schema_validator.py:10-40](../../openspec/specs/skill-library/spec.md)

#### 模块架构

```mermaid
graph TD
    skills.py --> skill_repo.py
    skills.py --> skill_executor.py
    skill_executor.py --> unified_sandbox.py
    skill_executor.py --> skill_schema_validator.py
    skill_executions.py --> skill_execution.py
    SkillLibraryView.vue --> skill.ts
    skill.ts --> skills.py
    skill.ts --> skill_executions.py
```

> **图表来源**
> → 详见 [skill-library §3](../../openspec/specs/skill-library/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `create_skill()` | `(req: CreateSkillRequest) → SkillResponse` | 创建技能 | [skills.py:30-45](../../openspec/specs/skill-library/spec.md) |
| `execute_skill()` | `(skill_id, inputs) → ExecutionResult` | 执行技能 | [skill_executor.py:20-35](../../openspec/specs/skill-library/spec.md) |
| `validate_schema()` | `(schema, data) → ValidationResult` | 验证 Schema | [skill_schema_validator.py:15-30](../../openspec/specs/skill-library/spec.md) |
| `get_execution_log()` | `(execution_id) → ExecutionLog` | 获取执行日志 | [skill_executions.py:25-40](../../openspec/specs/skill-library/spec.md) |

> **章节来源**
> → 详见 [skill-library §4](../../openspec/specs/skill-library/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [skill_executor.py](../../openspec/specs/skill-library/spec.md) | ~130 | service | 技能执行器 |
| [unified_sandbox.py](../../openspec/specs/skill-library/spec.md) | ~110 | service | 统一沙箱 |
| [skills.py](../../openspec/specs/skill-library/spec.md) | ~120 | api | 技能 HTTP 接口 |
| [skill_executions.py](../../openspec/specs/skill-library/spec.md) | ~90 | api | 执行记录 HTTP 接口 |
| [skill.py](../../openspec/specs/skill-library/spec.md) | ~70 | model | 技能数据模型 |
| [skill_repo.py](../../openspec/specs/skill-library/spec.md) | ~80 | repository | 技能查询封装 |

> **章节来源**
> → 详见 [skill-library §2](../../openspec/specs/skill-library/spec.md)

### 1.8 模块：system-monitoring

**职责**：提供实时的运行状态可视化和告警管理能力，解决平台可观测性问题。

#### 项目结构

- **API 层**：`backend/app/api/v1/monitor.py` 提供监控指标查询端点；`backend/app/api/v1/dashboard.py` 提供仪表盘配置和统计数据；`backend/app/api/v1/governance.py` 提供审计日志查询
- **服务层**：`backend/app/services/monitor/collector.py` 负责定时采集服务指标、检查告警、清理旧数据；`backend/app/services/monitor/event_bus.py` 实现事件总线解耦模块通信；`backend/app/services/monitor/ws_manager.py` 管理 WebSocket 连接和广播消息
- **数据层**：`backend/app/models/monitor.py` 定义 ServiceMetric、LLMCallRecord、Alert 三个核心表；`backend/app/repositories/monitor_repo.py` 封装指标保存、查询、告警创建和解析逻辑
- **前端 API 层**：`frontend/src/api/monitor.ts` 封装所有监控相关的 HTTP 请求；`frontend/src/composables/useMonitorWS.ts` 封装 WebSocket 连接、认证、心跳和告警接收
- **前端视图层**：`frontend/src/views/dashboard/SystemDashboardView.vue` 作为主看板容器；`frontend/src/views/dashboard/components/` 下包含 ResourceGauges、ServiceHealthCards、AlertTable、LLMCallStats 等独立组件

> **章节来源**
> → 详见 [system-monitoring §2](../../openspec/specs/system-monitoring/spec.md)
> → 详见 [system-monitoring §4](../../openspec/specs/system-monitoring/spec.md)

#### 核心组件

**MonitorCollector** — 监控指标采集器
- 启动三个独立的异步循环：collect_service_metrics（每 30 秒采集指标）、check_alerts（每 30 秒检查告警条件）、cleanup_old_data（每小时清理过期数据）
- 使用 psutil 获取主机 CPU/内存/磁盘使用率，通过 httpx 异步客户端探测 HTTP 服务可用性
- 设计决策：使用 asyncio.to_thread 将同步的数据库操作和 psutil 调用包装为异步任务，避免阻塞事件循环
- 来源：[collector.py:1-245](../../openspec/specs/system-monitoring/spec.md)

**MonitorWSManager** — WebSocket 管理器
- 管理 WebSocket 连接池，广播消息给所有连接的客户端
- 发送心跳包保持连接活跃，检测断线并重连
- 设计决策：采用发布-订阅模式，EventBus 发布告警事件后，WSManager 订阅并广播给前端
- 来源：[ws_manager.py:1-61](../../openspec/specs/system-monitoring/spec.md)

**EventBus** — 事件总线
- 轻量级异步事件总线，解耦告警产生和推送逻辑
- 支持多种事件类型（alert、metric_update、service_status_change）
- 设计决策：使用 asyncio.Queue 实现异步事件队列，避免阻塞主线程
- 来源：[event_bus.py:1-33](../../openspec/specs/system-monitoring/spec.md)

#### 模块架构

```mermaid
graph TB
    SystemDashboardView --> ResourceGauges
    SystemDashboardView --> ServiceHealthCards
    SystemDashboardView --> AlertTable
    SystemDashboardView --> ResponseTimeChart
    SystemDashboardView --> LLMCallStats
    SystemDashboardView --> OntologyStats
    SystemDashboardView --> DataStats
    SystemDashboardView --> EventStream
    SystemDashboardView --> useMonitorWS
    useMonitorWS --> monitor.ts
    monitor.ts --> collector.py
    collector.py --> event_bus.py
    event_bus.py --> ws_manager.py
    collector.py --> monitor_repo.py
    monitor_repo.py --> monitor.py
    monitor.py --> dashboard.py
    monitor.py --> governance.py
```

> **图表来源**
> → 详见 [system-monitoring §3](../../openspec/specs/system-monitoring/spec.md)

#### 对外接口

| 接口 | 签名 | 用途 | 来源 |
|------|------|------|------|
| `get_resource_metrics()` | `() → ResourceMetrics` | 获取资源指标 | [monitor.py:30-45](../../openspec/specs/system-monitoring/spec.md) |
| `get_service_health()` | `() → ServiceHealth` | 获取服务健康状态 | [monitor.py:50-65](../../openspec/specs/system-monitoring/spec.md) |
| `get_alerts()` | `(status) → AlertList` | 获取告警列表 | [monitor.py:70-85](../../openspec/specs/system-monitoring/spec.md) |
| `get_llm_stats()` | `() → LLMStats` | 获取 LLM 调用统计 | [monitor.py:90-105](../../openspec/specs/system-monitoring/spec.md) |

> **章节来源**
> → 详见 [system-monitoring §4](../../openspec/specs/system-monitoring/spec.md)

#### 文件清单

| 文件 | 行数 | 层级 | 用途 |
|------|------|------|------|
| [collector.py](../../openspec/specs/system-monitoring/spec.md) | ~245 | service | 监控指标采集器 |
| [ws_manager.py](../../openspec/specs/system-monitoring/spec.md) | ~61 | service | WebSocket 管理器 |
| [event_bus.py](../../openspec/specs/system-monitoring/spec.md) | ~33 | service | 事件总线 |
| [monitor.py](../../openspec/specs/system-monitoring/spec.md) | ~218 | api | 监控 HTTP 接口 |
| [dashboard.py](../../openspec/specs/system-monitoring/spec.md) | ~107 | api | 仪表盘 HTTP 接口 |
| [monitor_repo.py](../../openspec/specs/system-monitoring/spec.md) | ~135 | repository | 监控数据查询封装 |
| [monitor.py](../../openspec/specs/system-monitoring/spec.md) | ~80 | model | 监控数据模型 |
| [SystemDashboardView.vue](../../openspec/specs/system-monitoring/spec.md) | ~259 | view | 前端主看板 |
| [useMonitorWS.ts](../../openspec/specs/system-monitoring/spec.md) | ~105 | composable | WebSocket 连接管理 |

> **章节来源**
> → 详见 [system-monitoring §2](../../openspec/specs/system-monitoring/spec.md)

## 2. 核心数据流

### 数据流 1：本体发布流程

用户在本体详情页面完成实体、属性和关系的编辑后，发起版本发布流程。系统首先创建 draft 状态的 OntologyVersion，然后触发组件快照冻结所有关联的函数和动作代码。接着计算新旧版本间的破坏性变更，识别被删除或重命名的实体。管理员审批通过后，系统将版本状态标记为 published 并设置 is_active=true，同时更新所有关联组件的版本引用。发布后的本体通过 /ontology-api 端点暴露只读接口，下游 Agent 和技能可以调用这些接口查询本体结构和实例数据。

```mermaid
sequenceDiagram
    User->>entities.py: POST /entities 创建实体
    entities.py->>entity_repo.py: create(entity)
    entity_repo.py->>entity.py: INSERT INTO ontology_entities
    entity.py-->>entities.py: Entity id
    entities.py-->>User: 201 Created
    
    User->>ontology_publish.py: POST /versions 创建版本
    ontology_publish.py->>version.py: INSERT INTO ontology_versions (status='draft')
    version.py-->>ontology_publish.py: version_id
    ontology_publish.py-->>User: 201 Created
    
    User->>ontology_publish.py: POST /versions/{id}/submit
    ontology_publish.py->>version_component_snapshot.py: snapshot_components(version)
    version_component_snapshot.py->>version_component_snapshot.py: 读取函数源码并计算SHA256
    version_component_snapshot.py->>version.py: UPDATE components_frozen=True
    version_component_snapshot.py-->>ontology_publish.py: 快照完成
    ontology_publish.py->>version.py: UPDATE status='submitted', submitted_at=now()
    ontology_publish.py-->>User: 200 Submitted
    
    Admin->>ontology_publish.py: POST /versions/{id}/approve
    ontology_publish.py->>ontology_impact.py: compute_breaking_changes(old, new)
    ontology_impact.py-->>ontology_publish.py: breaking_changes[]
    ontology_publish.py->>version.py: UPDATE status='published', is_active=True
    ontology_publish.py-->>Admin: 200 Published
```

> **图表来源**
> → 详见 [ontology-modeling §3](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [ontology-modeling §4](../../openspec/specs/ontology-modeling/spec.md)

### 数据流 2：智能体执行流程

用户在前端智能体工作台输入任务描述或加载画布配置，前端调用后端 API 触发执行。对于 Orchestrator 模式，后端通过 LLM 将任务分解为子任务序列，动态选择可用工具并编排执行顺序。对于 GraphEngine 模式，后端将画布配置转换为 DAG，按拓扑排序依次执行每个节点。执行过程中，ToolRouter 根据工具名称查找对应的执行器，传递参数并返回结果。执行完成后，后端记录执行日志并返回给前端，前端渲染执行轨迹和结果。

```mermaid
sequenceDiagram
    User->>AgentWorkbench.vue: 输入任务描述或加载画布
    AgentWorkbench.vue->>agents.py: POST /agents/{id}/execute
    alt Orchestrator 模式
        agents.py->>orchestrator.py: execute(task_description)
        orchestrator.py->>LLM: 分解任务为子任务序列
        LLM-->>orchestrator.py: 子任务列表
        loop 每个子任务
            orchestrator.py->>tool_router.py: call_tool(tool_name, params)
            tool_router.py->>tools/xxx.py: execute(params)
            tools/xxx.py-->>tool_router.py: result
            tool_router.py-->>orchestrator.py: result
        end
        orchestrator.py-->>agents.py: execution_log
    else GraphEngine 模式
        agents.py->>graph_engine.py: execute(graph_config)
        graph_engine.py->>graph_engine.py: 转换为 DAG 并拓扑排序
        loop 每个节点
            graph_engine.py->>tool_router.py: call_tool(node.tool, node.params)
            tool_router.py->>tools/xxx.py: execute(params)
            tools/xxx.py-->>tool_router.py: result
            tool_router.py-->>graph_engine.py: result
        end
        graph_engine.py-->>agents.py: execution_log
    end
    agents.py-->>AgentWorkbench.vue: 200 OK {execution_log}
    AgentWorkbench.vue->>User: 渲染执行轨迹和结果
```

> **图表来源**
> → 详见 [agent §3](../../openspec/specs/agent/spec.md)
> → 详见 [agent §4](../../openspec/specs/agent/spec.md)

> **章节来源**
> → 详见 [ontology-modeling §3](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [agent §3](../../openspec/specs/agent/spec.md)

## 3. 关键设计决策

- **版本提交时立即冻结组件快照**：在 ontology-modeling 模块中，版本提交时立即冻结所有关联的函数和动作代码（而非等到审批通过），防止审批期间代码被篡改导致发布版本与预期不一致。这一设计确保了发布版本的不可变性和可追溯性。来源：[ontology-modeling §4](../../openspec/specs/ontology-modeling/spec.md)

- **Connection 与 Asset 解耦**：在 data-ingestion 模块中，Connection 仅承载物理连接信息和加密凭据，Asset 作为独立的一级公民表示具体的表、视图或非结构化资源。这种设计允许一个 Asset 绑定多个 Connection（主备切换场景），提高了系统的灵活性。来源：[data-ingestion §4](../../openspec/specs/data-ingestion/spec.md)

- **JWT Token 版本号防吊销**：在 platform-infrastructure 模块中，Token 中包含用户 ID 和 token_version，支持通过递增 token_version 吊销特定用户的所有 Token。这一设计避免了传统黑名单方案的存储开销和查询延迟。来源：[platform-infrastructure §4](../../openspec/specs/platform-infrastructure/spec.md)

- **WebSocket 实时推送替代轮询**：在 system-monitoring 模块中，采用 FastAPI WebSocket 实现实时推送机制替代传统轮询，减少网络开销并提升用户体验。EventBus 解耦告警产生和推送逻辑，MonitorWSManager 订阅事件并广播给所有连接的客户端。来源：[system-monitoring §4](../../openspec/specs/system-monitoring/spec.md)

- **插件化执行器架构**：在 action-function 模块中，采用插件化执行器架构，通过 BaseActionExecutor 抽象基类统一 Action 执行接口。具体 Action 类型（SQL、SSH、HTTP）通过子类实现，新增 Action 类型只需添加新的插件类并注册到执行器工厂。来源：[action-function §4](../../openspec/specs/action-function/spec.md)

- **指令式技能与生成型技能分离**：在 skill-library 模块中，指令式技能直接返回预定义响应，生成型技能在 UnifiedSandbox 沙箱中执行以确保安全隔离。这种设计平衡了性能和安全性，指令式技能无需沙箱开销，生成型技能得到充分保护。来源：[skill-library §4](../../openspec/specs/skill-library/spec.md)

> **章节来源**
> → 详见 [ontology-modeling §4](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [data-ingestion §4](../../openspec/specs/data-ingestion/spec.md)
> → 详见 [platform-infrastructure §4](../../openspec/specs/platform-infrastructure/spec.md)
> → 详见 [system-monitoring §4](../../openspec/specs/system-monitoring/spec.md)
> → 详见 [action-function §4](../../openspec/specs/action-function/spec.md)
> → 详见 [skill-library §4](../../openspec/specs/skill-library/spec.md)

## 4. 层级与依赖规则

### 4.1 层级定义（Layer 0-4）

```
Layer 0: 纯数据模型层
  └─ backend/app/models/ — SQLAlchemy ORM 实体定义，不含业务逻辑

Layer 1: 数据验证与序列化层
  └─ backend/app/schemas/ — Pydantic 模型，用于请求/响应数据验证

Layer 2: 数据访问层
  └─ backend/app/repositories/ — 封装数据库查询逻辑
  └─ backend/app/connectors/ — 外部数据源连接器

Layer 3: 业务逻辑层
  └─ backend/app/services/ — 核心业务用例实现
  └─ backend/app/core/ — 基础设施服务（认证、权限、安全）

Layer 4: HTTP 接口层
  └─ backend/app/api/v1/ — 路由注册与请求处理
```

> **章节来源**
> → 详见 [ontology-modeling §2](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

### 4.2 依赖方向规则（高层 → 低层）

依赖方向遵循严格的高层依赖低层原则：L4 可依赖 L0-L3，L3 可依赖 L0-L2，L2 可依赖 L0-L1，L1 可依赖 L0，L0 不依赖任何内部包。同层之间禁止相互依赖（peer_ban 为空数组，表示当前未发现需要同层隔离的目录）。

- **合法示例**: `backend/app/api/v1/entities.py` → `backend/app/repositories/entity_repo.py`（L4 → L2 ✓）
- **非法示例**: `backend/app/models/entity.py` → `backend/app/services/ontology_impact.py`（L0 → L3 ✗）

> **章节来源**
> → 详见 [ontology-modeling §2](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

### 4.3 lint-deps 层级映射（机器可读 YAML，供 lint-deps.py 消费）

```yaml
layers:
  L0: ["backend/app/models/**"]
  L1: ["backend/app/schemas/**"]
  L2: ["backend/app/repositories/**", "backend/app/connectors/**"]
  L3: ["backend/app/services/**", "backend/app/core/**"]
  L4: ["backend/app/api/**"]
rules:
  direction: "higher_may_import_lower"
  peer_ban: []
```

> 三个小节内容必须互相一致：§4.1 定义的层级 = §4.3 YAML 中的层级 = §4.2 依赖规则引用的层级。

> **章节来源**
> → 详见 [ontology-modeling §2](../../openspec/specs/ontology-modeling/spec.md)
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

## 5. 启动与入口

- **HTTP 服务入口**：`backend/app/main.py` 中初始化 FastAPI 应用，注册所有路由中间件，执行系统配置初始化和管理员种子数据创建，最后启动 Uvicorn 服务器监听指定端口。来源：[platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

- **调试服务器入口**：`backend/app/debug_server.py` 提供调试模式下的服务器启动脚本，支持热重载和详细日志输出，便于开发阶段快速迭代。来源：[platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

- **前端应用入口**：`frontend/src/main.ts` 初始化 Vue 应用，挂载 Pinia、Router、i18n 和 Ant Design Vue，然后挂载到 #app DOM 节点。来源：[platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

## 6. 外部依赖

- **数据库**：MySQL 用于持久化存储本体模型、用户数据、监控指标等关系型数据；Neo4j 用于存储本体实体间的图结构关系；MinIO 用于存储文档、图片等非结构化对象；Redis 用于缓存会话数据和临时状态。

- **大模型网关**：平台通过 HTTP API 调用外部大模型服务，用于智能体任务分解、文档抽取、技能生成等场景。大模型网关提供统一的接口抽象，支持多种模型提供商的切换。

- **消息队列**：Kafka 用于异步处理数据接入和监控指标采集任务，解耦生产者与消费者，提高系统的吞吐量和容错能力。

- **对象存储**：MinIO 兼容 S3 协议，用于存储用户上传的文档、导出的本体文件、技能沙箱的输出结果等。

> **章节来源**
> → 详见 [data-ingestion §2](../../openspec/specs/data-ingestion/spec.md)
> → 详见 [agent §2](../../openspec/specs/agent/spec.md)
> → 详见 [system-monitoring §2](../../openspec/specs/system-monitoring/spec.md)

## 7. 性能与约束

- **WebSocket 连接数限制**：system-monitoring 模块的 MonitorWSManager 默认支持最多 100 个并发 WebSocket 连接，超过限制的新连接将被拒绝。这一限制防止服务器资源耗尽，可通过配置文件调整。来源：[system-monitoring §7](../../openspec/specs/system-monitoring/spec.md)

- **监控指标保留策略**：MonitorCollector 每小时清理一次过期数据，默认保留最近 7 天的监控指标和告警记录。过期的数据会被自动删除，防止数据库无限增长。来源：[system-monitoring §4](../../openspec/specs/system-monitoring/spec.md)

- **沙箱资源配额**：skill-library 模块的 UnifiedSandbox 为每个生成型技能执行分配固定的 CPU 和内存配额，执行超时时间为 30 秒。超过配额的执行会被强制终止，防止恶意代码消耗过多资源。来源：[skill-library §4](../../openspec/specs/skill-library/spec.md)

- **Token 刷新频率限制**：platform-infrastructure 模块限制每个用户每分钟最多刷新 5 次 Token，防止滥用刷新接口导致服务器负载过高。来源：[platform-infrastructure §4](../../openspec/specs/platform-infrastructure/spec.md)

- **批量数据同步分片大小**：data-ingestion 模块的 AssetManager 在同步大量数据资产时，采用分片策略，每批最多处理 1000 条记录。超过此数量可能导致内存溢出或超时。来源：[data-ingestion §4](../../openspec/specs/data-ingestion/spec.md)

> **章节来源**
> → 详见 [system-monitoring §4](../../openspec/specs/system-monitoring/spec.md)
> → 详见 [skill-library §4](../../openspec/specs/skill-library/spec.md)
> → 详见 [platform-infrastructure §4](../../openspec/specs/platform-infrastructure/spec.md)
> → 详见 [data-ingestion §4](../../openspec/specs/data-ingestion/spec.md)

## 8. 引用文件清单

> 本文档的详细规格见以下 spec 文档：

| Capability | Spec 文档 | 职责 |
|-----------|----------|------|
| [action-function](../../openspec/specs/action-function/spec.md) | openspec/specs/action-function/spec.md | 提供 Action 和 Function 的执行引擎 |
| [agent](../../openspec/specs/agent/spec.md) | openspec/specs/agent/spec.md | 提供 AI 智能体的创建、编排和执行能力 |
| [data-ingestion](../../openspec/specs/data-ingestion/spec.md) | openspec/specs/data-ingestion/spec.md | 管理物理连接信息和数据资产 |
| [ontology-builder](../../openspec/specs/ontology-builder/spec.md) | openspec/specs/ontology-builder/spec.md | 提供向导式的本体自动构建流程 |
| [ontology-modeling](../../openspec/specs/ontology-modeling/spec.md) | openspec/specs/ontology-modeling/spec.md | 定义和管理领域对象、属性和关系 |
| [platform-infrastructure](../../openspec/specs/platform-infrastructure/spec.md) | openspec/specs/platform-infrastructure/spec.md | 提供全局性的基础能力支撑 |
| [skill-library](../../openspec/specs/skill-library/spec.md) | openspec/specs/skill-library/spec.md | 管理指令式技能的定义和执行 |
| [system-monitoring](../../openspec/specs/system-monitoring/spec.md) | openspec/specs/system-monitoring/spec.md | 提供实时的运行状态可视化和告警管理 |

> 以下源文件未被任何 spec 覆盖，直接列出以供参考：

（当前覆盖率 100%，无未覆盖文件）

# OVERVIEW.md

## 1. 项目概述

ontology 是一个本体管理平台，提供知识图谱建模、数据接入、智能体编排和技能库管理等核心能力。该平台面向企业级用户，支持从原始数据资产到语义化本体模型的抽象与映射，通过版本管理和发布工作流确保模型演进的稳定性和可追溯性。平台采用前后端分离架构，后端基于 FastAPI 构建 RESTful API，前端使用 Vue 3 + TypeScript 实现交互式界面。

## 2. 技术栈

- 后端：Python + FastAPI + Pydantic + SQLAlchemy
- Agent：Python + MCP 协议
- 前端：Vue 3 + TypeScript + Ant Design Vue + ECharts + AntV G6
- 数据库：MySQL（关系型数据存储）+ Neo4j（图数据库）+ MinIO（对象存储）+ Redis（缓存与会话管理）
- 构建工具：npm（Vue CLI）、pip（Python 依赖管理）

## 3. 项目结构

- backend/app/api/v1/ — HTTP 接口层，路由注册与请求分发，按业务模块划分子目录（entities、relations、agents、skills 等）
- backend/app/services/ — 业务逻辑层，核心用例实现（本体发布、智能体执行、数据接入、监控采集等）
- backend/app/models/ — 数据模型层，SQLAlchemy ORM 实体定义（用户、本体、版本、监控指标等）
- backend/app/repositories/ — 数据访问层，封装数据库查询逻辑（entity_repo、relation_repo、monitor_repo 等）
- backend/app/core/ — 基础设施层，认证授权、权限控制、安全工具（JWT、RBAC、密码哈希）
- backend/app/connectors/ — 外部连接器，对接各类数据源（MySQL、PostgreSQL、Oracle、S3、Kafka 等）
- frontend/src/views/ — 前端视图层，按功能模块组织页面（ontology、agent、dashboard、skill-library 等）
- frontend/src/store/ — 状态管理层，Pinia store 管理全局状态（auth、platformConfig、theme 等）
- frontend/src/composables/ — 组合式函数，封装可复用逻辑（useMonitorWS、useLanguage、useToast 等）
- frontend/src/api/ — 前端 API 层，封装 Axios 实例和 HTTP 请求（client.ts、auth.ts、monitor.ts 等）
- frontend/src/router/ — 路由配置层，定义路由规则和权限守卫
- frontend/src/i18n/ — 国际化层，中英文翻译文件
- frontend/src/components/ — 通用组件层，侧边栏、顶部栏、消息提示等共享组件

## 4. 模块职责

- 本体建模 — 定义和管理领域对象（Entity）、属性（Attribute）和关系（Relation），解决数据结构化和语义化的问题。支持多版本管理、跨本体共享和破坏性变更影响分析，通过"草稿→提交→审批→发布"工作流确保模型演进的稳定性。

- 数据接入 — 管理物理连接信息和数据资产，解决多源异构数据的统一接入问题。支持 20+ 种数据源类型（MySQL、PostgreSQL、Oracle、S3、Kafka 等），通过 Connection 承载加密凭据，Asset 作为独立一级公民表示具体资源。

- 智能体管理 — 提供 AI 智能体的创建、编排和执行能力，解决复杂任务的自动化处理问题。支持 Orchestrator 自动规划模式和 GraphEngine 画布编排模式，通过 ToolRouter 分发 15+ 种工具，实现 MCP 协议的 JSON-RPC 端点。

- 行动函数 — 提供 Action 和 Function 的执行引擎，解决对外部系统操作和内部数据计算的问题。Action 侧重于 SQL、SSH、HTTP 等外部操作，Function 侧重于数据计算和逻辑推导，采用插件化执行器架构通过 BaseActionExecutor 统一接口。

- 本体构建器 — 提供向导式的本体自动构建流程，解决从零开始建模的效率问题。支持三步流程（抽取/审核 → 映射 → 水合验证），可从 Word/PDF/Excel 文档、AI 对话引导、手动编辑、JSON/OWL 文件导入等多种方式构建本体。

- 技能库管理 — 管理指令式技能的定义和执行，解决 AI 能力的标准化封装问题。通过 JSON Schema 定义输入输出结构，执行时通过 skill_executor 统一调度，生成型技能在 UnifiedSandbox 沙箱中运行确保安全隔离。

- 平台基础设施 — 提供全局性的基础能力支撑，包括用户认证授权、系统配置管理、国际化支持和路由控制。采用 JWT 无状态认证方案（access token 8 小时、refresh token 7 天），基于角色的细粒度权限控制（RBAC），支持 OIDC 单点登录。

- 系统监控 — 提供实时的运行状态可视化和告警管理能力，解决平台可观测性问题。通过 FastAPI WebSocket 实现实时推送，定期采集主机资源（CPU、内存、磁盘）和外部依赖服务健康状态，前端采用 ECharts 渲染响应时间趋势图和资源使用率仪表盘。

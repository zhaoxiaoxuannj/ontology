## Why

当前系统支持多种关系型数据库连接器（MySQL、PostgreSQL、Oracle 等），但缺少对图数据库 Neo4j 的原生支持。随着知识图谱和关联数据分析需求的增长，用户需要能够直接从 Neo4j 接入数据。本 change 专注实现 Neo4j Connector 核心能力，为后续的对象映射功能奠定数据接入基础。

## What Changes

- **新增 Neo4j Connector**：实现完整的连接器，支持 Bolt 协议连接、连通性测试、元数据发现（节点标签/属性）、Cypher 查询执行
- **注册到 ConnectorRegistry**：将 Neo4j 注册为 `category=database, type=neo4j`，复用现有 Connection 管理流程
- **扩展 Connection 模型说明**：更新注释文档，明确 neo4j 作为 database category 的有效 type 值

## Capabilities

### New Capabilities
- `neo4j-connector`: 实现 Neo4j 图数据库连接器，提供连通性测试、节点标签发现、属性 Schema 提取、数据预览和 Cypher 查询执行能力

### Modified Capabilities
<!-- Existing capabilities whose REQUIREMENTS are changing (not just implementation).
     Only list here if spec-level behavior changes. Each needs a delta spec file.
     Use existing spec names from openspec/specs/. Leave empty if no requirement changes. -->

## Impact

- **后端代码影响**：
  - 新增 `backend/app/connectors/neo4j.py`
  - 更新 `backend/app/models/connection.py` 注释
  - 新增单元测试 `backend/tests/test_neo4j_connector.py`
  
- **依赖影响**：
  - 需在 `backend/requirements.txt` 添加 `neo4j>=5.0,<6.0`
  
- **API 兼容性**：
  - 无需修改现有 API（ConnectorRegistry 已支持动态 type）
  - 前端可通过现有 `/api/v1/connections` 接口创建和测试 Neo4j 连接

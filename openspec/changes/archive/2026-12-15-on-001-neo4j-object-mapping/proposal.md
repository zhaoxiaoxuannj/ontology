## Why

在 Neo4j Connector 实现后，用户需要将图数据映射到本体对象。本 change 专注实现对象映射能力，包括资产发现、字段推荐、Cypher transform 支持和前端 UI 适配，使 Neo4j 数据能够被本体系统消费。

## What Changes

- **Neo4j 资产发现**：将节点标签作为 Asset，支持元数据展示
- **字段映射推荐**：为 Neo4j 资产提供基于属性名匹配的启发式推荐
- **Cypher Transform 支持**：允许 field_mappings 使用 `n.property` 格式的 Cypher 表达式
- **ObjectBinding 验证增强**：验证 Neo4j 绑定的 transform 语法合法性
- **EntityDataService 适配**：识别 neo4j 类型连接，生成 Cypher 查询读取实体数据
- **前端 UI 适配**：ConnectionsPage 和 AssetsPage 支持 Neo4j 类型展示

## Capabilities

### New Capabilities
- `neo4j-mapping`: 实现 Neo4j 数据的对象映射能力，包括资产发现、字段推荐、Cypher transform、绑定验证和数据服务适配

### Modified Capabilities
<!-- Existing capabilities whose REQUIREMENTS are changing (not just implementation).
     Only list here if spec-level behavior changes. Each needs a delta spec file.
     Use existing spec names from openspec/specs/. Leave empty if no requirement changes. -->

## Impact

- **后端代码影响**：
  - 扩展 `backend/app/services/data_plane/mapping_suggest_service.py`（添加 Neo4j 分支）
  - 扩展 `backend/app/services/data_plane/object_binding_service.py`（添加 transform 验证）
  - 扩展 `backend/app/services/data_plane/entity_data_service.py`（生成 Cypher 查询）
  
- **前端代码影响**：
  - 修改 `frontend/src/views/datasource/ConnectionsPage.vue`（添加 Neo4j 表单）
  - 修改 `frontend/src/views/datasource/AssetsPage.vue`（适配 Neo4j 资产展示）
  
- **API 兼容性**：
  - `/api/v1/mapping/suggest` 响应结构扩展 `cypher_hint` 字段（可选）

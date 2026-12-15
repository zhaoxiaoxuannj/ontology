## Context

Neo4j Connector 已实现，现需扩展对象映射能力使图数据可被本体系统消费。

## Goals / Non-Goals

**Goals:**
- 扩展 MappingSuggestService 支持 Neo4j 资产推荐
- 实现 Cypher transform 验证和 EntityDataService 适配
- 前端 UI 支持 Neo4j 连接和资产展示

**Non-Goals:**
- 不修改 Connector 核心逻辑（已在 on-001-neo4j-datasource 完成）

## Decisions

### 1. MappingSuggestService 扩展
添加 Neo4j 分支，基于属性名匹配计算 score，返回 cypher_hint

### 2. Transform 语法规范
仅支持 `n.property` 和 `r.property` 格式，正则验证：`^[nr]\.\w+$`

### 3. Cypher 查询生成
根据 binding 的 field_mappings 构造 RETURN 子句，filter_expr 转为 WHERE

## Risks / Trade-offs

- [Risk] 现有 SQL 导向服务需适配 → 通过 connection.type 判断分支

## Migration Plan

1. 扩展 mapping_suggest_service.py
2. 扩展 object_binding_service.py 验证逻辑
3. 扩展 entity_data_service.py 生成 Cypher
4. 修改前端 ConnectionsPage 和 AssetsPage

## API Contract

### 本次涉及的已有接口

#### 本次需要修改

| # | Method | Path | 变更说明 | 来源文件 |
|---|--------|------|----------|----------|
| 1 | POST | `/api/v1/mapping/suggest` | ✅ 扩展 Neo4j 分支，返回 cypher_hint | `backend/app/services/data_plane/mapping_suggest_service.py` |

### 需要新增的接口

**无需新增独立 API 端点**，仅扩展现有服务逻辑和前端 UI。

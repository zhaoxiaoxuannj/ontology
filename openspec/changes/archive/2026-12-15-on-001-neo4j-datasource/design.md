## Context

当前系统通过 ConnectorRegistry 管理多种数据库连接器，Neo4j 作为图数据库需适配现有协议。

## Goals / Non-Goals

**Goals:**
- 实现 Neo4jConnector，支持连通性测试、元数据发现、Cypher 查询执行
- 注册到 ConnectorRegistry，复用 Connection CRUD API

**Non-Goals:**
- 不实现写入操作（CREATE/MERGE/DELETE）
- 不涉及对象映射和前端 UI

## Decisions

### 1. 实现 DataSourceConnector 协议子集
Neo4jConnector 实现：test(), connect()/close(), list_tables(), get_table_schema(), preview_table(), execute_sql()

### 2. 连接参数结构
params 包含：uri (必填), database (可选，默认 neo4j), encrypted (可选), trust_strategy (可选)

## Risks / Trade-offs

- [Risk] Neo4j 驱动版本兼容性 → 固定 `neo4j>=5.0,<6.0`
- [Risk] Cypher 查询超时 → 添加 30s 超时保护

## Migration Plan

1. 添加依赖 `neo4j>=5.0,<6.0` 到 requirements.txt
2. 新增 `backend/app/connectors/neo4j.py`
3. 更新 connection.py 注释
4. 编写单元测试

## API Contract

### 本次涉及的已有接口

#### 本次无需修改

| # | Method | Path | 描述 | 来源文件 |
|---|--------|------|------|----------|
| 1 | GET | `/api/v1/connections` | 列出所有连接 | `backend/app/api/v1/data_plane/connection.py` |
| 2 | POST | `/api/v1/connections` | 创建连接 | `backend/app/api/v1/data_plane/connection.py` |
| 3 | POST | `/api/v1/connections/{id}/test` | 测试连接 | `backend/app/api/v1/data_plane/connection.py` |

### 需要新增的接口

**无需新增独立 API 端点**，仅新增 Connector 实现。

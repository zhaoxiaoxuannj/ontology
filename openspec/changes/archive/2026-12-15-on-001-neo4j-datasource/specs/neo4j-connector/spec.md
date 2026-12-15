## ADDED Requirements

### Requirement: Neo4j Connector Core Implementation
系统 SHALL 实现 Neo4jConnector 类，注册为 `category=database, type=neo4j`，提供完整的数据库连接器协议实现。

#### Scenario: Connector registration and retrieval
- **WHEN** 调用 `ConnectorRegistry.get_by_category("database", "neo4j")`
- **THEN** 返回 Neo4jConnector 实例，不抛出异常

#### Scenario: Connection test with valid credentials
- **WHEN** 使用正确的 URI、用户名和密码调用 `connector.test(params={"uri": "bolt://localhost:7687"}, credential={"username": "neo4j", "password": "secret"})`
- **THEN** 返回 `(True, "连接成功")`

#### Scenario: Connection test failure handling
- **WHEN** 使用不可达的 URI 或错误密码调用 `connector.test()`
- **THEN** 返回 `(False, "<具体错误信息>")`，不抛出未捕获异常

### Requirement: Neo4j Metadata Discovery
Neo4jConnector SHALL 实现元数据发现能力，包括节点标签列表、属性 Schema 和数据预览。

#### Scenario: List all node labels
- **WHEN** 调用 `connector.list_tables(conn, database="neo4j")`
- **THEN** 返回字符串列表，如 `["Person", "Organization"]`，按字母顺序排序

#### Scenario: Get schema for specific label
- **WHEN** 调用 `connector.get_table_schema(conn, table_name="Person", database="neo4j")`
- **THEN** 返回列表，每个元素包含 `{"name": str, "type": str, "nullable": bool}`

#### Scenario: Preview label data
- **WHEN** 调用 `connector.preview_table(conn, table_name="Person", limit=10)`
- **THEN** 返回 `{"table": "Person", "columns": [...], "rows": [...]}`，行数不超过 10

### Requirement: Neo4j Cypher Query Execution
Neo4jConnector SHALL 实现 Cypher 查询执行能力，支持任意合法 Cypher 语句并返回结构化结果。

#### Scenario: Execute simple MATCH query
- **WHEN** 调用 `connector.execute_sql(conn, "MATCH (n:Person) RETURN n.name, n.age LIMIT 5")`
- **THEN** 返回 `{"columns": ["n.name", "n.age"], "rows": [...], "rowCount": N}`

#### Scenario: Query timeout protection
- **WHEN** 执行耗时超过 30 秒的复杂查询
- **THEN** 查询被中断，返回超时错误

#### Scenario: Invalid Cypher syntax handling
- **WHEN** 执行语法错误的 Cypher 查询
- **THEN** 返回适当的错误信息，不导致服务崩溃

## 1. 依赖与注册

- [ ] 1.1 在 `backend/requirements.txt` 添加 `neo4j>=5.0,<6.0`
- [ ] 1.2 更新 `backend/app/models/connection.py` 注释，将 neo4j 加入 database type 说明

## 2. Neo4j Connector 实现

- [ ] 2.1 创建 `backend/app/connectors/neo4j.py`，定义 Neo4jConnector 类并添加 `@ConnectorRegistry.register("neo4j", category="database")`
- [ ] 2.2 实现 `test()` 方法：使用 GraphDatabase.driver() 建立连接并执行简单查询验证
- [ ] 2.3 实现 `connect()/close()` 方法：管理 Session 生命周期
- [ ] 2.4 实现 `list_tables()` 方法：执行 `CALL db.labels()` 返回节点标签列表
- [ ] 2.5 实现 `get_table_schema()` 方法：对指定标签执行 Cypher 查询提取属性名和类型
- [ ] 2.6 实现 `preview_table()` 方法：执行 `MATCH (n:Label) RETURN n LIMIT N` 并展开为行列格式
- [ ] 2.7 实现 `execute_sql()` 方法：执行任意 Cypher 查询，添加 30 秒超时保护

## 3. 测试与验证

- [ ] 3.1 编写单元测试 `backend/tests/test_neo4j_connector.py`，覆盖连通性测试、元数据发现和查询执行
- [ ] 3.2 运行测试套件，确保无回归问题

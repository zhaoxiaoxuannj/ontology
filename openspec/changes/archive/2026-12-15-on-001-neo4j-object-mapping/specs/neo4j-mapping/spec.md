## ADDED Requirements

### Requirement: Neo4j Field Mapping Suggestion
MappingSuggestService SHALL 为 Neo4j 资产提供基于属性名匹配的启发式推荐，返回候选列表及 Cypher hint。

#### Scenario: Suggest mappings with score calculation
- **WHEN** 对 ObjectType "Person" 和 Neo4j Asset "Person" 调用 `/api/v1/mapping/suggest`
- **THEN** 返回候选列表，完全匹配 score=0.9，部分匹配 score=0.7，标签相似额外 +0.1

#### Scenario: Include cypher_hint in candidates
- **WHEN** 推荐属性 "name"
- **THEN** 候选包含 `cypher_hint: "n.name"`

### Requirement: Cypher Transform Validation
ObjectBinding 创建或更新时，若关联 Neo4j Asset，系统 SHALL 验证 field_mappings 中的 transform 表达式合法性。

#### Scenario: Valid Cypher expressions accepted
- **WHEN** 提交绑定，field_mappings 包含 `{"transform": "n.name"}` 和 `{"transform": "r.type"}`
- **THEN** 绑定创建成功，status 为 "active"

#### Scenario: Invalid transform syntax rejected
- **WHEN** 提交包含 `"n..name"` 或 `"invalid()"` 的 transform
- **THEN** 返回验证错误："transform 语法不合法"

### Requirement: Entity Data Service Neo4j Support
EntityDataService SHALL 识别 neo4j 类型的 connection，生成 Cypher 查询读取实体数据。

#### Scenario: Read entity instances from Neo4j binding
- **WHEN** 调用 `EntityDataService.get_entity_data(entity_id)`，主绑定指向 Neo4j Asset
- **THEN** 构造 Cypher 查询如 `MATCH (n:Person) RETURN n.name AS name LIMIT 100`，返回结果集

#### Scenario: Apply filter expression in WHERE clause
- **WHEN** ObjectBinding 的 filter_expr 为 `"n.age > 18"`
- **THEN** 生成的 Cypher 包含 `WHERE n.age > 18`

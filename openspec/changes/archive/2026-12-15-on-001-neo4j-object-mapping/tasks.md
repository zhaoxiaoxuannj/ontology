## 1. 后端服务扩展

- [ ] 1.1 在 `mapping_suggest_service.py` 添加 Neo4j 分支，实现属性名匹配评分逻辑
- [ ] 1.2 在推荐结果中添加 `cypher_hint` 字段
- [ ] 1.3 在 `object_binding_service.py` 的 `_validate()` 中添加 Neo4j transform 语法验证
- [ ] 1.4 在 `entity_data_service.py` 中识别 neo4j 类型连接，实现 Cypher 查询生成器

## 2. 前端 UI 适配

- [ ] 2.1 在 `ConnectionsPage.vue` 添加 Neo4j 类型选项和专用表单字段（URI、database、encrypted 等）
- [ ] 2.2 实现 URI 格式验证（必须以 bolt://、bolt+s:// 或 neo4j:// 开头）
- [ ] 2.3 在 `AssetsPage.vue` 中识别 Neo4j 资产并调整展示逻辑

## 3. 测试与验证

- [ ] 3.1 编写单元测试验证 Neo4j 推荐逻辑和 transform 验证
- [ ] 3.2 运行全量测试套件，确保无回归问题

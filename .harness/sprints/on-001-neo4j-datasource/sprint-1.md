# Sprint 1: Neo4j Connector 核心实现

**时间**: 2026-12-15 ~ 2026-12-19 (1周)  
**目标**: 实现 Neo4j Connector 并注册到系统，支持连通性测试、元数据发现和 Cypher 查询执行  
**对应Phase**: Phase 1 (依赖与注册) + Phase 2 (Connector 实现) + Phase 3 (测试与验证)

## 任务清单

### Batch 1.1: 依赖安装与模型更新

| 任务ID | 描述 | 负责人 | 预估工时 | 并行标记 |
|--------|------|--------|---------|---------|
| ON-001-neo4j-datasource-1.1 | 在 `backend/requirements.txt` 添加 `neo4j>=5.0,<6.0` | 开发者 | 0.5h | - |
| ON-001-neo4j-datasource-1.2 | 更新 `backend/app/models/connection.py` 注释，将 neo4j 加入 database type 说明 | 开发者 | 0.5h | [P] |

**批次类型**: 服务/核心批次  
**门禁验证内容**: `[APP_START_COMMAND]` 启动成功 + 依赖导入验证

- [ ] 🚧 **批次1.1门禁: L1 Step4 (启动+依赖验证)** | 结果: - |

### Batch 2.1: Connector 核心方法实现

| 任务ID | 描述 | 负责人 | 预估工时 | 并行标记 |
|--------|------|--------|---------|---------|
| ON-001-neo4j-datasource-2.1 | 创建 `backend/app/connectors/neo4j.py`，定义 Neo4jConnector 类并添加注册装饰器 | 开发者 | 1h | - |
| ON-001-neo4j-datasource-2.2 | 实现 `test()` 方法：使用 GraphDatabase.driver() 建立连接并执行简单查询验证 | 开发者 | 1.5h | [P] |
| ON-001-neo4j-datasource-2.3 | 实现 `connect()/close()` 方法：管理 Session 生命周期 | 开发者 | 1h | [P] |

**批次类型**: 服务/核心批次  
**门禁验证内容**: `[APP_START_COMMAND]` 启动成功 + Connector 可实例化

- [ ] 🚧 **批次2.1门禁: L1 Step4 (启动+接口端点验证)** | 结果: - |

### Batch 2.2: 元数据发现方法实现

| 任务ID | 描述 | 负责人 | 预估工时 | 并行标记 |
|--------|------|--------|---------|---------|
| ON-001-neo4j-datasource-2.4 | 实现 `list_tables()` 方法：执行 `CALL db.labels()` 返回节点标签列表 | 开发者 | 1h | - |
| ON-001-neo4j-datasource-2.5 | 实现 `get_table_schema()` 方法：对指定标签执行 Cypher 查询提取属性名和类型 | 开发者 | 1.5h | [P] |
| ON-001-neo4j-datasource-2.6 | 实现 `preview_table()` 方法：执行 `MATCH (n:Label) RETURN n LIMIT N` 并展开为行列格式 | 开发者 | 1.5h | [P] |

**批次类型**: 服务/核心批次  
**门禁验证内容**: `[APP_START_COMMAND]` 启动成功 + 元数据发现功能可用

- [ ] 🚧 **批次2.2门禁: L1 Step4 (启动+数据迁移验证)** | 结果: - |

### Batch 2.3: 查询执行方法实现

| 任务ID | 描述 | 负责人 | 预估工时 | 并行标记 |
|--------|------|--------|---------|---------|
| ON-001-neo4j-datasource-2.7 | 实现 `execute_sql()` 方法：执行任意 Cypher 查询，添加 30 秒超时保护 | 开发者 | 2h | - |

**批次类型**: 服务/核心批次  
**门禁验证内容**: `[APP_START_COMMAND]` 启动成功 + Cypher 查询可执行

- [ ] 🚧 **批次2.3门禁: L1 Step4 (启动+接口端点验证)** | 结果: - |

### Batch 3.1: 测试与回归验证

| 任务ID | 描述 | 负责人 | 预估工时 | 并行标记 |
|--------|------|--------|---------|---------|
| ON-001-neo4j-datasource-3.1 | 编写单元测试 `backend/tests/test_neo4j_connector.py`，覆盖连通性测试、元数据发现和查询执行 | 开发者 | 2h | - |
| ON-001-neo4j-datasource-3.2 | 运行测试套件，确保无回归问题 | 开发者 | 1h | [P] |

**批次类型**: 集成批次  
**门禁验证内容**: `[APP_START_COMMAND]` 启动成功 + 单元测试全部通过

- [ ] 🚧 **批次3.1门禁: L1 Step4 (启动+接口调用链验证)** | 结果: - |

## 👁 人工验证节点

**说明**: 本 feature 为纯后端 Connector 实现，零 UI、零真实外部服务依赖（Neo4j 服务器由测试环境提供，非生产场景），属于内部重构类型，**HV 节点数 = 0**。

## 验证检查点

- [ ] Neo4j Python 驱动成功安装并可导入
- [ ] ConnectorRegistry 能正确加载 neo4j 连接器
- [ ] 连通性测试方法可正常执行（需 Neo4j 测试实例）
- [ ] 元数据发现方法返回正确的标签和属性列表
- [ ] Cypher 查询执行方法可处理合法查询并返回结构化结果
- [ ] 所有单元测试通过，无回归问题

## Sprint 完成标准

- ✅ 所有 11 个任务完成
- ✅ Neo4j Connector 可通过 ConnectorRegistry 获取并正常使用
- ✅ 单元测试覆盖率 ≥ 80%
- ✅ 无阻塞性 bug 或回归问题

## 风险项

- **Neo4j 测试实例不可用**: 若本地无 Neo4j 服务器，部分集成测试可能跳过，需在 CI 环境中补充
- **驱动版本兼容性**: `neo4j>=5.0,<6.0` 可能与旧版 Neo4j 服务器不兼容，需明确最低支持版本
- **Cypher 查询超时边界**: 30 秒超时可能在复杂查询场景下过于严格，需根据实际性能调优

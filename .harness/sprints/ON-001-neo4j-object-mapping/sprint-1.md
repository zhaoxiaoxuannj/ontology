# Sprint 1: Neo4j Object Mapping 功能实现

**时间**: Day 1 - Day 3
**目标**: 完成后端服务扩展、前端 UI 适配和测试验证，实现完整的 Neo4j 对象映射能力
**对应Phase**: Phase 1 (后端服务扩展) + Phase 2 (前端 UI 适配) + Phase 3 (测试与验证)
**Feature ID**: ON-001-neo4j-object-mapping
**Ticket ID**: ON-001

---

## Batch 1: 后端服务扩展（核心批次）

**类型**: 服务/核心批次  
**门禁级别**: 服务/核心门禁  
**任务数**: 4 tasks

| 任务ID | 描述 | 预估工时 | 并行标记 |
|--------|------|---------|---------|
| ON-001-neo4j-object-mapping-1.1 | mapping_suggest_service.py 添加 Neo4j 分支 | 1.5h | - |
| ON-001-neo4j-object-mapping-1.2 | 推荐结果添加 cypher_hint 字段 | 0.5h | [P] |
| ON-001-neo4j-object-mapping-1.3 | object_binding_service.py 添加 Neo4j transform 验证 | 1.5h | - |
| ON-001-neo4j-object-mapping-1.4 | entity_data_service.py 实现 Cypher 查询生成器 | 2h | - |

**依赖关系**: 
- 1.1 → 1.2（推荐服务先支持 Neo4j，再扩展返回字段）
- 1.3 → 1.4（绑定验证需要查询生成器支持）
- 1.1, 1.3 可并行开发

### L1 Step 4 门禁点

- [ ] 🚧 **Batch 1 门禁: `[APP_START_COMMAND]` 启动成功 + 数据迁移通过 + 已实现接口可调用** | 结果: - |

---

## Batch 2: 前端 UI 适配（用户界面批次）

**类型**: 用户界面批次  
**门禁级别**: 用户界面门禁  
**任务数**: 3 tasks

| 任务ID | 描述 | 预估工时 | 并行标记 |
|--------|------|---------|---------|
| ON-001-neo4j-object-mapping-2.1 | ConnectionsPage.vue 添加 Neo4j 表单 | 2h | - |
| ON-001-neo4j-object-mapping-2.2 | URI 格式验证 | 0.5h | [P] |
| ON-001-neo4j-object-mapping-2.3 | AssetsPage.vue 识别 Neo4j 资产 | 1.5h | - |

**依赖关系**: 
- Batch 1 完成后才能开始 Batch 2（前端需要后端 API 就绪）
- 2.1 → 2.2（表单需要先实现，再加验证逻辑）
- 2.1, 2.3 可并行开发

### 👁 人工验证节点 HV-1

**触发时机**: Batch 2 完成，首个用户故事 MVP 可用时  
**验证动作**: 浏览器打开 ConnectionsPage，肉眼看 Neo4j 连接配置表单，测试 URI 格式验证，截图存证  
**预期时间**: ~5 min  
**验证人**: 产品 / 用户

- [ ] 🚧 **Batch 2 门禁: L1 Step4 + 👁 HV-1 (~5 min, 产品/用户)** | 结果: - |

通过后更新为：
```
- [x] 🚧 **Batch 2 门禁: L1 Step4 + 👁 HV-1 PASS** | 结果: ✅ 用户肉眼验收 + 截图 N 张 |
```

---

## Batch 3: 测试与验证（集成批次）

**类型**: 集成批次  
**门禁级别**: 集成门禁  
**任务数**: 2 tasks

| 任务ID | 描述 | 预估工时 | 并行标记 |
|--------|------|---------|---------|
| ON-001-neo4j-object-mapping-3.1 | 单元测试 | 1h | - |
| ON-001-neo4j-object-mapping-3.2 | 回归测试 | 1.5h | - |

**依赖关系**: 
- Batch 1 和 Batch 2 全部完成后才能开始 Batch 3
- 3.1 → 3.2（单元测试先通过，再执行回归测试）

### 👁 人工验证节点 HV-2

**触发时机**: Batch 3 完成，收官前最终验证  
**验证动作**: `[REAL_SERVICE_CHECK]`（若涉真实外部服务）+ 关键 UI 路径验证（ConnectionsPage 配置 → AssetsPage 识别）  
**预期时间**: ~15-20 min  
**验证人**: 产品 / 用户

- [ ] 🚧 **Batch 3 门禁: L1 Step4 + `[E2E_TOOL]` 测试通过 + 👁 HV-2 (~15-20 min, 产品/用户)** | 结果: - |

通过后更新为：
```
- [x] 🚧 **Batch 3 门禁: L1 Step4 + 👁 HV-2 PASS** | 结果: ✅ 用户肉眼验收 + E2E 测试通过 + 截图 N 张 |
```

---

## 👁 人工验证节点汇总（Sprint 47 血教训沉淀 · 2026-04-24 强制）

本 Feature 涉及用户可见 UI（ConnectionsPage.vue, AssetsPage.vue），属于"涉用户 UI"类型，必须识别至少 2 个人工验证节点。

| 节点 ID | 所在批次 | 触发时机 | 验证动作 | 预期时间 | 验证人 |
|---|---|---|---|---|---|
| HV-1 | Batch 2（首个用户故事 MVP 完成）| ConnectionsPage 和 AssetsPage 可用时 | 浏览器打开关联页面 · 肉眼看核心 UI 路径（Neo4j 连接配置、URI 验证、资产识别）· 截图存证 | ~5 min | 产品 / 用户 |
| HV-2 | Batch 3（收官前）| 最后一个用户可见批次门禁 | `[REAL_SERVICE_CHECK]`（若涉真实外部服务）+ 关键 UI · 多条 US 路径各 1 次（完整流程：配置 → 识别 → 验证） | ~15-20 min | 产品 / 用户 |

**HV 节点执行规则**:
- 执行代理（Generator）**暂停**新任务 · 等待验证人反馈
- 验证人反馈"通过" → 继续批次
- 验证人反馈"有问题" → 走 Corrector 或 `/harness.fix` · 不继续后续任务
- 未标注 / 未执行 HV 直接收官 → Constitution VIII -2 · X -1

---

## Sprint 完成标准

- [ ] 所有 9 个任务完成并通过验证
- [ ] Batch 1 服务/核心门禁通过（后端服务启动成功，接口可调用）
- [ ] Batch 2 用户界面门禁通过（前端启动成功，页面可访问）
- [ ] Batch 3 集成门禁通过（E2E 测试通过）
- [ ] **所有 HV 节点全部 PASS 签收**（HV-1 和 HV-2）
- [ ] 代码通过编译检查
- [ ] 契约测试通过
- [ ] 无阻塞性 Bug

---

## 风险项

- **Neo4j 连接兼容性**: 不同版本 Neo4j 的 Cypher 语法可能存在差异，需确保向后兼容
- **URI 格式验证边界**: bolt:// vs neo4j:// vs http:// 等不同协议的 URI 格式需要充分测试
- **Cypher 注入风险**: 查询生成器需要防止 Cypher 注入攻击
- **前端表单验证完整性**: URI 格式验证需要覆盖各种边缘情况（空值、非法字符、端口号等）

---

## 总工时估算

| 批次 | 任务数 | 总工时 |
|------|--------|--------|
| Batch 1 | 4 | 5.5h |
| Batch 2 | 3 | 4h |
| Batch 3 | 2 | 2.5h |
| **合计** | **9** | **12h** |

---

## Sprint 总览

| Sprint | 目标 | 任务数 | 总工时 | 关键交付物 |
|--------|------|--------|--------|-----------|
| Sprint 1 | Neo4j Object Mapping 功能完整实现 | 9 | 12h | 后端服务扩展（4个文件）、前端 UI 适配（2个页面）、测试用例 |

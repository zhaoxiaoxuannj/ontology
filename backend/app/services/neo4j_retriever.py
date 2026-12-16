"""
Neo4j 智能检索器 - 基于 neo4j_graphrag 库

简化版实现，专注于本体数据查询场景：
- Stage 1: 向量检索发现候选实体
- Stage 2: 根据节点类型自动选择检索策略（无需 LLM）
"""
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class Neo4jSmartRetriever:
    """
    Neo4j 智能检索器
    
    核心流程：
    Stage 1: 统一向量索引检索 → 发现候选节点及其类型
    Stage 2: 基于节点类型自动选择最优检索策略（规则驱动，无需 LLM）
    """
    
    def __init__(self, driver, embedder, index_name: str):
        """
        初始化检索器
        
        Args:
            driver: Neo4j Driver 实例
            embedder: Embedding 模型（来自 neo4j_graphrag.embeddings）
            index_name: 向量索引名称
        """
        from neo4j_graphrag.retrievers import VectorRetriever, VectorCypherRetriever
        
        self.driver = driver
        self.embedder = embedder
        self.index_name = index_name
        
        # 初始化统一向量检索器（Stage 1）
        self.unified_retriever = VectorRetriever(
            driver=self.driver,
            index_name=self.index_name,
            embedder=self.embedder
        )
        
        # 检索器缓存（Stage 2 动态创建）
        self._retriever_cache = {}
        
        # 获取 Schema 信息
        self.schema = self._discover_schema()
        
        logger.info(
            f"✓ Neo4j 智能检索器初始化完成 | "
            f"索引: {self.index_name} | "
            f"节点类型: {len(self.schema['nodes'])} | "
            f"关系类型: {len(self.schema['relationships'])}"
        )
    
    def _discover_schema(self) -> Dict[str, Any]:
        """发现图谱 Schema 信息"""
        with self.driver.session() as session:
            # 节点标签
            result = session.run('CALL db.labels()')
            labels = [record['label'] for record in result]
            
            nodes = {}
            for label in labels:
                if label == 'Entity':  # 跳过通用 Entity 标签
                    continue
                    
                count_result = session.run(f'MATCH (n:{label}) RETURN count(n) AS count')
                count = list(count_result)[0]['count']
                
                if count > 0:
                    prop_result = session.run(f'MATCH (n:{label}) RETURN keys(n) AS props LIMIT 3')
                    props_list = list(prop_result)
                    sample_props = props_list[0]['props'] if props_list else []
                    
                    nodes[label] = {
                        "count": count,
                        "properties": sample_props
                    }
            
            # 关系类型
            result = session.run('CALL db.relationshipTypes()')
            rel_types = [record['relationshipType'] for record in result]
            
            relationships = {}
            for rel_type in rel_types:
                pattern_result = session.run(f'''
                    MATCH (a)-[r:{rel_type}]->(b)
                    WITH labels(a)[0] AS from_label, labels(b)[0] AS to_label, count(r) AS count
                    RETURN from_label, to_label, count
                    ORDER BY count DESC
                    LIMIT 3
                ''')
                
                patterns = []
                total_count = 0
                for record in pattern_result:
                    patterns.append({
                        "from": record['from_label'],
                        "to": record['to_label'],
                        "count": record['count']
                    })
                    total_count += record['count']
                
                if patterns:
                    relationships[rel_type] = {
                        "patterns": patterns,
                        "total_count": total_count
                    }
            
            return {
                "nodes": nodes,
                "relationships": relationships
            }
    
    def stage1_discover_candidates(self, query_text: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Stage 1: 统一索引向量检索，发现候选节点
        
        Returns:
            {
                "candidates": [...],      # 候选节点列表
                "node_types": {...},      # 按类型分组的统计
                "dominant_type": "...",   # 主要节点类型
                "total_count": int
            }
        """
        try:
            result = self.unified_retriever.get_search_results(
                query_text=query_text,
                top_k=top_k
            )
            
            candidates = []
            type_stats = {}
            
            for record in result.records:
                data = record.data()
                node = data.get('node', {})
                score = data.get('score', 0)
                
                # 获取业务标签（排除 Entity）
                labels = data.get('nodeLabels', [])
                business_labels = [l for l in labels if l != 'Entity']
                
                if node and business_labels:
                    primary_label = business_labels[0]
                    
                    candidate = {
                        "label": primary_label,
                        "all_labels": business_labels,
                        "properties": node,
                        "score": score,
                        "elementId": data.get('elementId', '')
                    }
                    candidates.append(candidate)
                    
                    # 统计节点类型
                    if primary_label not in type_stats:
                        type_stats[primary_label] = {
                            "count": 0,
                            "max_score": 0,
                            "examples": []
                        }
                    
                    type_stats[primary_label]["count"] += 1
                    type_stats[primary_label]["max_score"] = max(
                        type_stats[primary_label]["max_score"], 
                        score
                    )
                    if len(type_stats[primary_label]["examples"]) < 2:
                        type_stats[primary_label]["examples"].append(node)
            
            # 确定主要节点类型
            dominant_type = None
            if type_stats:
                dominant_type = max(type_stats.keys(), 
                                  key=lambda t: type_stats[t]["max_score"])
            
            return {
                "candidates": candidates,
                "node_types": type_stats,
                "dominant_type": dominant_type,
                "total_count": len(candidates)
            }
        
        except Exception as e:
            logger.error(f"Stage 1 向量检索失败: {e}")
            return {
                "candidates": [],
                "node_types": {},
                "dominant_type": None,
                "total_count": 0
            }
    
    def stage2_auto_select_strategy(self, stage1_result: Dict[str, Any], filters: dict) -> Dict[str, Any]:
        """
        Stage 2: 基于 Stage 1 结果和过滤条件，自动选择检索策略（规则驱动）
        
        策略选择规则：
        1. 如果有额外过滤条件 → 使用 VectorCypherRetriever（向量 + WHERE）
        2. 如果只需要实体信息 → 使用 VectorRetriever（纯向量）
        3. 如果需要关系遍历 → 使用 VectorCypherRetriever（向量 + Cypher）
        
        Returns:
            {
                "strategy": "vector" | "vector_cypher",
                "index_name": str,
                "query_text": str,
                "cypher_query": str | None,  # 仅当 strategy="vector_cypher"
                "top_k": int
            }
        """
        dominant_type = stage1_result.get("dominant_type")
        has_filters = bool(filters)
        
        # 策略 1: 有过滤条件 → 向量 + Cypher WHERE
        if has_filters and dominant_type:
            # 构建 Cypher 查询，添加 WHERE 条件
            where_clauses = []
            params = {}
            
            for i, (attr, value) in enumerate(filters.items()):
                param_key = f"p{i}"
                where_clauses.append(f"node.`{attr}` = ${param_key}")
                params[param_key] = value
            
            cypher_query = f"""
            WITH node
            WHERE {' AND '.join(where_clauses)}
            RETURN node, score
            """
            
            return {
                "strategy": "vector_cypher",
                "index_name": self.index_name,
                "query_text": "",  # 已在 Stage 1 完成向量检索
                "cypher_query": cypher_query,
                "top_k": len(stage1_result["candidates"]),
                "params": params
            }
        
        # 策略 2: 无过滤条件 → 直接返回 Stage 1 结果
        else:
            return {
                "strategy": "vector",
                "index_name": self.index_name,
                "query_text": "",
                "cypher_query": None,
                "top_k": len(stage1_result["candidates"])
            }
    
    def execute_retrieval(self, query_text: str, filters: dict = None, top_k: int = 10) -> Dict[str, Any]:
        """
        执行完整的两阶段检索
        
        Args:
            query_text: 自然语言查询文本
            filters: 额外的精确过滤条件
            top_k: 返回结果数量
            
        Returns:
            {
                "success": bool,
                "stage1": {...},
                "stage2": {...},
                "results": [...],
                "count": int
            }
        """
        try:
            # Stage 1: 发现候选
            stage1_result = self.stage1_discover_candidates(query_text, top_k=top_k * 2)
            
            if not stage1_result['candidates']:
                return {
                    "success": False,
                    "error": "未找到相关候选节点",
                    "stage1": stage1_result
                }
            
            # Stage 2: 选择策略并执行
            stage2_plan = self.stage2_auto_select_strategy(stage1_result, filters or {})
            
            results = []
            
            if stage2_plan['strategy'] == 'vector':
                # 直接使用 Stage 1 的结果
                results = stage1_result['candidates']
            
            elif stage2_plan['strategy'] == 'vector_cypher':
                # 对 Stage 1 的结果应用过滤
                cypher = stage2_plan['cypher_query']
                params = stage2_plan.get('params', {})
                
                with self.driver.session() as session:
                    # 从 Stage 1 的候选中过滤
                    element_ids = [c['elementId'] for c in stage1_result['candidates']]
                    
                    full_cypher = f"""
                    MATCH (n)
                    WHERE elementId(n) IN $elementIds
                    {cypher}
                    """
                    
                    result = session.run(full_cypher, elementIds=element_ids, **params)
                    
                    for record in result:
                        node_data = dict(record['n'])
                        score = record.get('score', 0)
                        
                        # 获取标签
                        label_result = session.run(
                            "MATCH (n) WHERE elementId(n) = $id RETURN labels(n) AS labels",
                            id=record['n'].element_id
                        )
                        labels = list(label_result)[0]['labels']
                        business_labels = [l for l in labels if l != 'Entity']
                        
                        results.append({
                            "label": business_labels[0] if business_labels else "Unknown",
                            "properties": node_data,
                            "score": score
                        })
            
            return {
                "success": True,
                "stage1": stage1_result,
                "stage2": stage2_plan,
                "results": results[:top_k],
                "count": len(results[:top_k])
            }
        
        except Exception as e:
            logger.error(f"检索执行失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def close(self):
        """关闭数据库连接"""
        self.driver.close()
        logger.info("✓ Neo4j 连接已关闭")

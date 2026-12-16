#!/usr/bin/env python3
"""
从 Neo4j 导出数据为 JSON 格式，供 neo4j_bulk_load.py 使用
"""
import json
import os
from neo4j import GraphDatabase

def export_data(uri, user, password, database="neo4j"):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    
    nodes = {}
    relationships = []
    
    with driver.session(database=database) as session:
        # 导出所有节点
        print("正在导出节点...")
        result = session.run("""
            MATCH (n)
            RETURN labels(n) AS labels, 
                   n.id AS id,
                   {k IN keys(n) WHERE k <> 'id' | [k, n[k]]} AS props_list
        """)
        
        for record in result:
            labels = record['labels']
            node_id = record['id']
            
            if not labels or not node_id:
                continue
            
            # 将属性列表转换为字典
            props = {}
            if record['props_list']:
                for key, value in record['props_list']:
                    if key != 'id':  # id 已经单独处理
                        props[key] = value
            
            # 按第一个 label 分组（排除 Entity）
            main_label = next((l for l in labels if l != 'Entity'), labels[0])
            
            if main_label not in nodes:
                nodes[main_label] = []
            
            nodes[main_label].append({
                "id": node_id,
                "props": props
            })
        
        print(f"   导出 {sum(len(v) for v in nodes.values())} 个节点")
        
        # 导出所有关系
        print("正在导出关系...")
        result = session.run("""
            MATCH (a)-[r]->(b)
            RETURN type(r) AS rel_type,
                   labels(a)[0] AS start_label,
                   a.id AS start_id,
                   labels(b)[0] AS end_label,
                   b.id AS end_id,
                   {k IN keys(r) | [k, r[k]]} AS props_list
        """)
        
        for record in result:
            props = {}
            if record['props_list']:
                for key, value in record['props_list']:
                    props[key] = value
            
            relationships.append({
                "type": record['rel_type'],
                "start_label": record['start_label'],
                "start": record['start_id'],
                "end_label": record['end_label'],
                "end": record['end_id'],
                "props": props
            })
        
        print(f"   导出 {len(relationships)} 个关系")
    
    driver.close()
    
    # 保存为 JSON
    output = {
        "nodes": nodes,
        "relationships": relationships
    }
    
    output_file = "exported_data.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 数据已导出到 {output_file}")
    print(f"   节点: {sum(len(v) for v in nodes.values()):,}")
    print(f"   关系: {len(relationships):,}")
    
    return output_file


if __name__ == "__main__":
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD")
    
    if not password:
        print("错误：请设置 NEO4J_PASSWORD 环境变量")
        exit(1)
    
    export_data(uri, user, password)

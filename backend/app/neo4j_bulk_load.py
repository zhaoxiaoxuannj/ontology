#!/usr/bin/env python3
"""
neo4j_bulk_load.py —— Neo4j 批量导入脚本（UNWIND + 分批事务 + 断点可重跑）

适用规模：10 万 ~ 500 万节点/关系。再往上请走 neo4j-admin import（见 README 段）。

安装依赖:
    pip install "neo4j>=5.20"

运行:
    export NEO4J_URI=bolt://localhost:7687
    export NEO4J_USER=neo4j
    export NEO4J_PASSWORD=yourpassword

    # 内置演示数据（产品 / 安装包 / 平台），跑通链路并测吞吐
    python neo4j_bulk_load.py --demo-rows 20000 --batch-size 2000

    # 吃自己的 JSON
    python neo4j_bulk_load.py --file data.json --batch-size 2000

JSON 结构:
{
  "nodes": {
    "Product":              [{"id": "P001", "name": "交换机", "props": {...}}],
    "InstallationPackage":  [{"id": "K001", "name": "pkg_3.2.1_win64"}]
  },
  "relationships": [
    {"type": "HAS_PACKAGE",
     "start_label": "Product", "start": "P001",
     "end_label": "InstallationPackage", "end": "K001",
     "props": {"since": "3.0"}}
  ]
}
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from typing import Any, Iterable, Iterator
from pathlib import Path

from neo4j import GraphDatabase

# --------------------------------------------------------------------------
# Schema：约束必须先于数据建立，否则 MERGE 会退化成全表扫描
# --------------------------------------------------------------------------
SCHEMA_STATEMENTS = [
    "CREATE CONSTRAINT product_id IF NOT EXISTS "
    "FOR (n:Product) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT package_id IF NOT EXISTS "
    "FOR (n:InstallationPackage) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT platform_id IF NOT EXISTS "
    "FOR (n:Platform) REQUIRE n.id IS UNIQUE",
]

# label / rel-type 无法参数化，只能拼接，因此必须白名单校验
SAFE_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")


def check_ident(name: str, kind: str) -> str:
    if not SAFE_IDENT.match(name):
        raise ValueError(f"非法的 {kind}: {name!r}（仅允许字母数字下划线）")
    return name


# --------------------------------------------------------------------------
# Cypher 模板
# --------------------------------------------------------------------------
def node_query(label: str) -> str:
    """为节点添加 Entity label + 原有 label"""
    label = check_ident(label, "label")
    return (
        "UNWIND $rows AS row "
        f"MERGE (n:`{label}`:`Entity` {{id: row.id}}) "
        "SET n += coalesce(row.props, {})"
    )


def rel_query(rel_type: str, start_label: str, end_label: str) -> str:
    rel_type = check_ident(rel_type, "relationship type")
    start_label = check_ident(start_label, "label")
    end_label = check_ident(end_label, "label")
    return (
        "UNWIND $rows AS row "
        f"MATCH (a:`{start_label}` {{id: row.start}}) "
        f"MATCH (b:`{end_label}` {{id: row.end}}) "
        f"MERGE (a)-[r:`{rel_type}`]->(b) "
        "SET r += coalesce(row.props, {})"
    )


# --------------------------------------------------------------------------
# 工具
# --------------------------------------------------------------------------
def chunked(seq: list[Any], size: int) -> Iterator[list[Any]]:
    for i in range(0, len(seq), size):
        yield seq[i : i + size]


# --------------------------------------------------------------------------
# 导出为 OWL/TTL 格式
# --------------------------------------------------------------------------
def export_to_owl(payload: dict, output_file: str, format: str = "turtle") -> None:
    """
    将 Neo4j 数据模型导出为 OWL/TTL 本体文件
    
    Args:
        payload: 包含 nodes 和 relationships 的字典
        output_file: 输出文件路径
        format: 输出格式 ('turtle', 'owl-xml', 'rdf-xml')
    """
    print(f"\n📤 导出本体文件")
    print(f"   输出路径: {output_file}")
    print(f"   格式: {format}")
    
    nodes = payload.get("nodes", {})
    relationships = payload.get("relationships", [])
    
    # 构建本体结构
    classes = []
    properties = []
    
    # 1. 从节点标签生成类（Classes）
    for label, instances in nodes.items():
        if not instances:
            continue
        
        # 提取示例属性作为数据属性
        sample_props = instances[0].get("props", {})
        data_props = []
        
        for prop_name, prop_value in sample_props.items():
            # 推断数据类型
            if isinstance(prop_value, bool):
                prop_type = "boolean"
            elif isinstance(prop_value, (int, float)):
                prop_type = "number"
            else:
                prop_type = "string"
            
            data_props.append({
                "name": f"{label.lower()}_{prop_name}",
                "name_cn": prop_name,
                "type": "data_property",
                "domain": label,
                "range": prop_type,
                "required": False,
                "description": f"{label} 的 {prop_name} 属性"
            })
        
        classes.append({
            "name": label,
            "name_cn": _label_to_chinese(label),
            "description": f"{label} 实体类",
            "parent": "Entity",  # 继承自 Entity
            "disjoint_with": []
        })
        
        properties.extend(data_props)
    
    # 2. 从关系类型生成对象属性（Object Properties）
    seen_rel_types = set()
    for rel in relationships:
        rel_type = rel["type"]
        if rel_type in seen_rel_types:
            continue
        seen_rel_types.add(rel_type)
        
        start_label = rel["start_label"]
        end_label = rel["end_label"]
        
        properties.append({
            "name": rel_type.lower(),
            "name_cn": _rel_type_to_chinese(rel_type),
            "type": "object_property",
            "domain": start_label,
            "range": end_label,
            "required": False,
            "description": f"{start_label} 到 {end_label} 的 {rel_type} 关系"
        })
    
    # 3. 构建本体字典
    ontology = {
        "classes": classes,
        "properties": properties
    }
    
    # 4. 使用 semantica 导出
    try:
        from semantica.export import export_owl
        export_owl(ontology, output_file, format=format)
        
        print(f"✅ 本体文件已导出: {output_file}")
        file_size = Path(output_file).stat().st_size
        print(f"   文件大小: {file_size:,} bytes")
        print(f"   类数量: {len(classes)}")
        print(f"   属性数量: {len(properties)}")
        
    except ImportError:
        print("⚠️  警告: semantica 库未安装，使用简单 TTL 导出")
        _export_simple_ttl(ontology, output_file, format)
    except Exception as e:
        print(f"❌ 导出失败: {e}")
        raise


def _export_simple_ttl(ontology: dict, output_file: str, format: str) -> None:
    """
    简单的 TTL 导出（不依赖 semantica）
    """
    classes = ontology.get("classes", [])
    properties = ontology.get("properties", [])
    
    lines = [
        "@prefix : <http://example.org/ontology#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "# ============================================",
        "# 自动生成的本体定义",
        "# ============================================",
        ""
    ]
    
    # 导出类
    lines.append("# Classes")
    for cls in classes:
        name = cls["name"]
        name_cn = cls.get("name_cn", name)
        desc = cls.get("description", "")
        parent = cls.get("parent")
        
        if parent:
            lines.append(f":{name} rdf:type owl:Class ;")
            lines.append(f"    rdfs:subClassOf :{parent} ;")
        else:
            lines.append(f":{name} rdf:type owl:Class ;")
        
        lines.append(f'    rdfs:label "{name_cn}"@zh ;')
        lines.append(f'    rdfs:comment "{desc}"@zh .')
        lines.append("")
    
    # 导出数据属性
    lines.append("# Data Properties")
    for prop in properties:
        if prop["type"] != "data_property":
            continue
        
        name = prop["name"]
        name_cn = prop.get("name_cn", name)
        domain = prop["domain"]
        range_type = prop["range"]
        desc = prop.get("description", "")
        
        # 映射到 XSD 类型
        xsd_type = {
            "string": "xsd:string",
            "number": "xsd:decimal",
            "boolean": "xsd:boolean",
            "date": "xsd:dateTime"
        }.get(range_type, "xsd:string")
        
        lines.append(f":{name} rdf:type owl:DatatypeProperty ;")
        lines.append(f"    rdfs:domain :{domain} ;")
        lines.append(f"    rdfs:range {xsd_type} ;")
        lines.append(f'    rdfs:label "{name_cn}"@zh ;')
        lines.append(f'    rdfs:comment "{desc}"@zh .')
        lines.append("")
    
    # 导出对象属性
    lines.append("# Object Properties")
    for prop in properties:
        if prop["type"] != "object_property":
            continue
        
        name = prop["name"]
        name_cn = prop.get("name_cn", name)
        domain = prop["domain"]
        range_class = prop["range"]
        desc = prop.get("description", "")
        
        lines.append(f":{name} rdf:type owl:ObjectProperty ;")
        lines.append(f"    rdfs:domain :{domain} ;")
        lines.append(f"    rdfs:range :{range_class} ;")
        lines.append(f'    rdfs:label "{name_cn}"@zh ;')
        lines.append(f'    rdfs:comment "{desc}"@zh .')
        lines.append("")
    
    # 写入文件
    content = "\n".join(lines)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 简单 TTL 文件已导出: {output_file}")
    file_size = Path(output_file).stat().st_size
    print(f"   文件大小: {file_size:,} bytes")
    print(f"   类数量: {len(classes)}")
    print(f"   属性数量: {len(properties)}")


def _label_to_chinese(label: str) -> str:
    """将英文标签转换为中文名称（简单映射）"""
    mapping = {
        "Product": "产品",
        "InstallationPackage": "安装包",
        "Platform": "平台",
        "Entity": "实体",
    }
    return mapping.get(label, label)


def _rel_type_to_chinese(rel_type: str) -> str:
    """将关系类型转换为中文名称（简单映射）"""
    mapping = {
        "HAS_PACKAGE": "拥有安装包",
        "RUNS_ON": "运行于",
        "DEPENDS_ON": "依赖于",
        "CONTAINS": "包含",
    }
    return mapping.get(rel_type, rel_type)


def run_batches(
    driver,
    query: str,
    rows: list[dict],
    batch_size: int,
    database: str,
    label: str,
) -> float:
    """按批执行，返回平均每秒行数。execute_query 自带重试，不要在外面再包一层重试。"""
    if not rows:
        return 0.0
    total, started, t0 = len(rows), 0, time.perf_counter()
    for batch in chunked(rows, batch_size):
        driver.execute_query(
            query,
            parameters_={"rows": batch},
            database_=database,
        )
        total_batches = (total + batch_size - 1) // batch_size
        started += len(batch)
        done_batches = started // batch_size
        if done_batches % 5 == 0 or started == total:
            elapsed = time.perf_counter() - t0
            rate = started / elapsed if elapsed else 0
            print(
                f"  [{label}] {started}/{total}  "
                f"batch {done_batches}/{total_batches}  "
                f"{rate:,.0f} rows/s",
                flush=True,
            )
    elapsed = time.perf_counter() - t0
    print(f"  [{label}] 完成 {total} 行，耗时 {elapsed:.2f}s，"
          f"平均 {total / elapsed:,.0f} rows/s\n", flush=True)
    return total / elapsed if elapsed else 0.0


def load_graph(driver, payload: dict, batch_size: int, database: str) -> None:
    nodes: dict[str, list[dict]] = payload.get("nodes", {})
    rels: list[dict] = payload.get("relationships", [])

    print("== 1/3 建立约束与索引")
    for stmt in SCHEMA_STATEMENTS:
        try:
            driver.execute_query(stmt, database_=database)
            constraint_name = stmt.split('CONSTRAINT')[1].split(' ')[0]
            print(f"   ✅ {constraint_name}")
        except Exception as e:
            error_msg = str(e).lower()
            if "already exists" in error_msg or "already defined" in error_msg:
                constraint_name = stmt.split('CONSTRAINT')[1].split(' ')[0]
                print(f"   ⏭️  {constraint_name} (已存在)")
            else:
                print(f"   ❌ 约束创建失败: {e}")
                raise
    print("   ok\n")

    print("== 2/3 写入节点")
    for label, rows in nodes.items():
        run_batches(driver, node_query(label), rows, batch_size, database, label)

    print("== 3/3 写入关系")
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for r in rels:
        key = (r["type"], r["start_label"], r["end_label"])
        grouped.setdefault(key, []).append(
            {"start": r["start"], "end": r["end"], "props": r.get("props")}
        )
    for (rel_type, sl, el), rows in grouped.items():
        run_batches(
            driver, rel_query(rel_type, sl, el), rows, batch_size, database,
            f"{rel_type}({sl}->{el})",
        )


def verify(driver, database: str) -> None:
    print("== 校验")
    rec, _, _ = driver.execute_query(
        "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS c ORDER BY c DESC",
        database_=database,
    )
    for r in rec:
        print(f"   {r['label'] or '(无标签)'}: {r['c']:,}")
    rec, _, _ = driver.execute_query(
        "MATCH ()-[r]->() RETURN type(r) AS t, count(*) AS c ORDER BY c DESC",
        database_=database,
    )
    for r in rec:
        print(f"   -[{r['t']}]-: {r['c']:,}")


# --------------------------------------------------------------------------
# 演示数据：产品 -> 安装包 -> 适用平台
# --------------------------------------------------------------------------
def demo_payload(n_nodes: int) -> dict:
    n_products = max(1, n_nodes // 4)
    n_packages = max(1, n_nodes // 2)
    platforms = ["Windows", "Linux", "ARM64", "macOS"]

    products = [
        {"id": f"P{i:07d}", "props": {"name": f"产品型号-{i}", "category": "网络设备"}}
        for i in range(1, n_products + 1)
    ]
    packages = [
        {"id": f"K{i:07d}",
         "props": {"name": f"pkg_{i}.tar.gz", "version": f"3.{i % 20}.0",
                   "size_mb": (i * 7) % 900}}
        for i in range(1, n_packages + 1)
    ]
    plats = [{"id": p, "props": {"name": p}} for p in platforms]

    has_pkg = [
        {"type": "HAS_PACKAGE",
         "start_label": "Product", "start": prod["id"],
         "end_label": "InstallationPackage", "end": packages[i % n_packages]["id"],
         "props": {"since": "3.0"}}
        for i, prod in enumerate(products)
    ]
    runs_on = [
        {"type": "RUNS_ON",
         "start_label": "InstallationPackage", "start": pkg["id"],
         "end_label": "Platform", "end": platforms[i % len(platforms)],
         "props": {}}
        for i, pkg in enumerate(packages)
    ]
    return {
        "nodes": {
            "Product": products,
            "InstallationPackage": packages,
            "Platform": plats,
        },
        "relationships": has_pkg + runs_on,
    }


# --------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Neo4j 批量导入（UNWIND 分批）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 基本用法：导入演示数据
  python neo4j_bulk_load.py --demo-rows 5000 --batch-size 2000
  
  # 从 JSON 文件导入
  python neo4j_bulk_load.py --file data.json --batch-size 2000
  
  # 导出为 TTL 本体文件
  python neo4j_bulk_load.py --demo-rows 100 --export-owl ontology.ttl
  
  # 导出为 OWL-XML 格式
  python neo4j_bulk_load.py --demo-rows 100 --export-owl ontology.owl --owl-format owl-xml
  
  # 只导出不导入 Neo4j
  python neo4j_bulk_load.py --file data.json --export-owl output.ttl --skip-import
        """
    )
    ap.add_argument("--uri", default=os.getenv("NEO4J_URI", "bolt://localhost:7687"))
    ap.add_argument("--user", default=os.getenv("NEO4J_USER", "neo4j"))
    ap.add_argument("--password", default=os.getenv("NEO4J_PASSWORD","neo4j123"))
    ap.add_argument("--database", default=os.getenv("NEO4J_DATABASE", "neo4j"))
    ap.add_argument("--file", help="输入 JSON 路径；不给则用内置演示数据")
    ap.add_argument("--demo-rows", type=int, default=5000,
                    help="演示数据规模（节点数，约为总写入行的 1/3）")
    ap.add_argument("--batch-size", type=int, default=2000,
                    help="每批行数，建议 1000+，5 万行/批以内")
    ap.add_argument("--skip-verify", action="store_true")
    
    # OWL/TTL 导出参数
    ap.add_argument("--export-owl", type=str, metavar="FILE",
                    help="导出为 OWL/TTL 文件（指定输出路径）")
    ap.add_argument("--owl-format", type=str, choices=["turtle", "owl-xml", "rdf-xml"],
                    default="turtle", help="OWL 导出格式（默认: turtle）")
    ap.add_argument("--skip-import", action="store_true",
                    help="跳过 Neo4j 导入，仅导出本体文件")
    
    args = ap.parse_args()

    if not args.password and not args.skip_import:
        print("错误：未提供密码，请设置 NEO4J_PASSWORD 或传 --password", file=sys.stderr)
        return 2

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            payload = json.load(f)
        print(f"载入 {args.file}")
    else:
        payload = demo_payload(args.demo_rows)
        print(f"使用演示数据（约 {args.demo_rows} 节点）")

    nodes_total = sum(len(v) for v in payload.get("nodes", {}).values())
    rels_total = len(payload.get("relationships", []))
    print(f"待处理：{nodes_total:,} 节点 / {rels_total:,} 关系，"
          f"batch_size={args.batch_size}\n")

    # 如果指定了导出 OWL，先导出
    if args.export_owl:
        export_to_owl(payload, args.export_owl, args.owl_format)
        
        # 如果设置了 skip-import，到此结束
        if args.skip_import:
            print("\n✅ 仅导出模式，跳过 Neo4j 导入")
            return 0

    # 导入到 Neo4j
    driver = GraphDatabase.driver(args.uri, auth=(args.user, args.password))
    t0 = time.perf_counter()
    try:
        driver.verify_connectivity()
        load_graph(driver, payload, args.batch_size, args.database)
        if not args.skip_verify:
            verify(driver, args.database)
    finally:
        driver.close()

    print(f"\n总耗时 {time.perf_counter() - t0:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
#（注：内容由AI生成）

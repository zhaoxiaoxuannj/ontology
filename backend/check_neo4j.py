#!/usr/bin/env python3
"""
检查 Neo4j 连接和版本信息
"""
import os
import sys

try:
    from neo4j import GraphDatabase
except ImportError:
    print("❌ 错误: neo4j 模块未安装")
    print("   安装命令: pip install neo4j")
    sys.exit(1)

def check_neo4j():
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD")
    
    if not password:
        print("❌ 错误: 未设置 NEO4J_PASSWORD 环境变量")
        print("   设置方法: export NEO4J_PASSWORD=yourpassword")
        return False
    
    print(f"🔍 检查 Neo4j 连接...")
    print(f"   URI: {uri}")
    print(f"   用户: {user}")
    
    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        
        # 测试连接
        driver.verify_connectivity()
        print("✅ 连接成功")
        
        # 获取版本信息
        result = driver.execute_query("CALL dbms.components() YIELD name, versions RETURN name, versions[0] AS version")
        record = list(result.records)[0]
        version = record['version']
        print(f"✅ Neo4j 版本: {version}")
        
        # 解析版本号
        major_version = int(version.split('.')[0])
        print(f"   主版本: {major_version}")
        
        if major_version >= 5:
            print("   ✅ 支持新语法 (CREATE CONSTRAINT ... IF NOT EXISTS)")
        elif major_version == 4:
            print("   ⚠️  使用旧语法 (CREATE CONSTRAINT ... ON ...)")
        else:
            print(f"   ⚠️  版本较老 ({version})，可能不兼容")
        
        # 检查数据库
        database = os.getenv("NEO4J_DATABASE", "neo4j")
        print(f"\n📊 检查数据库: {database}")
        try:
            result = driver.execute_query("SHOW DATABASES YIELD name, currentStatus WHERE name = $db", parameters_={"db": database})
            records = list(result.records)
            if records:
                status = records[0]['currentStatus']
                print(f"   ✅ 数据库状态: {status}")
            else:
                print(f"   ⚠️  数据库 {database} 不存在")
        except Exception as e:
            print(f"   ⚠️  无法检查数据库: {e}")
        
        driver.close()
        return True
        
    except Exception as e:
        print(f"❌ 连接失败: {type(e).__name__}: {e}")
        print("\n可能的原因:")
        print("1. Neo4j 服务未启动")
        print("2. 用户名或密码错误")
        print("3. URI 地址不正确")
        print("4. 防火墙阻止连接")
        return False


if __name__ == "__main__":
    success = check_neo4j()
    sys.exit(0 if success else 1)

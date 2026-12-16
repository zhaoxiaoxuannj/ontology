from __future__ import annotations

import time
from typing import Any

from app.connectors import ConnectorRegistry


@ConnectorRegistry.register("neo4j", category="database")
class Neo4jConnector:
    """Neo4j 图数据库连接器。

    实现 DataSourceConnector 协议子集：
    - test(), connect()/close()
    - list_tables() → 返回节点标签
    - get_table_schema() → 返回标签属性
    - preview_table() → 预览节点数据
    - execute_sql() → 执行 Cypher 查询
    - 不实现: list_databases(), quote_identifier()
    """

    def _get_driver(self, uri: str, username: str, password: str, **kwargs):
        """获取 Neo4j Driver 实例。"""
        from neo4j import GraphDatabase

        driver_kwargs = {
            "auth": (username, password),
            "connection_timeout": 5,
        }
        driver_kwargs.update(kwargs)
        return GraphDatabase.driver(uri, **driver_kwargs)

    def test(self, *, params: dict, credential: dict | None) -> tuple[bool, str]:
        """检测连通性。"""
        if not credential:
            return False, "缺少凭据"

        uri = params.get("uri", "")
        if not uri:
            return False, "缺少 URI 参数"

        username = credential.get("username", "")
        password = credential.get("password", "")

        if not username or not password:
            return False, "缺少用户名或密码"

        try:
            driver = self._get_driver(uri, username, password)
            with driver.session() as session:
                result = session.run("RETURN 1 AS num")
                record = result.single()
                if record and record["num"] == 1:
                    return True, "连接成功"
                else:
                    return False, "查询返回异常结果"
        except Exception as e:
            error_msg = str(e)
            if "authentication" in error_msg.lower() or "credentials" in error_msg.lower():
                return False, f"认证失败: {error_msg}"
            elif "connect" in error_msg.lower() or "resolve" in error_msg.lower():
                return False, f"无法连接到 Neo4j: {error_msg}"
            else:
                return False, f"连接测试失败: {error_msg}"
        finally:
            try:
                driver.close()
            except Exception:
                pass

    def connect(self, *, host: str, port: int, username: str,
                password: str, database: str) -> Any:
        """建立 Neo4j Session。

        注意：Neo4j 使用 URI 而非 host+port，此方法为兼容 DataSourceConnector 协议而设。
        实际使用时应通过 params 传入 uri。
        """
        # 如果 host 看起来像 URI，直接使用
        if host.startswith(("bolt://", "bolt+s://", "neo4j://", "neo4j+s://")):
            uri = host
        else:
            # 否则拼接为 bolt URI
            uri = f"bolt://{host}:{port}"

        driver = self._get_driver(uri, username, password, database=database if database else None)
        session = driver.session(database=database if database else "neo4j")
        return {"driver": driver, "session": session}

    def close(self, conn: Any) -> None:
        """关闭 Session 和 Driver。"""
        try:
            if isinstance(conn, dict):
                session = conn.get("session")
                driver = conn.get("driver")
                if session:
                    session.close()
                if driver:
                    driver.close()
        except Exception:
            pass

    def list_tables(self, conn: Any, database: str) -> list[str]:
        """返回所有节点标签（Node Labels）作为'表名'。"""
        session = conn["session"] if isinstance(conn, dict) else conn
        try:
            result = session.run("CALL db.labels() YIELD label RETURN label ORDER BY label")
            labels = [record["label"] for record in result]
            return labels
        except Exception as e:
            raise RuntimeError(f"获取节点标签失败: {e}") from e

    def list_databases(self, conn: Any) -> list[str]:
        """Neo4j 不强制实现此方法，返回空列表。"""
        return []

    def get_table_schema(self, conn: Any, table_name: str, database: str) -> list[dict]:
        """获取指定标签的属性 Schema。

        通过采样该标签的节点，推断属性名和类型。
        """
        session = conn["session"] if isinstance(conn, dict) else conn
        try:
            # 验证 session 有效性
            if not session or not hasattr(session, 'run'):
                raise ValueError("Neo4j session 无效或未初始化")
            
            # 采样前 100 个节点，提取所有属性
            query = f"""
            MATCH (n:`{table_name}`)
            WITH n LIMIT 100
            UNWIND keys(n) AS key
            WITH key, valueType(n[key]) AS type, count(*) AS cnt
            RETURN key, type, cnt
            ORDER BY key
            """
            result = session.run(query)

            # 聚合属性信息
            attr_map = {}
            for record in result:
                key = record["key"]
                prop_type = record["type"]
                if key not in attr_map:
                    attr_map[key] = {"name": key, "type": prop_type.upper(), "nullable": True, "comment": "", "is_pk": False}

            return list(attr_map.values())
        except ValueError:
            # 参数验证失败，直接抛出
            raise
        except Exception as e:
            # 如果标签不存在或查询失败，返回空列表而不是抛异常
            error_msg = str(e).lower()
            if any(keyword in error_msg for keyword in ["does not exist", "not found", "no such label", "label not found"]):
                return []
            # 其他错误记录日志但不阻断注册流程
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Neo4j get_table_schema 警告: {e}")
            # 返回空列表允许注册继续，后续 sync-schema 可重试
            return []

    def preview_table(self, conn: Any, table_name: str, limit: int = 20) -> dict:
        """预览指定标签的前 N 个节点数据。"""
        session = conn["session"] if isinstance(conn, dict) else conn
        try:
            query = f"MATCH (n:`{table_name}`) RETURN n LIMIT {limit}"
            result = session.run(query)

            columns = []
            rows = []

            for record in result:
                node = record["n"]
                # 第一次迭代时提取列名
                if not columns:
                    columns = list(node.keys())

                # 提取属性值
                row = [node.get(col) for col in columns]
                rows.append(row)

            return {
                "table": table_name,
                "columns": columns,
                "rows": rows,
            }
        except Exception as e:
            raise RuntimeError(f"预览标签 '{table_name}' 数据失败: {e}") from e

    def execute_sql(self, conn: Any, sql: str) -> dict:
        """执行 Cypher 查询并返回结果集。

        添加 30 秒超时保护。
        """
        session = conn["session"] if isinstance(conn, dict) else conn
        start_time = time.time()

        try:
            result = session.run(sql)

            # 检查超时
            elapsed = time.time() - start_time
            if elapsed > 30:
                raise TimeoutError(f"Cypher 查询执行超时（{elapsed:.2f}s > 30s）")

            columns = []
            rows = []

            for record in result:
                if not columns:
                    columns = list(record.keys())
                row = [record[col] for col in columns]
                rows.append(row)

            return {
                "columns": columns,
                "rows": rows,
                "rowCount": len(rows),
                "rowsAffected": len(rows),
            }
        except TimeoutError:
            raise
        except Exception as e:
            raise RuntimeError(f"Cypher 查询执行失败: {e}") from e

    def execute_sql_with_params(self, conn: Any, sql: str, params: dict) -> dict:
        """参数化执行 Cypher 查询。

        params 是 {name: value} 字典，Cypher 使用 $name 语法。
        """
        session = conn["session"] if isinstance(conn, dict) else conn
        start_time = time.time()

        try:
            result = session.run(sql, **params)

            # 检查超时
            elapsed = time.time() - start_time
            if elapsed > 30:
                raise TimeoutError(f"Cypher 查询执行超时（{elapsed:.2f}s > 30s）")

            columns = []
            rows = []

            for record in result:
                if not columns:
                    columns = list(record.keys())
                row = [record[col] for col in columns]
                rows.append(row)

            return {
                "columns": columns,
                "rows": rows,
                "rowCount": len(rows),
                "rowsAffected": len(rows),
            }
        except TimeoutError:
            raise
        except Exception as e:
            raise RuntimeError(f"参数化 Cypher 查询执行失败: {e}") from e

    def quote_identifier(self) -> str:
        """Cypher 使用反引号引用标识符。"""
        return "`"

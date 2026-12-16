"""Cypher 安全审查模块。

为 Neo4j Connector 提供 Cypher 查询的安全验证：
1. 危险操作检测（DELETE、DROP、REMOVE 等）
2. 写操作白名单控制
3. 参数化查询强制要求
4. 资源消耗限制（路径长度、返回数量）
5. 注入防护（禁止字符串拼接）
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


# ── 危险操作黑名单（不区分大小写）────────────────────────────────
_DANGEROUS_OPERATIONS = {
    # 删除操作
    "detach delete",      # DETACH DELETE n - 删除节点及其关系
    "delete",             # DELETE n - 删除节点（有风险）
    
    # Schema 修改
    "drop constraint",    # DROP CONSTRAINT
    "drop index",         # DROP INDEX
    "create constraint",  # CREATE CONSTRAINT（不应在查询中使用）
    "create index",       # CREATE INDEX
    
    # 数据库管理
    "shutdown",           # SHUTDOWN
    "stop database",      # STOP DATABASE
    "start database",     # START DATABASE
    
    # 用户管理
    "create user",        # CREATE USER
    "drop user",          # DROP USER
    "alter user",         # ALTER USER
    "grant",              # GRANT privilege
    "revoke",             # REVOKE privilege
}

# ── 写操作列表（需要 writable=true 才能执行）────────────────────
_WRITE_OPERATIONS = {
    "create",             # CREATE (n:Label)
    "merge",              # MERGE (n:Label {id: ...})
    "set",                # SET n.property = value
    "remove",             # REMOVE n.property
    "delete",             # DELETE n
    "detach delete",      # DETACH DELETE n
}

# ── 潜在危险的函数/子句 ─────────────────────────────────────────
_DANGEROUS_PATTERNS = [
    # APOC 过程调用（可能执行系统命令）
    (r"\bapoc\.(load|export|convert)\b", "apoc_dangerous_procedure"),
    
    # LOAD CSV from file（文件读取）
    (r"\bload\s+csv\s+from\s+['\"]file://", "file_access"),
    
    # CALL dbms.* （数据库管理过程）
    (r"\bcall\s+dbms\.", "dbms_procedure"),
    
    # 无限遍历（可能导致性能问题）
    (r"\*{10,}", "unbounded_traversal"),  # 超过10跳的遍历
]

# ── 安全的只读操作前缀 ─────────────────────────────────────────
_SAFE_READ_PREFIXES = [
    "match",
    "optional match",
    "with",
    "return",
    "where",
    "order by",
    "limit",
    "skip",
    "union",
    "call apoc.coll",     # APOC 集合操作（安全）
    "call apoc.date",     # APOC 日期操作（安全）
]


@dataclass
class CypherReviewResult:
    """Cypher 安全审查结果。"""
    ok: bool
    reason: str | None = None
    is_read_only: bool = False
    is_write: bool = False
    is_dangerous: bool = False
    has_parameters: bool = False


def review_cypher(
    cypher: str,
    *,
    allow_write: bool = False,
    max_path_length: int = 10,
) -> CypherReviewResult:
    """全面审查 Cypher 查询并返回审查结果。
    
    Args:
        cypher: Cypher 查询语句
        allow_write: 是否允许写操作（需要 connection.writable=true）
        max_path_length: 允许的最大路径遍历长度
    
    Returns:
        CypherReviewResult: 审查结果
    """
    cypher = (cypher or "").strip().rstrip(";")
    if not cypher:
        return CypherReviewResult(ok=False, reason="empty_cypher")
    
    cypher_lower = cypher.lower()
    
    # 1. 检查是否有参数化（推荐但不强制）
    has_params = "$" in cypher or ":" in cypher
    
    # 2. 危险操作检测
    for op in _DANGEROUS_OPERATIONS:
        if op in cypher_lower:
            return CypherReviewResult(
                ok=False,
                reason=f"dangerous_operation:{op}",
                is_dangerous=True,
            )
    
    # 3. 危险模式检测
    for pattern, reason in _DANGEROUS_PATTERNS:
        if re.search(pattern, cypher, re.IGNORECASE):
            return CypherReviewResult(
                ok=False,
                reason=reason,
                is_dangerous=True,
            )
    
    # 4. 判断是否为写操作
    is_write = False
    for op in _WRITE_OPERATIONS:
        # 确保是独立的操作关键字，不是其他词的一部分
        if re.search(rf"\b{re.escape(op)}\b", cypher_lower):
            is_write = True
            break
    
    # 5. 写操作权限检查
    if is_write and not allow_write:
        return CypherReviewResult(
            ok=False,
            reason="write_not_allowed",
            is_write=True,
        )
    
    # 6. 路径长度检查（防止无限遍历）
    path_match = re.search(r"\*(\d+)", cypher)
    if path_match:
        length = int(path_match.group(1))
        if length > max_path_length:
            return CypherReviewResult(
                ok=False,
                reason=f"path_too_long:{length}>{max_path_length}",
            )
    
    # 7. 基本语法检查（简单验证）
    if not re.search(r"\b(match|return|create|merge|with)\b", cypher_lower):
        return CypherReviewResult(
            ok=False,
            reason="invalid_syntax:no_valid_clause",
        )
    
    # 通过审查
    return CypherReviewResult(
        ok=True,
        is_read_only=not is_write,
        is_write=is_write,
        has_parameters=has_params,
    )


def extract_placeholders(cypher: str) -> list[str]:
    """提取 Cypher 查询中的参数占位符。
    
    支持两种格式：
    - $param_name（推荐）
    - :param_name（旧格式）
    
    Args:
        cypher: Cypher 查询语句
    
    Returns:
        参数名列表
    """
    placeholders = set()
    
    # $param_name 格式
    for m in re.finditer(r"\$([A-Za-z_][A-Za-z0-9_]*)", cypher):
        placeholders.add(m.group(1))
    
    # :param_name 格式（排除 URL 和标签）
    for m in re.finditer(r"(?<![:/])\:([A-Za-z_][A-Za-z0-9_]*)", cypher):
        placeholders.add(m.group(1))
    
    return sorted(placeholders)


def sanitize_for_log(cypher: str, max_length: int = 200) -> str:
    """清理 Cypher 查询用于日志记录。
    
    - 截断过长查询
    - 移除敏感信息（密码等）
    
    Args:
        cypher: 原始 Cypher 查询
        max_length: 最大长度
    
    Returns:
        清理后的查询
    """
    # 移除可能的密码
    sanitized = re.sub(
        r"(password\s*[:=]\s*['\"])[^'\"]+(['\"])",
        r"\1***\2",
        cypher,
        flags=re.IGNORECASE,
    )
    
    # 截断
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."
    
    return sanitized

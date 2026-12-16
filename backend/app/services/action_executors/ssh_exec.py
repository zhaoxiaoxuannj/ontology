"""SSH 命令执行器 - 在远程服务器上执行 Shell 命令。

通过 SSH 连接远程服务器，执行校验脚本、环境检查等运维操作。
"""
import paramiko
import time
from string import Template
from .base import BaseActionExecutor, ExecutionResult


class SshExecExecutor(BaseActionExecutor):
    """SSH 命令执行器。"""

    async def execute(self, type_config: dict, params: dict, dry_run: bool = False) -> ExecutionResult:
        """执行 SSH 命令。
        
        Args:
            type_config: {
                "connection_id": "SSH 连接 ID",
                "command": "Shell 命令模板，支持 $param 占位符",
                "timeout_seconds": 超时秒数（默认 30）,
                "working_dir": "工作目录（可选）"
            }
            params: 运行时参数，用于替换命令中的占位符
            dry_run: 是否仅模拟执行
            
        Returns:
            ExecutionResult
        """
        connection_id = type_config.get("connection_id")
        command_template = type_config.get("command", "")
        timeout_seconds = float(type_config.get("timeout_seconds", 30))
        working_dir = type_config.get("working_dir")

        if not connection_id:
            return ExecutionResult(success=False, message="未指定 SSH 连接 ID", output={})

        if not command_template:
            return ExecutionResult(success=False, message="未指定要执行的命令", output={})

        # 替换命令中的占位符（支持 $param 和 ${param}）
        try:
            command = Template(command_template).substitute(params)
        except KeyError as e:
            return ExecutionResult(
                success=False,
                message=f"命令模板参数缺失: {e}",
                output={"template": command_template, "missing_param": str(e)}
            )

        # Dry run 模式
        if dry_run:
            return ExecutionResult(
                success=True,
                message=f"[Dry Run] Would execute on SSH connection {connection_id}: {command}",
                output={
                    "connection_id": connection_id,
                    "command": command,
                    "timeout_seconds": timeout_seconds,
                    "working_dir": working_dir
                }
            )

        # 实际执行
        try:
            from app.database import SessionLocal
            from app.models.connection import Connection
            
            db = self.db or SessionLocal()
            try:
                # 获取连接配置
                connection = db.query(Connection).filter(Connection.id == connection_id).first()
                if not connection:
                    return ExecutionResult(
                        success=False,
                        message=f"SSH 连接不存在: {connection_id}",
                        output={}
                    )
                
                if connection.type != "ssh":
                    return ExecutionResult(
                        success=False,
                        message=f"连接类型不是 SSH: {connection.type}",
                        output={}
                    )
                
                if not connection.enabled:
                    return ExecutionResult(
                        success=False,
                        message="SSH 连接已禁用",
                        output={}
                    )

                # 构建 SSH 客户端
                ssh_client = paramiko.SSHClient()
                ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                
                conn_params = connection.params or {}
                credential = connection.credential or {}
                
                host = conn_params.get("host")
                port = int(conn_params.get("port", 22))
                username = conn_params.get("username")
                
                if not host or not username:
                    return ExecutionResult(
                        success=False,
                        message="SSH 连接配置不完整（缺少 host 或 username）",
                        output={}
                    )

                # 认证方式：私钥优先，其次密码
                password = credential.get("password")
                private_key = credential.get("private_key")
                
                connect_kwargs = {
                    "hostname": host,
                    "port": port,
                    "username": username,
                    "timeout": min(timeout_seconds, 10),  # 连接超时不超过总超时
                }
                
                if private_key:
                    # 使用私钥认证
                    key_file = None
                    try:
                        # 私钥可能是文件路径或内容
                        if private_key.startswith("/"):
                            # 文件路径
                            key_file = paramiko.RSAKey.from_private_key_file(private_key)
                        else:
                            # 私钥内容
                            import io
                            key_file = paramiko.RSAKey.from_private_key(io.StringIO(private_key))
                        
                        connect_kwargs["pkey"] = key_file
                    except Exception as e:
                        return ExecutionResult(
                            success=False,
                            message=f"私钥加载失败: {e}",
                            output={}
                        )
                elif password:
                    connect_kwargs["password"] = password
                else:
                    return ExecutionResult(
                        success=False,
                        message="SSH 连接缺少认证信息（password 或 private_key）",
                        output={}
                    )

                # 连接并执行命令
                ssh_client.connect(**connect_kwargs)
                
                # 如果指定了工作目录，先 cd
                if working_dir:
                    command = f"cd {working_dir} && {command}"
                
                # 执行命令
                stdin, stdout, stderr = ssh_client.exec_command(
                    command,
                    timeout=timeout_seconds
                )
                
                # 读取输出
                exit_code = stdout.channel.recv_exit_status()
                stdout_text = stdout.read().decode("utf-8", errors="replace").strip()
                stderr_text = stderr.read().decode("utf-8", errors="replace").strip()
                
                ssh_client.close()
                
                # 判断成功与否
                success = (exit_code == 0)
                
                if success:
                    message = f"命令执行成功 (exit code: {exit_code})"
                else:
                    message = f"命令执行失败 (exit code: {exit_code})"
                
                return ExecutionResult(
                    success=success,
                    message=message,
                    output={
                        "exit_code": exit_code,
                        "stdout": stdout_text,
                        "stderr": stderr_text,
                        "command": command,
                        "connection_id": connection_id,
                        "duration_seconds": timeout_seconds
                    }
                )
                
            finally:
                if self.db is None:
                    db.close()
                    
        except paramiko.AuthenticationException:
            return ExecutionResult(
                success=False,
                message="SSH 认证失败，请检查用户名/密码/私钥",
                output={"error_type": "authentication_failed"}
            )
        except paramiko.SSHException as e:
            return ExecutionResult(
                success=False,
                message=f"SSH 连接错误: {e}",
                output={"error_type": "ssh_error", "error": str(e)}
            )
        except TimeoutError:
            return ExecutionResult(
                success=False,
                message=f"SSH 命令执行超时（{timeout_seconds}秒）",
                output={"error_type": "timeout", "timeout_seconds": timeout_seconds}
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                message=f"SSH 执行异常: {e}",
                output={"error_type": "unknown", "error": str(e)}
            )

    @classmethod
    def get_config_schema(cls) -> dict:
        """返回配置 Schema，用于前端表单生成。"""
        return {
            "connection_id": {
                "type": "string",
                "required": True,
                "description": "SSH 连接 ID（需在数据接入中预先配置）"
            },
            "command": {
                "type": "string",
                "required": True,
                "description": "Shell 命令模板，支持 $param 占位符（如：df -h $mount_point）"
            },
            "timeout_seconds": {
                "type": "number",
                "required": False,
                "default": 30,
                "description": "命令执行超时秒数（5~300，默认 30）"
            },
            "working_dir": {
                "type": "string",
                "required": False,
                "description": "工作目录（可选，执行前会 cd 到此目录）"
            }
        }

    @classmethod
    def get_label(cls) -> str:
        return "SSH 执行命令"

    @classmethod
    def get_description(cls) -> str:
        return "通过 SSH 在远程服务器上执行 Shell 命令（适用于前置校验、环境检查等场景）"

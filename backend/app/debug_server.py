"""调试启动脚本 - 用于在 IDE 中直接运行和调试"""
import sys
import os
from pathlib import Path

# 🔑 关键：先加载 .env 文件，再导入其他模块
backend_dir = Path(__file__).resolve().parent
project_root = backend_dir.parent  # ontology-master 目录
env_file = project_root / ".env"

# 加载环境变量
if env_file.exists():
    print(f"📄 加载环境变量: {env_file}")
    from dotenv import load_dotenv
    load_dotenv(env_file)
else:
    print(f"⚠️  警告: .env 文件不存在: {env_file}")

# 添加 backend 目录到 Python 路径
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

print(f"📂 工作目录: {backend_dir}")
print(f"📊 数据库路径: {os.getenv('DATABASE_URL', '未设置')}")

import uvicorn
from app.main import app

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 Ontology Master - 调试模式")
    print("=" * 70)
    print(f"📍 服务地址: http://127.0.0.1:8001")
    print(f"📚 API 文档: http://127.0.0.1:8001/docs")
    print(f"🔧 调试模式: ✓ 已启用")
    print(f"🔄 热重载: ✗ 已禁用（调试时需要）")
    print("=" * 70)
    print()
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8001,
        reload=False,  # 调试时关闭热重载，避免断点失效
        log_level="debug",
        access_log=True
    )
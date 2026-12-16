"""
生成 JWT Token 用于测试
用法: python app/tokengenerate.py
"""
import sys
from pathlib import Path

# 确保项目根目录在 Python 路径中
backend_dir = Path(__file__).resolve().parent
project_root = backend_dir.parent
sys.path.insert(0, str(project_root))

# 先加载环境变量（必须在导入其他模块之前）
env_file = project_root / ".env"
if env_file.exists():
    print(f"📄 加载环境变量: {env_file}")
    try:
        from dotenv import load_dotenv
        load_dotenv(env_file)
    except ImportError:
        print("⚠️  警告: python-dotenv 未安装，尝试使用系统环境变量")
        print("   安装命令: pip install python-dotenv")
else:
    print(f"⚠️  警告: .env 文件不存在于 {env_file}")

# 现在才导入需要环境变量的模块
from app.core.security import create_access_token

if __name__ == '__main__':
    try:
        # 生成 token
        token = create_access_token("7e27252b-0c3c-4551-a474-25ce0cf135a1", expire_minutes=60*24)
        
        # 打印结果
        print("\n" + "="*80)
        print("✅ JWT Token 生成成功")
        print("="*80)
        print(f"Token:\n{token}\n")
        print("="*80)
        print(f"用户: admin")
        print(f"有效期: 24 小时")
        print("="*80 + "\n")
        
    except Exception as e:
        print(f"\n❌ Token 生成失败: {type(e).__name__}: {e}")
        print("\n可能的原因:")
        print("1. SECRET_KEY 未在 .env 文件中配置")
        print("2. 数据库连接失败")
        print("3. 其他配置错误")
        import traceback
        traceback.print_exc()
        sys.exit(1)
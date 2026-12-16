#!/usr/bin/env python3
"""
从客户语义描述生成本体

功能：
1. 接收客户的自然语言描述（业务场景、需求文档等）
2. 使用 LLM 提取本体概念、属性、关系
3. 校验并导出生成本体文件（TTL/OWL 格式）
4. 可选：导入到 Neo4j 图数据库

使用方法：
    # 方式1：直接传入文本描述
    python generate_ontology_from_semantics.py --text "我们的系统需要管理产品、订单、客户..."
    
    # 方式2：从文件读取描述
    python generate_ontology_from_semantics.py --file customer_requirements.txt
    
    # 方式3：交互式输入
    python generate_ontology_from_semantics.py --interactive
    
    # 指定输出格式和路径
    python generate_ontology_from_semantics.py --text "..." --output my_ontology.ttl --format turtle
    
    # 同时导入到 Neo4j
    python generate_ontology_from_semantics.py --text "..." --import-neo4j
"""

import argparse
import json
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
backend_dir = Path(__file__).resolve().parent
project_root = backend_dir.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(backend_dir))

try:
    from dotenv import load_dotenv
except ImportError:
    print("⚠️  警告: python-dotenv 未安装，将尝试从环境变量读取配置")
    load_dotenv = None

try:
    from semantica.ingest import FileIngestor
    from semantica.parse import DocumentParser
    from semantica.ontology import LLMOntologyGenerator, OntologyValidator
    from semantica.export import export_owl
    from semantica.visualization import OntologyVisualizer
except ImportError as e:
    print(f"❌ 错误: semantica 库未安装或导入失败: {e}")
    print("   安装命令: pip install semantica")
    sys.exit(1)


def load_env_config():
    """加载环境变量配置"""
    if load_dotenv:
        env_file = project_root / ".env"
        if env_file.exists():
            load_dotenv(env_file)
            print(f"📄 已加载环境变量: {env_file}")
        else:
            print(f"⚠️  警告: .env 文件不存在: {env_file}")
    
    config = {
        "llm_base_url": os.getenv("LLM_BASE_URL"),
        "llm_api_key": os.getenv("LLM_API_KEY"),
        "llm_model": os.getenv("LLM_MODEL", "gpt-4"),
        "output_format": os.getenv("ONTOLOGY_FORMAT", "turtle"),
        "neo4j_uri": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        "neo4j_user": os.getenv("NEO4J_USER", "neo4j"),
        "neo4j_password": os.getenv("NEO4J_PASSWORD"),
    }
    
    return config


def build_domain_prompt(domain_context: str = "") -> str:
    """构建领域提示词"""
    base_prompt = """
你是资深本体工程师，擅长从自然语言描述中提取结构化本体。

## 任务
从客户提供的业务描述中，提取并构建一个完整的领域本体。

## 输出要求
请生成包含以下内容的本体结构：

### 1. 类（Classes）
- 识别核心业务实体（如：产品、用户、订单等）
- 建立合理的继承层次（子类/父类关系）
- 标注不相交类（互斥概念）
- 每个类提供中文名称、英文名称、描述

### 2. 对象属性（Object Properties）
- 定义类之间的关系（如：hasProduct, belongsTo）
- 明确定义域（domain）和值域（range）
- 区分功能性属性和非功能性属性

### 3. 数据属性（Data Properties）
- 实体的具体属性（如：name, price, createDate）
- 指定数据类型（string, number, boolean, date）
- 标注是否必填、是否有默认值

## 约束规则
1. **去冗余**：合并同义词，避免重复概念
2. **聚焦业务**：只保留与业务相关的概念，排除技术实现细节
3. **命名规范**：
   - 类名使用 PascalCase（如：CustomerOrder）
   - 属性名使用 snake_case（如：order_date）
   - 中文名简洁明了（≤10字）
4. **完整性**：确保关键业务实体都有必要的属性
5. **可扩展性**：预留扩展点，便于后续迭代

## 输出格式
返回 JSON 格式的本体定义：
```json
{
  "classes": [
    {
      "name": "ClassName",
      "name_cn": "中文名称",
      "description": "类的描述",
      "parent": "ParentClass",  // 可选，父类
      "disjoint_with": ["OtherClass"]  // 可选，不相交类
    }
  ],
  "properties": [
    {
      "name": "property_name",
      "name_cn": "中文名称",
      "type": "object_property" | "data_property",
      "domain": "SourceClass",
      "range": "TargetClass" | "string" | "number" | "boolean" | "date",
      "required": true | false,
      "description": "属性描述"
    }
  ]
}
```
"""
    
    if domain_context:
        base_prompt += f"\n\n## 领域背景\n{domain_context}\n"
    
    return base_prompt


def read_input_text(args) -> str:
    """读取输入文本"""
    if args.text:
        return args.text
    
    if args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"📄 已从文件读取: {file_path}")
        return content
    
    if args.interactive:
        print("=" * 80)
        print("请输入客户业务描述（支持多行，输入 END 结束）：")
        print("=" * 80)
        lines = []
        while True:
            try:
                line = input()
                if line.strip().upper() == "END":
                    break
                lines.append(line)
            except EOFError:
                break
        
        text = "\n".join(lines)
        if not text.strip():
            raise ValueError("输入为空，请提供业务描述")
        return text
    
    raise ValueError("请提供 --text、--file 或 --interactive 参数")


def initialize_llm_generator(config: dict):
    """初始化 LLM 本体生成器"""
    print("\n[1] 初始化 LLM 生成器")
    print(f"   Provider: openai")
    print(f"   Model: {config['llm_model']}")
    print(f"   Base URL: {config['llm_base_url'] or '默认'}")
    print(f"   API Key: {'*' * len(config['llm_api_key']) if config['llm_api_key'] else '未设置'}")
    
    if not config['llm_api_key']:
        print("❌ 错误: LLM_API_KEY 未设置")
        print("   请在 .env 文件中设置 LLM_API_KEY，或设置环境变量")
        sys.exit(1)
    
    generator = LLMOntologyGenerator(
        provider="openai",
        model=config['llm_model'],
    )
    
    # 重新配置 provider
    generator.set_provider(
        provider="openai",
        model=config['llm_model'],
        base_url=config['llm_base_url'],
        api_key=config['llm_api_key'],
    )
    
    if not generator.provider:
        raise RuntimeError("❌ LLM Provider 初始化失败")
    
    print("✅ LLM Provider 初始化成功\n")
    return generator


def generate_ontology(generator, text: str, domain_context: str = "", max_retries: int = 3):
    """生成本体"""
    print("[2] 开始生成本体")
    
    prompt = build_domain_prompt(domain_context)
    
    for attempt in range(max_retries):
        try:
            print(f"   尝试第 {attempt + 1}/{max_retries} 次...")
            ontology = generator.generate_ontology_from_text(
                text,
                extra_instructions=prompt,
                max_retries=1  # 内部重试次数
            )
            
            # 验证返回格式
            if isinstance(ontology, dict) and 'classes' in ontology:
                print(f"   ✅ 本体生成成功")
                print(f"      - 类数量: {len(ontology.get('classes', []))}")
                print(f"      - 属性数量: {len(ontology.get('properties', []))}")
                return ontology
            else:
                print(f"   ⚠️  返回格式异常，重试...")
                
        except Exception as e:
            error_msg = str(e)
            print(f"   ❌ 生成失败: {error_msg}")
            
            if attempt < max_retries - 1:
                print(f"   准备重试...\n")
            else:
                raise RuntimeError(f"本体生成失败，已重试 {max_retries} 次: {e}")
    
    raise RuntimeError("本体生成失败")


def validate_ontology(ontology: dict):
    """校验本体"""
    print("\n[3] 本体校验")
    
    validator = OntologyValidator()
    validation_result = validator.validate(ontology)
    
    if not validation_result.valid:
        print("⚠️  本体校验发现问题：")
        for err in validation_result.errors:
            print(f"   - {err}")
        print("\n💡 建议：虽然有问题，但仍可导出，建议在 Protégé 中人工修正")
        return False
    else:
        print("✅ 本体校验通过")
        return True


def export_ontology_file(ontology: dict, output_path: str, format: str = "turtle"):
    """导出生本体文件"""
    print(f"\n[4] 导出生本体文件")
    print(f"   路径: {output_path}")
    print(f"   格式: {format}")
    
    try:
        export_owl(ontology, output_path, format=format)
        print(f"✅ 本体文件已导出: {output_path}")
        
        # 显示文件大小
        file_size = Path(output_path).stat().st_size
        print(f"   文件大小: {file_size:,} bytes")
        
        return True
    except Exception as e:
        print(f"❌ 导出失败: {e}")
        return False


def visualize_ontology(ontology: dict, output: str = "interactive"):
    """可视化本体结构"""
    print("\n[5] 生成本体可视化")
    
    try:
        visualizer = OntologyVisualizer()
        result = visualizer.visualize_structure(ontology, output=output)
        
        if hasattr(result, 'show'):
            result.show()
        
        print("✅ 可视化完成")
        return True
    except Exception as e:
        print(f"⚠️  可视化失败: {e}")
        return False


def import_to_neo4j(ttl_file: str, config: dict):
    """导入本体到 Neo4j"""
    print("\n[6] 导入本体到 Neo4j")
    
    if not config['neo4j_password']:
        print("⚠️  警告: NEO4J_PASSWORD 未设置，跳过导入")
        return False
    
    try:
        from neo4j import GraphDatabase
        
        driver = GraphDatabase.driver(
            config['neo4j_uri'],
            auth=(config['neo4j_user'], config['neo4j_password'])
        )
        
        # 测试连接
        driver.verify_connectivity()
        print(f"   ✅ 连接到 Neo4j: {config['neo4j_uri']}")
        
        # 读取 TTL 文件
        with open(ttl_file, 'r', encoding='utf-8') as f:
            ttl_content = f.read()
        
        # 使用 APOC 或自定义 Cypher 导入
        # 这里简化处理，实际项目中可能需要更复杂的解析逻辑
        print("   💡 提示: 建议使用 semantica/import_to_neo4j.py 进行完整导入")
        print(f"   命令: python semantica/import_to_neo4j.py --file {ttl_file}")
        
        driver.close()
        return True
        
    except ImportError:
        print("⚠️  警告: neo4j 模块未安装，跳过导入")
        print("   安装命令: pip install neo4j")
        return False
    except Exception as e:
        print(f"❌ Neo4j 导入失败: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="从客户语义描述生成本体",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 直接传入文本
  python generate_ontology_from_semantics.py --text "我们的产品管理系统需要..."
  
  # 从文件读取
  python generate_ontology_from_semantics.py --file requirements.txt
  
  # 交互式输入
  python generate_ontology_from_semantics.py --interactive
  
  # 指定输出路径和格式
  python generate_ontology_from_semantics.py --text "..." --output ontology.ttl --format turtle
  
  # 同时可视化
  python generate_ontology_from_semantics.py --text "..." --visualize
  
  # 导入到 Neo4j
  python generate_ontology_from_semantics.py --text "..." --import-neo4j
        """
    )
    
    # 输入参数
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--text", type=str, help="客户业务描述文本")
    input_group.add_argument("--file", type=str, help="包含业务描述的文件路径")
    input_group.add_argument("--interactive", action="store_true", help="交互式输入模式")
    
    # 输出参数
    parser.add_argument("--output", type=str, default="customer_ontology.ttl",
                       help="输出文件路径（默认: customer_ontology.ttl）")
    parser.add_argument("--format", type=str, choices=["turtle", "owl-xml", "rdf-xml"],
                       default="turtle", help="输出格式（默认: turtle）")
    
    # 可选功能
    parser.add_argument("--visualize", action="store_true", help="生成本体可视化")
    parser.add_argument("--import-neo4j", action="store_true", help="导入到 Neo4j")
    parser.add_argument("--domain-context", type=str, default="",
                       help="领域背景知识（可选，用于提升生成质量）")
    parser.add_argument("--max-retries", type=int, default=3,
                       help="最大重试次数（默认: 3）")
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("🎯 从客户语义生成本体")
    print("=" * 80)
    
    try:
        # 1. 加载配置
        config = load_env_config()
        
        # 2. 读取输入文本
        text = read_input_text(args)
        print(f"\n📝 输入文本长度: {len(text)} 字符")
        
        # 3. 初始化 LLM 生成器
        generator = initialize_llm_generator(config)
        
        # 4. 生成本体
        ontology = generate_ontology(
            generator, 
            text, 
            domain_context=args.domain_context,
            max_retries=args.max_retries
        )
        
        # 5. 校验本体
        is_valid = validate_ontology(ontology)
        
        # 6. 导出生本体文件
        success = export_ontology_file(ontology, args.output, args.format)
        
        if not success:
            print("\n❌ 本体导出失败")
            sys.exit(1)
        
        # 7. 可视化（可选）
        if args.visualize:
            visualize_ontology(ontology)
        
        # 8. 导入到 Neo4j（可选）
        if args.import_neo4j:
            import_to_neo4j(args.output, config)
        
        # 9. 总结
        print("\n" + "=" * 80)
        print("✅ 本体检索完成！")
        print("=" * 80)
        print(f"📁 本体文件: {args.output}")
        print(f"📊 统计信息:")
        print(f"   - 类数量: {len(ontology.get('classes', []))}")
        print(f"   - 属性数量: {len(ontology.get('properties', []))}")
        print(f"   - 校验结果: {'通过' if is_valid else '存在问题（建议人工审查）'}")
        print("\n💡 后续步骤:")
        print("   1. 使用 Protégé 打开 TTL 文件进行人工审查和修正")
        print("   2. 补充基数约束、不相交类声明")
        print("   3. 如需导入 Neo4j，运行: python semantica/import_to_neo4j.py --file", args.output)
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 执行失败: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

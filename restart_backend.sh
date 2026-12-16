#!/bin/bash
# 重启 Ontology 后端服务

echo "=========================================="
echo "重启 Ontology 后端服务"
echo "=========================================="

# 1. 查找并停止现有的后端进程
echo ""
echo "📋 查找运行中的后端进程..."
PIDS=$(ps aux | grep -E "(python.*main|uvicorn)" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "   ⚠️  未找到运行中的后端进程"
else
    echo "   找到进程: $PIDS"
    echo "   正在停止..."
    for PID in $PIDS; do
        kill $PID 2>/dev/null
    done
    sleep 2
    echo "   ✅ 已停止旧进程"
fi

# 2. 启动新的后端服务
echo ""
echo "🚀 启动新的后端服务..."
cd /Users/zhaoxiaoxuan/Downloads/github_code/ontology/backend

# 使用项目根目录的 start.sh 脚本
cd ..
bash start.sh &

# 3. 等待服务启动
echo ""
echo "⏳ 等待服务启动（最多30秒）..."
for i in {1..30}; do
    if curl -s http://localhost:8001/health > /dev/null 2>&1; then
        echo "   ✅ 后端服务已启动！"
        echo ""
        echo "=========================================="
        echo "✅ 重启完成！"
        echo "=========================================="
        echo ""
        echo "现在请："
        echo "1. 刷新浏览器页面（Ctrl+Shift+R 强制刷新）"
        echo "2. 重新进入'本体构建' → 'Step 3: 数据映射'"
        echo "3. 选择本体对象，查看 Neo4j 资产的映射字段下拉框"
        echo ""
        exit 0
    fi
    echo -n "."
    sleep 1
done

echo ""
echo "❌ 服务启动超时，请检查日志："
echo "   tail -f /tmp/ontology-backend.log"
exit 1

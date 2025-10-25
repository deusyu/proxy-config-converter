#!/bin/bash

# Proxy Config Converter - 快速运行脚本
# 用法: ./run.sh "Dler Cloud.yaml"

echo "🚀 Proxy Config Converter - 快速启动"
echo "======================================"
echo ""

# 检查是否提供了文件名参数
if [ $# -eq 0 ]; then
    echo "❌ 错误: 请提供订阅文件名"
    echo ""
    echo "用法:"
    echo "  ./run.sh \"Dler Cloud.yaml\""
    echo "  ./run.sh \"Dler Cloud.conf\""
    exit 1
fi

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# 运行转换器
echo "🔄 开始转换..."
python converter.py "$1"

echo ""
echo "✅ 完成！"

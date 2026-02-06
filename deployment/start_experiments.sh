#!/bin/bash
set -e

echo "=========================================="
echo "Text Chunking Validator - A100 Experiments"
echo "=========================================="

# 等待GPU可用
echo "Waiting for GPU..."
while ! nvidia-smi; do
    sleep 1
done
echo "GPU detected!"

# 检查API密钥
if [ ! -f "/run/secrets/dashscope_api_key" ]; then
    echo "Error: DashScope API key secret not found!"
    exit 1
fi

# 导出API密钥
export DASHSCOPE_API_KEY=$(cat /run/secrets/dashscope_api_key)

# 运行渐进式搜索实验
echo "Starting smoke test experiments..."
python experiments/smoke_test.py \
    --config config/smoke_test_config.yaml \
    --output results/smoke_test \
    --mlflow-uri /app/mlflow_runs \
    --track

echo "Smoke test completed!"
echo "View results at: http://localhost:5000"
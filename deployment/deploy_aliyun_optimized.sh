#!/bin/bash
set -e

# 阿里云专用部署脚本
# 针对私网环境优化

echo "=========================================="
echo "SLIT-RAG 阿里云部署脚本"
echo "=========================================="

# 检查参数
if [ $# -lt 1 ]; then
    echo "用法: $0 <ECS_HOST> [ECS_USER]"
    echo "示例: $0 172.30.54.126 root"
    echo "ECS_HOST: 阿里云ECS实例IP"
    echo "ECS_USER: 登录用户（默认root）"
    exit 1
fi

ECS_HOST="$1"
ECS_USER="${2:-root}"
PROJECT_DIR="/opt/chunking-validator"

echo "部署目标: $ECS_USER@$ECS_HOST"
echo "项目目录: $PROJECT_DIR"

# 检查本地配置文件
echo "检查本地配置..."

if [ ! -f "deployment/secrets/dashscope_api_key.txt" ]; then
    echo "❌ 错误: 找不到API密钥文件"
    echo "请先运行: echo 'sk-your-api-key' > deployment/secrets/dashscope_api_key.txt"
    exit 1
fi

API_KEY=$(cat deployment/secrets/dashscope_api_key.txt)
if [ "$API_KEY" = "sk-your-dashscope-api-key-here" ]; then
    echo "❌ 错误: 请在 deployment/secrets/dashscope_api_key.txt 中设置实际的API密钥"
    exit 1
fi

echo "✅ API密钥检查通过"

# 检查Docker环境
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: Docker未安装"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误: Docker Compose未安装"
    exit 1
fi

echo "✅ Docker环境检查通过"

# 创建远程目录结构
echo "创建远程目录结构..."
ssh "$ECS_USER@$ECS_HOST" << EOF
    # 创建项目目录
    mkdir -p $PROJECT_DIR
    cd $PROJECT_DIR
    
    # 创建子目录
    mkdir -p deployment/secrets
    mkdir -p src/embeddings
    mkdir -p src/optimizers
    mkdir -p src/utils
    mkdir -p experiments
    mkdir -p config
    mkdir -p data
    mkdir -p results
    mkdir -p datasets
    mkdir -p mlflow_runs
    mkdir -p mlflow_artifacts
    
    echo "✅ 远程目录结构创建完成"
EOF

# 同步配置文件（不包含敏感信息）
echo "同步项目文件..."
rsync -avz --progress \
    --exclude='secrets/*' \
    --exclude='.git/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='datasets/' \
    --exclude='results/' \
    --exclude='mlflow_runs/' \
    --exclude='mlflow_artifacts/' \
    ./ "$ECS_USER@$ECS_HOST:$PROJECT_DIR/"

# 同步API密钥（安全方式）
echo "安全同步API密钥..."
scp deployment/secrets/dashscope_api_key.txt "$ECS_USER@$ECS_HOST:$PROJECT_DIR/deployment/secrets/"

# 设置权限
echo "设置文件权限..."
ssh "$ECS_USER@$ECS_HOST" << EOF
    cd $PROJECT_DIR
    
    # 设置脚本权限
    chmod +x deployment/deploy_aliyun.sh
    
    # 设置密钥文件权限（仅owner可读）
    chmod 600 deployment/secrets/dashscope_api_key.txt
    
    # 设置目录权限
    chmod 755 deployment src experiments config
    chmod 644 deployment/*.yml
    chmod 644 config/*.yaml
    
    echo "✅ 权限设置完成"
EOF

# 在远程服务器上部署
echo "开始远程部署..."
ssh "$ECS_USER@$ECS_HOST" << EOF
    cd $PROJECT_DIR
    
    # 检查GPU环境
    echo "检查GPU环境..."
    if command -v nvidia-smi &> /dev/null; then
        nvidia-smi
        GPU_INFO=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader)
        echo "GPU信息: $GPU_INFO"
    else
        echo "⚠️ 警告: nvidia-smi不可用，请检查CUDA安装"
    fi
    
    # 构建Docker镜像
    echo "构建Docker镜像..."
    docker-compose -f deployment/docker-compose.aliyun.yml build --no-cache
    
    # 启动数据下载服务（如果需要）
    if [ ! -d "datasets/scifact" ]; then
        echo "下载BEIR数据集..."
        docker-compose -f deployment/docker-compose.aliyun.yml run --rm data-downloader
    fi
    
    # 启动MLflow服务
    echo "启动MLflow服务..."
    docker-compose -f deployment/docker-compose.aliyun.yml up -d mlflow
    
    # 等待MLflow启动
    sleep 10
    
    # 检查服务状态
    echo "检查服务状态..."
    docker-compose -f deployment/docker-compose.aliyun.yml ps
    
    # 显示访问地址
    PUBLIC_IP=$(curl -s ifconfig.me)
    echo "✅ 部署完成!"
    echo "MLflow UI: http://$PUBLIC_IP:5000"
    echo "SSH: ssh $ECS_USER@$ECS_HOST"
    echo "项目目录: cd $PROJECT_DIR"
    
    echo ""
    echo "下一步操作:"
    echo "1. ssh $ECS_USER@$ECS_HOST"
    echo "2. cd $PROJECT_DIR"
    echo "3. docker-compose -f deployment/docker-compose.aliyun.yml logs -f mlflow"
    echo "4. 运行烟雾测试: docker-compose -f deployment/docker-compose.aliyun.yml run experiments python experiments/smoke_test.py --track"
EOF

echo ""
echo "=========================================="
echo "部署完成! 🎉"
echo "=========================================="

echo "访问信息:"
echo "ECS实例: $ECS_USER@$ECS_HOST"
echo "MLflow UI: http://$ECS_HOST:5000 (或通过公网IP访问)"
echo ""
echo "常用命令:"
echo "# 查看日志"
echo "ssh $ECS_USER@$ECS_HOST 'cd $PROJECT_DIR && docker-compose -f deployment/docker-compose.aliyun.yml logs -f'"
echo ""
echo "# 运行实验"
echo "ssh $ECS_USER@$ECS_HOST 'cd $PROJECT_DIR && docker-compose -f deployment/docker-compose.aliyun.yml run experiments python experiments/smoke_test.py --track'"
echo ""
echo "# 进入容器"
echo "ssh $ECS_USER@$ECS_HOST 'cd $PROJECT_DIR && docker-compose -f deployment/docker-compose.aliyun.yml exec experiments bash'"
echo ""
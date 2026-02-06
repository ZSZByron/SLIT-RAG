#!/bin/bash
set -e

# 阿里云ECS配置
ECS_HOST="${1:-your-ecs-host}"
ECS_USER="${2:-root}"
PROJECT_DIR="/opt/chunking-validator"

echo "Deploying to Aliyun ECS: $ECS_HOST"

# 创建远程目录
ssh "$ECS_USER@$ECS_HOST" "mkdir -p $PROJECT_DIR/deployment/secrets"
ssh "$ECS_USER@$ECS_HOST" "mkdir -p $PROJECT_DIR/src/embeddings"
ssh "$ECS_USER@$ECS_HOST" "mkdir -p $PROJECT_DIR/src/optimizers"
ssh "$ECS_USER@$ECS_HOST" "mkdir -p $PROJECT_DIR/src/utils"
ssh "$ECS_USER@$ECS_HOST" "mkdir -p $PROJECT_DIR/experiments"
ssh "$ECS_USER@$ECS_HOST" "mkdir -p $PROJECT_DIR/results"

# 复制文件（排除secrets）
rsync -avz --exclude='secrets/*' \
    --exclude='.git/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='datasets/' \
    --exclude='results/' \
    ./ "$ECS_USER@$ECS_HOST:$PROJECT_DIR/"

# 在远程服务器上启动
ssh "$ECS_USER@$ECS_HOST" << EOF
    cd $PROJECT_DIR
    docker-compose -f deployment/docker-compose.yml pull
    docker-compose -f deployment/docker-compose.yml build
    docker-compose -f deployment/docker-compose.yml up -d
    echo "Deployment complete!"
    echo "Check logs: docker-compose -f deployment/docker-compose.yml logs -f"
    echo "MLflow UI: http://$(hostname -I | awk '{print $1}'):5000"
EOF

echo "Deployed successfully!"
echo "SSH to server: ssh $ECS_USER@$ECS_HOST"
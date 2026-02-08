#!/bin/bash

# =============================================================================
# Text Chunking Validator - 阿里云服务器自动部署脚本
# 适用于网络环境受限的阿里云服务器
# =============================================================================

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查是否为 root 用户
check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "请使用 root 权限运行此脚本"
        exit 1
    fi
}

# 检查 Docker 安装
check_docker() {
    log_info "检查 Docker 安装..."
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "docker-compose 未安装"
        exit 1
    fi
    
    log_success "Docker 和 docker-compose 已安装"
    docker --version
    docker-compose --version
}

# 显示当前环境信息
show_environment() {
    log_info "=== 环境信息 ==="
    echo "当前时间: $(date)"
    echo "系统信息: $(uname -a)"
    echo "当前目录: $(pwd)"
    echo "Docker 信息: $(docker --version)"
    echo ""
}

# 备份现有文件
backup_files() {
    log_info "备份现有文件..."
    
    # 备份 Docker 配置
    if [ -f /etc/docker/daemon.json ]; then
        cp /etc/docker/daemon.json /etc/docker/daemon.json.backup.$(date +%Y%m%d_%H%M%S)
        log_success "Docker 配置已备份"
    fi
    
    # 备份 Dockerfile
    if [ -f /opt/chunking-validator/deployment/Dockerfile ]; then
        cp /opt/chunking-validator/deployment/Dockerfile /opt/chunking-validator/deployment/Dockerfile.backup.$(date +%Y%m%d_%H%M%S)
        log_success "原 Dockerfile 已备份"
    fi
}

# 配置 Docker 镜像加速器
configure_docker() {
    log_info "配置 Docker 镜像加速器..."
    
    cat > /etc/docker/daemon.json << 'EOF'
{
  "registry-mirrors": [
    "https://ru7qnfjb.mirror.aliyuncs.com",
    "https://docker.m.daocloud.io",
    "https://dockerproxy.com",
    "https://docker.mirrors.ustc.edu.cn",
    "https://docker.nju.edu.cn"
  ],
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "100m",
    "max-file": "3"
  }
}
EOF
    
    log_success "Docker 镜像加速器已配置"
    
    # 重启 Docker 服务
    log_info "重启 Docker 服务..."
    systemctl daemon-reload
    systemctl restart docker
    
    # 验证配置
    log_info "验证 Docker 配置..."
    docker info | grep -A 10 "Registry Mirrors"
}

# 创建 Secret 文件
create_secrets() {
    log_info "创建 Secret 文件..."
    
    mkdir -p /opt/chunking-validator/deployment/secrets
    
    # 写入 API Key
    echo "sk-6551656db8e54b8a87b2e9727019f2a5-API" > /opt/chunking-validator/deployment/secrets/dashscope_api_key.txt
    
    # 设置安全权限
    chmod 600 /opt/chunking-validator/deployment/secrets/dashscope_api_key.txt
    
    log_success "Secret 文件已创建"
    ls -la /opt/chunking-validator/deployment/secrets/
}

# 创建新的 Dockerfile（不依赖 nvidia/cuda 镜像）
create_dockerfile() {
    log_info "创建新的 Dockerfile..."
    
    cat > /opt/chunking-validator/deployment/Dockerfile << 'DOCKERFILE_EOF'
FROM ubuntu:22.04

LABEL maintainer="ZSZByron <zszbyron@example.com>"
LABEL description="Text Chunking Validator - Built from Ubuntu with CUDA 11.8"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive \
    CUDA_VERSION=11.8.0

# 配置阿里云 Ubuntu 软件源（加速）
RUN sed -i 's|http://archive.ubuntu.com|http://mirrors.cloud.aliyuncs.com|g' /etc/apt/sources.list && \
    sed -i 's|http://security.ubuntu.com|http://mirrors.cloud.aliyuncs.com|g' /etc/apt/sources.list

# 安装基础依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    wget \
    gnupg \
    lsb-release \
    software-properties-common \
    python3.9 \
    python3-pip \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 添加 NVIDIA CUDA 官方 GPG key 和仓库
RUN wget -q https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-keyring_1.1-1_all.deb && \
    dpkg -i cuda-keyring_1.1-1_all.deb && \
    rm cuda-keyring_1.1-1_all.deb

# 更新并安装 CUDA Runtime 11.8
RUN apt-get update && apt-get install -y --no-install-recommends \
    cuda-runtime-11-8 \
    && rm -rf /var/lib/apt/lists/*

# 安装 cuDNN 8（尝试从仓库）
RUN apt-get update && apt-get install -y --no-install-recommends \
    libcudnn8 \
    libcudnn8-dev \
    && rm -rf /var/lib/apt/lists/* || \
    log_warning("cuDNN 安装失败，继续构建...")

# 设置 CUDA 环境变量
ENV PATH=/usr/local/cuda-11.8/bin:${PATH} \
    LD_LIBRARY_PATH=/usr/local/cuda-11.8/lib64:${LD_LIBRARY_PATH} \
    CUDA_HOME=/usr/local/cuda-11.8

# 验证 CUDA 安装
RUN nvcc --version || log_warning("nvcc 未找到，继续...")
RUN nvidia-smi || log_warning("nvidia-smi 未找到，继续...")

# 升级 pip 并配置清华源（加速 Python 包下载）
RUN pip3 install --upgrade pip && \
    pip3 config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 PyTorch with CUDA 11.8（使用国内镜像加速）
RUN pip3 install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 || \
    pip3 install --no-cache-dir torch torchvision torchaudio -f https://developer.download.nvidia.com/compute/redist/jp/v511/pytorch/

# 复制 requirements
COPY requirements.txt .

# 安装项目依赖
RUN pip3 install --no-cache-dir -r requirements.txt

# 安装阿里云SDK
RUN pip3 install dashscope

# 安装MLflow
RUN pip3 install --no-cache-dir "mlflow[extras]" tenacity

# 复制项目代码
COPY . /app
WORKDIR /app

# 创建必要的目录
RUN mkdir -p /app/data /app/results /app/mlflow_runs /app/mlflow_artifacts

# 预热：下载小数据集（可选）
RUN python -c "from beir import util; util.download_and_unzip('https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip', './datasets')" || log_warning("数据集下载失败，继续...")

# 暴露MLflow端口
EXPOSE 5000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# 默认命令
CMD ["python", "experiments/run_progressive.py"]
DOCKERFILE_EOF
    
    log_success "新 Dockerfile 已创建"
}

# 创建简化版 Dockerfile（备用方案）
create_simple_dockerfile() {
    log_info "创建简化版 Dockerfile（备用方案）..."
    
    cat > /opt/chunking-validator/deployment/Dockerfile.simple << 'DOCKERFILE_EOF'
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# 配置阿里云 Ubuntu 软件源
RUN sed -i 's|http://archive.ubuntu.com|http://mirrors.cloud.aliyuncs.com|g' /etc/apt/sources.list && \
    sed -i 's|http://security.ubuntu.com|http://mirrors.cloud.aliyuncs.com|g' /etc/apt/sources.list

# 安装基础依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.9 python3-pip python3-venv git curl wget \
    && rm -rf /var/lib/apt/lists/*

# 升级 pip 并配置清华源
RUN pip3 install --upgrade pip && \
    pip3 config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 PyTorch（CPU 版本，快速验证）
RUN pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 复制 requirements
COPY requirements.txt .
RUN pip3 install -r requirements.txt

# 安装阿里云SDK和MLflow
RUN pip3 install dashscope "mlflow[extras]" tenacity

# 复制项目代码
COPY . /app
WORKDIR /app

# 创建必要的目录
RUN mkdir -p /app/data /app/results

# 暴露MLflow端口
EXPOSE 5000

# 默认命令
CMD ["python", "experiments/run_progressive.py"]
DOCKERFILE_EOF
    
    log_success "简化版 Dockerfile 已创建"
}

# 测试基础镜像拉取
test_basic_pull() {
    log_info "测试基础镜像拉取..."
    
    # 测试 Ubuntu 基础镜像
    log_info "拉取 ubuntu:22.04 基础镜像..."
    if timeout 120 docker pull ubuntu:22.04; then
        log_success "ubuntu:22.04 拉取成功"
        return 0
    else
        log_error "ubuntu:22.04 拉取失败"
        return 1
    fi
}

# 构建 Docker 镜像
build_image() {
    log_info "开始构建 Docker 镜像..."
    
    cd /opt/chunking-validator
    
    # 尝试使用完整版 Dockerfile 构建
    log_info "尝试使用完整版 Dockerfile 构建..."
    if timeout 1800 docker-compose -f deployment/docker-compose.aliyun.yml build; then
        log_success "Docker 镜像构建成功！"
        return 0
    else
        log_warning "完整版构建失败，尝试简化版..."
        
        # 使用简化版
        cp deployment/Dockerfile.simple deployment/Dockerfile
        
        log_info "使用简化版 Dockerfile 重新构建..."
        if timeout 900 docker-compose -f deployment/docker-compose.aliyun.yml build; then
            log_success "Docker 镜像（简化版）构建成功！"
            return 0
        else
            log_error "Docker 镜像构建失败！"
            return 1
        fi
    fi
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    cd /opt/chunking-validator
    
    # 启动服务
    if docker-compose -f deployment/docker-compose.aliyun.yml up -d; then
        log_success "服务启动成功！"
        
        # 显示服务状态
        log_info "服务状态："
        docker-compose -f deployment/docker-compose.aliyun.yml ps
        
        # 显示端口信息
        echo ""
        log_info "=== 服务访问信息 ==="
        echo "MLflow UI: http://localhost:5000"
        echo "如果需要远程访问，请确保防火墙已开放相应端口"
        
        return 0
    else
        log_error "服务启动失败！"
        return 1
    fi
}

# 显示日志
show_logs() {
    log_info "显示服务日志（按 Ctrl+C 退出）："
    docker-compose -f deployment/docker-compose.aliyun.yml logs -f experiments
}

# 主函数
main() {
    log_info "=== Text Chunking Validator 自动部署脚本 ==="
    log_info "开始时间: $(date)"
    
    # 检查环境
    check_root
    check_docker
    show_environment
    
    # 备份现有文件
    backup_files
    
    # 配置 Docker
    configure_docker
    
    # 创建必要文件
    create_secrets
    create_dockerfile
    create_simple_dockerfile
    
    # 测试基础镜像
    if ! test_basic_pull; then
        log_error "基础镜像拉取失败，请检查网络连接"
        exit 1
    fi
    
    # 构建镜像
    if ! build_image; then
        log_error "镜像构建失败，请查看错误日志"
        exit 1
    fi
    
    # 启动服务
    if start_services; then
        log_success "=== 部署完成 ==="
        log_info "部署完成时间: $(date)"
        
        # 询问是否查看日志
        read -p "是否查看服务日志？(y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            show_logs
        fi
    else
        log_error "服务启动失败"
        exit 1
    fi
}

# 运行主函数
main "$@"
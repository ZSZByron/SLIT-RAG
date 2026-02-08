#!/bin/bash

# =============================================================================
# Text Chunking Validator - 快速测试脚本
# 用于快速验证环境配置和基础功能
# =============================================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# 显示环境信息
check_environment() {
    log_info "=== 环境检查 ==="
    echo "当前时间: $(date)"
    echo "系统信息: $(uname -a)"
    echo "当前目录: $(pwd)"
    echo "用户信息: $(whoami)"
    
    # 检查权限
    if [[ $EUID -eq 0 ]]; then
        log_success "具有 root 权限"
    else
        log_warning "非 root 用户，可能需要 sudo 权限"
    fi
    echo ""
}

# 检查网络连接
check_network() {
    log_info "=== 网络连接检查 ==="
    
    # 测试阿里云镜像源
    if curl -s --connect-timeout 10 https://mirrors.cloud.aliyuncs.com/ > /dev/null; then
        log_success "阿里云镜像源连接正常"
    else
        log_error "阿里云镜像源连接失败"
    fi
    
    # 测试清华 PyPI 源
    if curl -s --connect-timeout 10 https://pypi.tuna.tsinghua.edu.cn/simple/ > /dev/null; then
        log_success "清华 PyPI 源连接正常"
    else
        log_error "清华 PyPI 源连接失败"
    fi
    
    # 测试 Docker Hub
    if curl -s --connect-timeout 10 https://registry-1.docker.io/v2/ > /dev/null; then
        log_success "Docker Hub 连接正常"
    else
        log_warning "Docker Hub 连接可能有问题"
    fi
    echo ""
}

# 检查 Docker 配置
check_docker() {
    log_info "=== Docker 配置检查 ==="
    
    if command -v docker &> /dev/null; then
        log_success "Docker 已安装: $(docker --version)"
    else
        log_error "Docker 未安装"
        return 1
    fi
    
    if command -v docker-compose &> /dev/null; then
        log_success "docker-compose 已安装: $(docker-compose --version)"
    else
        log_error "docker-compose 未安装"
        return 1
    fi
    
    # 检查 Docker 服务状态
    if systemctl is-active --quiet docker; then
        log_success "Docker 服务正在运行"
    else
        log_error "Docker 服务未运行"
        return 1
    fi
    
    # 检查镜像加速器配置
    log_info "Docker 镜像加速器配置："
    docker info | grep -A 10 "Registry Mirrors" || log_warning "未找到镜像加速器配置"
    echo ""
}

# 测试基础镜像拉取
test_image_pull() {
    log_info "=== 基础镜像拉取测试 ==="
    
    # 测试 Ubuntu 基础镜像
    log_info "测试拉取 ubuntu:22.04..."
    if timeout 60 docker pull ubuntu:22.04; then
        log_success "ubuntu:22.04 拉取成功"
        
        # 显示镜像大小
        local image_size=$(docker images ubuntu:22.04 --format "{{.Size}}")
        echo "镜像大小: $image_size"
    else
        log_error "ubuntu:22.04 拉取失败"
        return 1
    fi
    echo ""
}

# 检查项目文件
check_project_files() {
    log_info "=== 项目文件检查 ==="
    
    if [ ! -d "/opt/chunking-validator" ]; then
        log_error "项目目录不存在: /opt/chunking-validator"
        return 1
    fi
    
    cd /opt/chunking-validator
    
    # 检查必要文件
    local files=("deployment/docker-compose.aliyun.yml" "deployment/Dockerfile" "requirements.txt")
    
    for file in "${files[@]}"; do
        if [ -f "$file" ]; then
            log_success "$file 存在"
        else
            log_error "$file 不存在"
            return 1
        fi
    done
    
    # 检查 secret 文件
    if [ -f "deployment/secrets/dashscope_api_key.txt" ]; then
        log_success "DashScope API Key 文件存在"
    else
        log_warning "DashScope API Key 文件不存在，需要创建"
    fi
    echo ""
}

# 快速构建测试
quick_build_test() {
    log_info "=== 快速构建测试 ==="
    
    cd /opt/chunking-validator
    
    # 创建临时测试 Dockerfile
    cat > deployment/Dockerfile.test << 'EOF'
FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y python3 python3-pip --no-install-recommends && rm -rf /var/lib/apt/lists/*
RUN python3 --version
RUN pip3 --version
EOF
    
    log_info "测试构建最小的 Docker 镜像..."
    
    # 构建测试镜像
    if timeout 300 docker build -f deployment/Dockerfile.test -t test-image .; then
        log_success "测试镜像构建成功"
        
        # 运行测试容器
        if docker run --rm test-image python3 --version; then
            log_success "测试容器运行成功"
        else
            log_error "测试容器运行失败"
        fi
        
        # 清理测试镜像
        docker rmi test-image
    else
        log_error "测试镜像构建失败"
    fi
    echo ""
}

# 生成报告
generate_report() {
    log_info "=== 测试报告 ==="
    
    echo "测试时间: $(date)"
    echo "服务器信息: $(uname -a)"
    echo "Docker 版本: $(docker --version)"
    echo "Docker Compose 版本: $(docker-compose --version)"
    
    # 磁盘空间检查
    echo "磁盘使用情况:"
    df -h | grep -E "(Filesystem|/dev/)"
    
    # 内存使用情况
    echo "内存使用情况:"
    free -h
    
    echo ""
    log_info "=== 建议操作 ==="
    
    if [ ! -f "/opt/chunking-validator/deployment/secrets/dashscope_api_key.txt" ]; then
        echo "1. 创建 DashScope API Key 文件"
    fi
    
    if ! docker images | grep -q "ubuntu:22.04"; then
        echo "2. 拉取基础镜像: docker pull ubuntu:22.04"
    fi
    
    echo "3. 运行完整部署: ./auto_deploy.sh"
    echo ""
}

# 主函数
main() {
    log_info "=== Text Chunking Validator 快速测试 ==="
    log_info "开始时间: $(date)"
    
    check_environment
    check_network
    check_docker
    
    if [ $? -eq 0 ]; then
        test_image_pull
        check_project_files
        quick_build_test
    else
        log_error "Docker 环境检查失败，请先解决 Docker 相关问题"
        return 1
    fi
    
    generate_report
    
    log_success "快速测试完成！"
}

# 运行主函数
main "$@"
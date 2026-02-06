# A100优化的CUDA 11.8镜像
FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04

LABEL maintainer="ZSZByron <zszbyron@example.com>"
LABEL description="Text Chunking Validator - A100 Optimized for Aliyun"

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.9 \
    python3-pip \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 升级pip
RUN pip3 install --upgrade pip

# 安装PyTorch with CUDA 11.8 (A100优化)
RUN pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# 复制requirements
COPY requirements.txt .

# 安装Python依赖
RUN pip3 install -r requirements.txt

# 安装阿里云SDK
RUN pip3 install dashscope

# 安装MLflow
RUN pip3 install "mlflow[extras]" tenacity

# 复制项目代码
COPY . /app
WORKDIR /app

# 创建必要的目录
RUN mkdir -p /app/data /app/results /app/mlflow_runs /app/mlflow_artifacts

# 预热：下载小数据集（可选）
RUN python -c "from beir import util; util.download_and_unzip('https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip', './datasets')" || true

# 暴露MLflow端口
EXPOSE 5000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# 默认命令
CMD ["python", "experiments/run_progressive.py"]
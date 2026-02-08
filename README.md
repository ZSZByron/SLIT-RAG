# SLIT-RAG: 三阶段渐进式文本切分验证系统

## 🎯 项目概述

本项目实现了针对阿里云A100服务器的三阶段渐进式文本切分验证系统，通过科学的方法评估不同切分策略对RAG系统检索性能的影响。

### 核心特性

- 🌩️ **阿里云DashScope集成**: 使用Qwen3-Embedding-4B等阿里大模型
- ⚡ **CPU优化**: 针对2核8GB CPU服务器的内存和并发优化
- 📊 **三阶段渐进式验证**: 烟雾测试 → chunk_size扫描 → 精细调优
- 📈 **MLflow实验跟踪**: 专业的实验管理和结果可视化
- 🐳 **Docker容器化**: 一键部署到阿里云ECS

---

## 🏗️ 三阶段测试策略

### 阶段1：烟雾测试（20分钟）
**目标**：验证DashScope API集成和基本流程
- **数据集**：SciFact（5K文档，300查询）
- **配置**：2个参数组合（512+0.2，256+0.1）
- **成功标准**：NDCG@10 > 0.3

### 阶段2：chunk_size扫描（25分钟）
**目标**：快速识别合理的chunk_size范围
- **数据集**：SciFact（继续使用小数据集）
- **配置**：20个chunk_size值 × 2个切分器
- **筛选规则**：NDCG@10 < 0.5 标记为"性能差"

### 阶段3：精细调优（1小时）
**目标**：在最优区间内精细化搜索
- **数据集**：SCIDOCS（25K文档，1K查询）
- **配置**：50个精细参数组合
- **输出**：Top-3最佳配置

---

## 📁 项目结构

```
slit/
├── deployment/                      # 云部署配置
│   ├── Dockerfile                   # A100优化镜像
│   ├── docker-compose.yml           # 服务编排
│   ├── secrets/                     # API密钥目录
│   │   └── dashscope_api_key.txt    # DashScope API密钥模板
│   ├── start_experiments.sh         # 启动脚本
│   └── deploy_aliyun.sh             # 阿里云部署脚本
│
├── src/
│   ├── embeddings/                  # 嵌入模型（新增）
│   │   ├── base_embedding.py        # 基类接口
│   │   ├── dashscope_embedding.py   # DashScope API集成
│   │   └── __init__.py
│   ├── optimizers/                  # 参数优化（新增）
│   │   ├── grid_search.py           # 网格搜索生成器
│   │   └── __init__.py
│   ├── utils/                      # 工具模块
│   │   ├── mlflow_tracker.py        # MLflow跟踪（新增）
│   │   └── text_processing.py
│   └── [现有模块...]                # 原有切分器、评价器等
│
├── experiments/                    # 实验脚本（新增）
│   ├── smoke_test.py               # 阶段1：烟雾测试
│   ├── chunk_size_scan.py          # 阶段2：chunk_size扫描
│   └── fine_tuning.py             # 阶段3：精细调优
│
├── config/                        # 配置文件
│   ├── smoke_test_config.yaml     # 阶段1配置
│   ├── chunk_size_scan_config.yaml # 阶段2配置
│   ├── fine_tuning_config.yaml     # 阶段3配置
│   └── default_config.yaml
│
├── MLPROJECT                      # MLflow项目配置
├── requirements.txt               # 更新的依赖
└── README.md                      # 本文件
```

---

## 🚀 快速开始

### 前置条件

1. **阿里云DashScope API密钥**
   - 访问：https://dashscope.console.aliyun.com/
   - 获取API密钥并记录

2. **阿里云ECS（CPU实例）**
   - 推荐配置：2核 vCPU，8GB RAM
   - 操作系统：Ubuntu 22.04 LTS
   - 需要安装Docker Engine

3. **本地开发环境**
   - Docker Desktop（Windows/Mac）或Docker Engine（Linux）
   - Git

### 步骤1：本地准备

```bash
# 1. 克隆仓库
git clone https://github.com/ZSZByron/SLIT-RAG.git
cd SLIT-RAG

# 2. 配置API密钥
cp deployment/secrets/dashscope_api_key.txt deployment/secrets/dashscope_api_key.txt
# 编辑文件，替换为您的实际API密钥

# 3. 构建Docker镜像（本地测试）
docker build -f deployment/Dockerfile -t slit-rag .

# 4. 运行阶段1烟雾测试（本地验证）
docker run -it --rm \
  -e DASHSCOPE_API_KEY="your-api-key-here" \
  slit-rag python experiments/smoke_test.py --track
```

### 步骤2：部署到阿里云

```bash
# 1. 配置远程服务器信息
chmod +x deployment/deploy_aliyun.sh

# 2. 部署到阿里云ECS
./deployment/deploy_aliyun.sh your-ecs-host root

# 3. 查看部署状态
ssh root@your-ecs-host
cd /opt/chunking-validator
docker-compose -f deployment/docker-compose.yml logs -f

# 4. 访问MLflow UI
# 浏览器打开：http://your-ecs-host:5000
```

### 步骤3：运行三阶段实验

```bash
# 在阿里云服务器上
ssh root@your-ecs-host
cd /opt/chunking-validator

# 阶段1：烟雾测试
docker-compose -f deployment/docker-compose.yml run experiments \
  python experiments/smoke_test.py --track

# 阶段2：chunk_size扫描（阶段1成功后）
docker-compose -f deployment/docker-compose.yml run experiments \
  python experiments/chunk_size_scan.py --track

# 阶段3：精细调优（阶段2成功后）
docker-compose -f deployment/docker-compose.yml run experiments \
  python experiments/fine_tuning.py --track
```

---

## 📊 预期结果

### 性能基准

| 配置 | NDCG@10 | Recall@10 | 块数 |
|------|----------|-----------|------|
| FixedSize(512,0.2) | 0.45-0.55 | 0.50-0.60 | ~6K |
| FixedSize(256,0.1) | 0.40-0.50 | 0.55-0.65 | ~10K |

### 阶段2筛选预期

```
优秀 (NDCG@10 ≥ 0.52): 512, 640, 768
可接受 (0.48-0.52): 384, 896
淘汰 (< 0.48): 128, 256, 1024, 1280, 1536
```

### 阶段3最终输出

```yaml
best_configs:
  - config_id: "fixed_size_640_0.2_0.4"
    chunker: "FixedSizeChunker"
    chunk_size: 640
    overlap: 0.2
    alpha: 0.4
    ndcg_at_10: 0.58
    dataset: "scidocs"
  
  - config_id: "recursive_600_0.2_0.5"
    chunker: "RecursiveChunker" 
    chunk_size: 600
    overlap: 0.2
    alpha: 0.5
    ndcg_at_10: 0.57
    dataset: "scidocs"
```

---

## 💰 成本估算

### 阿里云ECS（CPU）
- 阶段1：30分钟 × ¥5/小时 = ¥2.5
- 阶段2：45分钟 × ¥5/小时 = ¥3.75
- 阶段3：120分钟 × ¥5/小时 = ¥10
- **总机器成本：约¥16**
（相比GPU实例节省75%成本）

### DashScope API
- 总计约200K tokens调用
- 成本：200K × ¥0.0007/1K = ¥0.14
- **总API成本：约¥0.2**

### **总计：约¥16**（相比完整网格搜索节省95%）

---

## 🔧 高级配置

### 自定义阶段1配置

编辑 `config/smoke_test_config.yaml`：

```json
{
  "test_configs": [
    {
      "name": "Custom-A",
      "chunker_type": "recursive",
      "chunker_params": {"chunk_size": 512, "chunk_overlap": 0.2}
    },
    {
      "name": "Custom-B",
      "chunker_type": "sentence",
      "chunker_params": {"max_sentences": 5, "min_sentences": 1}
    }
  ],
  "embedding_model": "text-embedding-v2",
  "dataset": "scifact"
}
```

### 并行度调整

在 `config/chunk_size_scan_config.yaml` 中：

```yaml
parallel:
  max_concurrent_experiments: 6  # A100可支持更高并发
  gpu_batch_size: 128             # 更大的批处理
```

---

## 🐛 故障排除

### 常见问题

1. **DashScope API错误**
   ```
   Error: DashScope API key not provided
   ```
   **解决**：检查API密钥是否正确设置
   ```bash
   # 方法1：环境变量
   export DASHSCOPE_API_KEY="your-api-key"
   
   # 方法2：Docker secrets
   echo "your-api-key" > deployment/secrets/dashscope_api_key.txt
   ```

2. **Docker构建失败**
   ```
   ERROR: Could not find a version that satisfies the requirement torch
   ```
   **解决**：确保CUDA版本匹配
   ```bash
   # 检查CUDA版本
   nvidia-smi
   
   # 更新Dockerfile中的CUDA版本
   FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04
   ```

3. **GPU内存不足**
   ```
   RuntimeError: CUDA out of memory
   ```
   **解决**：降低批处理大小
   ```bash
   # 在实验脚本中设置
   python experiments/smoke_test.py --batch-size 32
   ```

### 日志查看

```bash
# 查看实验日志
docker-compose -f deployment/docker-compose.yml logs -f experiments

# 查看MLflow日志
docker-compose -f deployment/docker-compose.yml logs -f mlflow

# 查看系统资源
docker stats
```

---

## 📈 实验监控

### MLflow UI

访问 `http://your-ecs-host:5000` 查看：
- 实验对比表格
- 参数 vs 性能散点图
- 实验时间线
- 配置详情

### 关键指标监控

```bash
# 实时查看最佳配置
python -c "
import mlflow
from src.utils.mlflow_tracker import ExperimentTracker

tracker = ExperimentTracker('./mlflow_runs')
best = tracker.get_best_config('ndcg_at_10')
print(f'最佳配置: {best}')
"
```

---

## 🤝 贡献指南

### 添加新切分器

1. 继承 `BaseChunker` 类
2. 实现必要方法
3. 添加到 `src/chunkers/__init__.py`

### 添加新嵌入模型

1. 继承 `BaseEmbedding` 类
2. 实现 `encode` 方法
3. 添加到 `src/embeddings/__init__.py`

### 添加新数据集

1. 支持BEIR格式
2. 更新配置文件
3. 添加到实验脚本

---

## 📄 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

---

## 📞 联系方式

- **项目仓库**：https://github.com/ZSZByron/SLIT-RAG
- **问题反馈**：创建 GitHub Issue
- **API支持**：阿里云DashScope文档

---

## 🎉 致谢

- 阿里云DashScope团队提供的强大API
- BEIR基准测试社区
- MLflow实验跟踪框架
- 开源RAG社区贡献者

---

**版本**: 2.0.1  
**更新日期**: 2026-02-08  
**状态**: ✅ 三阶段测试就绪，CPU优化（2核8GB）
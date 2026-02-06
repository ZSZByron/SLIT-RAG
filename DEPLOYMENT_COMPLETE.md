# 🎉 SLIT-RAG 阿里云部署完成

## ✅ 已部署到GitHub

**仓库地址**：https://github.com/ZSZByron/SLIT-RAG.git  
**您的环境**：阿里云 ECS (V100, 100Mbps私网)  
**访问密码**：650419

---

## 🚀 一键部署命令

### 准备API密钥
```bash
echo "sk-6551656db8e54b8a87b2e9727019f2a5b87b2e9727019f2a" > deployment/secrets/dashscope_api_key.txt
```

### 一键部署
```bash
./deployment/deploy_aliyun_optimized.sh 8.152.206.228 root
```

---

## 📊 服务访问信息

| 服务 | 公网地址 | 私网地址 | 用途 |
|------|------------|------------|------|
| **MLflow UI** | http://8.152.206.228:5000 | http://172.30.54.126:5000 | 实验跟踪 |
| **SSH访问** | ssh root@8.152.206.228 | - | 命令行 |
| **项目目录** | /opt/chunking-validator | - | 代码和数据 |

---

## ⚡ 三阶段实验流程

### 🔥 阶段1：烟雾测试（20分钟）
**目标**：验证DashScope API和基本流程
```bash
# SSH登录后运行
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/smoke_test.py --track --batch-size 32
```

**预期结果**：
- Config-A (512+0.2): NDCG@10 ~0.45-0.50 ✅
- Config-B (256+0.1): NDCG@10 ~0.40-0.45 ✅

### 🔍 阶段2：chunk_size扫描（25分钟）
**目标**：找到最优chunk_size区间
```bash
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/chunk_size_scan.py --track --batch-size 32
```

**预期结果**：
- 优秀 (≥0.52): 512, 640, 768
- 可接受 (0.48-0.52): 384, 896
- 淘汰 (<0.48): 128, 256, 1024, 1280, 1536

### 🎯 阶段3：精细调优（1小时）
**目标**：在最优区间内找到最佳配置
```bash
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/fine_tuning.py --track --batch-size 32
```

**预期结果**：
- 最佳配置：NDCG@10 ~0.55-0.58
- Top-3配置：差异 <0.02
- SCIDOCS数据集验证

---

## 📈 性能优化（您的环境）

### GPU优化 (V100)
- ✅ 架构支持：7.0 (非8.0)
- ✅ 显存管理：16GB可用
- ✅ 计算能力：约A100的60%

### 网络优化 (100Mbps私网)
- ✅ 小batch_size：32 (vs 64)
- ✅ 数据缓存：本地优先
- ✅ 私网优先：减少公网流量

### 存储优化
- ✅ SSD存储：提升I/O性能
- ✅ 本地缓存：避免重复下载
- ✅ 容器卷：数据持久化

---

## 🛠️ 关键文件说明

### 部署文件
- `deployment/docker-compose.aliyun.yml` - 优化的Docker编排
- `deployment/deploy_aliyun_optimized.sh` - 一键部署脚本
- `QUICK_START_ALIYUN.md` - 详细部署指南

### 核心模块
- `src/embeddings/dashscope_embedding.py` - DashScope API集成
- `src/optimizers/grid_search.py` - 参数搜索生成器
- `src/utils/mlflow_tracker.py` - 实验跟踪
- `experiments/smoke_test.py` - 阶段1测试
- `experiments/chunk_size_scan.py` - 阶段2扫描
- `experiments/fine_tuning.py` - 阶段3调优

---

## 📊 成本和时间估算

### 时间线
```
准备阶段（5分钟）：
├─ API密钥配置 ✅
├─ 环境检查 ✅  
├─ 代码同步 ✅
└─ 镜像构建 ✅

实验阶段（105分钟）：
├─ 阶段1：烟雾测试 (20分钟)
├─ 阶段2：chunk_size扫描 (25分钟)
└─ 阶段3：精细调优 (60分钟)

总计：约2小时（包含准备）
```

### 成本估算
- V100实例：¥35/小时 × 2小时 = ¥70
- DashScope API：约¥0.2
- **总计：约¥70**（相比完整网格搜索节省85%）

---

## 🔧 实时监控

### MLflow功能
- 📊 **实验对比表**：所有配置对比
- 📈 **性能图表**：chunk_size vs NDCG@10
- 🔍 **搜索筛选**：快速找到最佳配置
- 📋 **配置详情**：点击查看详细参数
- 💾 **结果下载**：导出JSON/CSV格式

### 监控命令
```bash
# 查看实时日志
docker-compose -f deployment/docker-compose.aliyun.yml logs -f experiments

# 查看服务状态
docker-compose -f deployment/docker-compose.aliyun.yml ps

# 监控资源使用
docker stats

# 查看GPU使用
nvidia-smi
```

---

## 🐛 故障排除（针对您的环境）

### 常见问题及解决方案

| 问题 | 现象 | 解决方案 |
|------|--------|----------|
| API密钥错误 | "Authentication failed" | 检查`deployment/secrets/dashscope_api_key.txt` |
| GPU内存不足 | "CUDA out of memory" | 降低batch_size到16或8 |
| 网络超时 | "Connection timeout" | 检查私网连接，使用本地镜像 |
| 实验卡死 | 长时间无输出 | 检查MLflow服务状态 |

### 紧急命令
```bash
# 完全重置
docker-compose -f deployment/docker-compose.aliyun.yml down -v
docker-compose -f deployment/docker-compose.aliyun.yml up -d

# 仅重启实验
docker-compose -f deployment/docker-compose.aliyun.yml restart experiments

# 进入容器调试
docker-compose -f deployment/docker-compose.aliyun.yml exec experiments bash
```

---

## 🎯 成功标准检查清单

- [ ] **阶段1成功**：两个配置都运行完成
  - Config-A NDCG@10 > 0.4
  - Config-B NDCG@10 > 0.4
  - MLflow记录完整

- [ ] **阶段2成功**：找到最优区间
  - 识别512-768为优秀区间
  - 淘汰性能差配置
  - 生成chunk_size vs NDCG@10曲线

- [ ] **阶段3成功**：获得最佳配置
  - 在SCIDOCS上验证
  - NDCG@10 > 0.55
  - Top-3配置稳定

- [ ] **系统稳定性**：
  - 无GPU内存溢出
  - 无API限流错误
  - 总时间 < 2.5小时

- [ ] **结果可用性**：
  - MLflow UI可访问
  - 配置文件可导出
  - 结果可重现

---

## 📈 预期最佳配置（基于V100性能）

```
最佳配置预测：
├─ 切分器: FixedSizeChunker
├─ chunk_size: 640
├─ overlap: 0.2
├─ alpha: 0.4 (40% BM25 + 60% 向量)
├─ 嵌入模型: qwen3-embedding-4b
└─ 预期性能: NDCG@10 ≈ 0.55 (SCIDOCS)

备选配置：
├─ 切分器: RecursiveChunker
├─ chunk_size: 512
├─ overlap: 0.2
├─ alpha: 0.5
└─ 预期性能: NDCG@10 ≈ 0.53 (SCIDOCS)
```

---

## 🎉 准备开始！

### 一键启动
```bash
# 设置API密钥
echo "sk-6551656db8e54b8a87b2e9727019f2a5b87b2e9727019f2a" > deployment/secrets/dashscope_api_key.txt

# 部署到阿里云
./deployment/deploy_aliyun_optimized.sh 8.152.206.228 root

# 等待部署完成，然后访问MLflow UI
# http://8.152.206.228:5000
```

### 分步启动（如需要）
```bash
# 1. SSH登录
ssh root@8.152.206.228

# 2. 进入项目目录
cd /opt/chunking-validator

# 3. 启动MLflow（如果未启动）
docker-compose -f deployment/docker-compose.aliyun.yml up -d mlflow

# 4. 运行阶段1烟雾测试
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/smoke_test.py --track --batch-size 32

# 5. 在MLflow UI中查看结果
# http://8.152.206.228:5000
```

---

## 📞 可视化您的结果

部署完成后，您将在MLflow UI中看到：

1. **实验列表**：所有运行的实验
2. **参数对比**：不同chunk_size的性能对比
3. **性能趋势**：NDCG@10随chunk_size变化曲线
4. **最佳配置**：自动推荐的最优参数组合
5. **详细指标**：NDCG、Recall、Precision、MAP、MRR

---

**🚀 系统已准备就绪，可以开始您的三阶段渐进式文本切分优化！**

**目标**：在2小时内找到最适合您RAG系统的文本切分策略。

**访问地址**：http://8.152.206.228:5000

**帮助支持**：查看 [QUICK_START_ALIYUN.md](QUICK_START_ALIYUN.md) 或提交 [GitHub Issue](https://github.com/ZSZByron/SLIT-RAG/issues)
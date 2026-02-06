# 🚀 阿里云A100快速部署指南

**您的环境信息：**
- API密钥：sk-6551656db8e54b8a87b2e9727019f2a5b87b2e9727019f2a
- 弹性公网IP：8.152.206.228
- 主机IP：172.30.54.126
- 带宽：100Mbps (私网优化）
- GPU架构：V100 (7.0)

---

## ⚡ 一键部署（5分钟）

### 1️⃣ 配置API密钥

```bash
# 在本地设置
echo "sk-6551656db8e54b8a87b2e9727019f2a5b87b2e9727019f2a" > deployment/secrets/dashscope_api_key.txt
```

### 2️⃣ 一键部署

```bash
# 使用优化的部署脚本
./deployment/deploy_aliyun_optimized.sh 8.152.206.228 root
```

### 3️⃣ 部署完成

部署脚本会自动：
- ✅ 检查环境和权限
- ✅ 同步项目文件
- ✅ 构建Docker镜像
- ✅ 下载SciFact数据集
- ✅ 启动MLflow UI
- ✅ 显示访问地址

---

## 📊 预期结果

**MLflow UI访问地址：**
- 公网：http://8.152.206.228:5000
- 私网：http://172.30.54.126:5000

**实验命令：**
```bash
# SSH登录
ssh root@8.152.206.228

# 运行烟雾测试
cd /opt/chunking-validator
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/smoke_test.py --track --batch-size 32

# 查看实时日志
docker-compose -f deployment/docker-compose.aliyun.yml logs -f experiments

# 查看MLflow
docker-compose -f deployment/docker-compose.aliyun.yml logs -f mlflow
```

---

## 🔧 针对私网环境的优化

### 1. 带宽优化
- ✅ 小batch_size (32 vs 64)
- ✅ 本地数据缓存
- ✅ 压缩传输

### 2. GPU优化
- ✅ V100架构支持 (7.0)
- ✅ 显存管理
- ✅ CUDA 11.8

### 3. 网络优化
- ✅ 私网优先级
- ✅ 弹性IP绑定
- ✅ 健康检查

---

## 📈 预期性能（V100 vs A100）

| 配置 | V100预期 | A100预期 | 差异 |
|------|----------|----------|------|
| Config-A (512+0.2) | 0.45-0.50 | 0.50-0.55 | +10% |
| Config-B (256+0.1) | 0.40-0.45 | 0.45-0.50 | +12% |

**原因**：V100计算能力约为A100的60%，但足够完成实验验证。

---

## 🐛 故障排除

### API密钥问题
```bash
# 检查密钥文件
cat deployment/secrets/dashscope_api_key.txt

# 测试API连接
curl -H "Authorization: Bearer sk-6551656db8e54b8a87b2e9727019f2a5b87b2e9727019f2a" \
  https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding-v1 \
  -d '{"model":"qwen3-embedding-4b","input":{"texts":["test"]}}'
```

### GPU内存问题
```bash
# 如果遇到GPU内存不足，降低batch_size
python experiments/smoke_test.py --track --batch-size 16

# 或在Docker Compose中修改环境变量
BATCH_SIZE=16
```

### 网络问题
```bash
# 检查公网连接
ping 8.152.206.228

# 检查私网连接
ping 172.30.54.126

# 检查DashScope连通性
curl -v https://dashscope.aliyuncs.com
```

### Docker问题
```bash
# 重新构建镜像（无缓存）
docker-compose -f deployment/docker-compose.aliyun.yml build --no-cache

# 查看构建日志
docker-compose -f deployment/docker-compose.aliyun.yml build --progress=plain

# 清理容器
docker-compose -f deployment/docker-compose.aliyun.yml down -v
```

---

## 📞 监控和管理

### MLflow UI功能
- 📊 实验对比表格
- 📈 参数 vs 性能图表
- 🔍 实验搜索和筛选
- 📋 配置详情查看
- 💾 结果下载

### 关键指标
- **NDCG@10**：排序质量（主要指标）
- **Recall@10**：召回率
- **Precision@10**：精度
- **实验时长**：效率指标

### 预期成功标准
```
✅ 阶段1成功：两个配置都运行，NDCG@10 > 0.4
✅ 阶段2成功：找到最优chunk_size区间
✅ 阶段3成功：获得Top-3配置
```

---

## 🎯 下一步操作

### 阶段1完成（20分钟后）
```bash
# 运行chunk_size扫描
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/chunk_size_scan.py --track --batch-size 32
```

### 阶段2完成（25分钟后）
```bash
# 运行精细调优
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python experiments/fine_tuning.py --track --batch-size 32
```

### 获取最佳配置
```bash
# 在MLflow UI中查看或使用命令行
docker-compose -f deployment/docker-compose.aliyun.yml run experiments \
  python -c "
import sys
sys.path.append('/app')
from src.utils.mlflow_tracker import ExperimentTracker
tracker = ExperimentTracker('/app/mlflow_runs')
best = tracker.get_best_config('ndcg_at_10')
print(f'最佳配置: {best}')
"
```

---

## 💡 专业提示

1. **实验监控**：保持MLflow UI打开，实时查看进度
2. **资源监控**：使用`docker stats`监控资源使用
3. **日志管理**：所有实验日志自动保存在`mlflow_runs`
4. **结果下载**：通过MLflow UI或直接从容器复制
5. **成本控制**：V100环境下所有实验约¥60

---

**🎉 准备开始您的三阶段渐进式文本切分优化之旅！**

**一键部署命令：**
```bash
echo "sk-6551656db8e54b8a87b2e9727019f2a5b87b2e9727019f2a" > deployment/secrets/dashscope_api_key.txt
./deployment/deploy_aliyun_optimized.sh 8.152.206.228 root
```

**部署后访问：** http://8.152.206.228:5000
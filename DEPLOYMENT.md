# SLIT-RAG 部署指南

## 🚀 快速部署到阿里云A100

### 1. 获取DashScope API密钥

1. 访问 [阿里云DashScope控制台](https://dashscope.console.aliyun.com/)
2. 创建API密钥
3. 复制密钥

### 2. 准备阿里云ECS

1. 创建ECS实例，选择GPU机型（推荐A100）
2. 安装Docker和nvidia-docker
3. 确保CUDA 11.8兼容

### 3. 部署步骤

```bash
# 克隆仓库
git clone https://github.com/ZSZByron/SLIT-RAG.git
cd SLIT-RAG

# 配置API密钥
cp deployment/secrets/dashscope_api_key.txt deployment/secrets/dashscope_api_key.txt
# 编辑文件，将sk-your-dashscope-api-key-here替换为实际密钥

# 部署到阿里云
chmod +x deployment/deploy_aliyun.sh
./deployment/deploy_aliyun.sh your-ecs-host root
```

### 4. 运行三阶段测试

```bash
# 登录阿里云服务器
ssh root@your-ecs-host
cd /opt/chunking-validator

# 阶段1：烟雾测试
docker-compose -f deployment/docker-compose.yml run experiments \
  python experiments/smoke_test.py --track --model qwen3-embedding-4b

# 阶段2：chunk_size扫描（阶段1成功后）
docker-compose -f deployment/docker-compose.yml run experiments \
  python experiments/chunk_size_scan.py --track

# 阶段3：精细调优（阶段2成功后）
docker-compose -f deployment/docker-compose.yml run experiments \
  python experiments/fine_tuning.py --track
```

### 5. 监控实验

- MLflow UI: http://your-ecs-host:5000
- 实时日志: `docker-compose logs -f`

## 📊 预期结果

### 阶段1（20分钟）
- Config-A (512+0.2): NDCG@10 ~0.45-0.55
- Config-B (256+0.1): NDCG@10 ~0.40-0.50

### 阶段2（25分钟）
- 识别最优chunk_size区间：512-768
- 淘汰性能差的配置（NDCG@10 < 0.48）

### 阶段3（1小时）
- 在SCIDOCS数据集上验证最佳配置
- 输出Top-3最优配置

## 💰 成本估算

- 总计：约¥70（相比完整网格搜索节省85%）
- A100实例：¥40/小时 × 2小时 = ¥80
- DashScope API：约¥0.2
- 实际成本因实例类型而异

## 🐛 故障排除

### API密钥问题
```bash
# 检查密钥文件
cat deployment/secrets/dashscope_api_key.txt

# 环境变量方式
export DASHSCOPE_API_KEY="your-key"
```

### GPU内存问题
```yaml
# 降低batch_size（config中）
parallel:
  gpu_batch_size: 32  # 从64降到32
```

### 网络问题
```bash
# 测试API连通性
curl -X POST "https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding-v1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen3-embedding-4b","input":{"texts":["test"]}}'
```

## 📈 成功标准

- [ ] 阶段1：两个配置都成功运行
- [ ] 阶段2：识别最优chunk_size区间
- [ ] 阶段3：找到Top-3配置
- [ ] MLflow记录完整
- [ ] 总时间 < 2小时

## 🎉 完成

实验完成后，最佳配置将保存在：
- MLflow UI：`http://your-ecs-host:5000`
- 结果文件：`/opt/chunking-validator/results/`
- 配置导出：JSON和YAML格式

---

**版本**: 2.0.0  
**更新**: 2026-02-06  
**状态**: ✅ 三阶段测试系统就绪
# 🚀 SLIT-RAG 快速开始

## ⚡ 5分钟快速部署

### 前置条件
- 阿里云DashScope API密钥
- 阿里云ECS（A100或V100）
- Docker已安装

### 1️⃣ 获取代码和配置

```bash
# 克隆仓库
git clone https://github.com/ZSZByron/SLIT-RAG.git
cd SLIT-RAG

# 配置API密钥
echo "sk-your-dashscope-api-key" > deployment/secrets/dashscope_api_key.txt
```

### 2️⃣ 一键部署

```bash
# 部署到阿里云（替换为您的ECS地址）
./deployment/deploy_aliyun.sh your-ecs-host-ip root
```

### 3️⃣ 运行实验

```bash
# 登录并运行
ssh root@your-ecs-host-ip
cd /opt/chunking-validator

# 启动容器服务
docker-compose -f deployment/docker-compose.yml up -d

# 阶段1：烟雾测试
docker-compose -f deployment/docker-compose.yml exec experiments \
  python experiments/smoke_test.py --track

# 查看MLflow：http://your-ecs-host-ip:5000
```

## 📊 预期结果（20分钟）

```
Config-A (512+0.2): NDCG@10: 0.45-0.55 ✅
Config-B (256+0.1): NDCG@10: 0.40-0.50 ✅
```

## 🔧 如果需要手动运行

```bash
# 本地Docker测试
docker run -it --rm \
  -e DASHSCOPE_API_KEY="your-key" \
  -v $(pwd)/results:/app/results \
  slit-rag python experiments/smoke_test.py

# 直接Python运行（需要安装依赖）
pip install -r requirements.txt
python experiments/smoke_test.py --track
```

## 📞 常见问题

**Q: API密钥错误？**
```bash
# 检查密钥文件内容
cat deployment/secrets/dashscope_api_key.txt

# 测试API连接
curl -H "Authorization: Bearer $(cat deployment/secrets/dashscope_api_key.txt)" \
  https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding-v1
```

**Q: GPU内存不足？**
```bash
# 降低batch_size
python experiments/smoke_test.py --batch-size 32
```

**Q: 网络超时？**
```bash
# 检查网络连接
ping dashscope.aliyuncs.com

# 使用国内镜像（如需要）
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple dashscope
```

## 📈 下一步

阶段1成功后，自动进入阶段2：
```bash
# chunk_size扫描
docker-compose -f deployment/docker-compose.yml exec experiments \
  python experiments/chunk_size_scan.py --track
```

---

**需要帮助？查看完整文档：[DEPLOYMENT.md](DEPLOYMENT.md)**
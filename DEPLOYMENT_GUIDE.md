# Text Chunking Validator - 阿里云服务器自动部署指南

## 📋 概述

本指南提供了在阿里云服务器上自动部署 Text Chunking Validator 的完整解决方案，专门针对网络环境受限的场景设计。

## 📁 文件说明

- `auto_deploy.sh` - 完整的自动部署脚本（推荐使用）
- `quick_test.sh` - 快速环境测试脚本
- `DEPLOYMENT_GUIDE.md` - 本部署指南

## 🚀 快速部署

### 方法一：一键自动部署（推荐）

1. **上传文件到服务器**
   ```bash
   # 在本地使用 scp 上传
   scp auto_deploy.sh quick_test.sh root@您的服务器IP:/opt/chunking-validator/
   ```

2. **执行自动部署**
   ```bash
   # SSH 登录到服务器
   ssh root@您的服务器IP
   
   # 进入项目目录
   cd /opt/chunking-validator
   
   # 给脚本执行权限
   chmod +x auto_deploy.sh quick_test.sh
   
   # 运行自动部署
   ./auto_deploy.sh
   ```

3. **等待部署完成**
   - 自动部署脚本将自动完成所有配置
   - 预计耗时：10-20 分钟
   - 部署成功后，服务将自动启动

### 方法二：分步手动部署

如果自动部署遇到问题，可以手动分步执行：

1. **运行快速测试**
   ```bash
   ./quick_test.sh
   ```

2. **查看测试结果**
   - 根据测试报告解决环境问题
   - 确保网络连接正常

3. **手动执行关键步骤**
   - 配置 Docker 镜像加速器
   - 创建 Secret 文件
   - 构建 Docker 镜像
   - 启动服务

## 📊 部署流程详解

### 自动部署脚本 (`auto_deploy.sh`) 功能

1. **环境检查**
   - 检查 root 权限
   - 验证 Docker 和 docker-compose 安装
   - 显示系统信息

2. **备份配置**
   - 备份现有 Docker 配置
   - 备份原 Dockerfile

3. **Docker 配置**
   - 配置阿里云专属镜像加速器
   - 重启 Docker 服务
   - 验证配置生效

4. **创建必要文件**
   - 创建 DashScope API Key 文件
   - 创建优化的 Dockerfile
   - 创建备用简化版 Dockerfile

5. **构建镜像**
   - 先尝试完整版（包含 CUDA）
   - 失败时自动切换到简化版（CPU 版本）

6. **启动服务**
   - 使用 docker-compose 启动服务
   - 显示服务状态和访问信息

### 快速测试脚本 (`quick_test.sh`) 功能

1. **环境检查**
   - 系统信息和权限检查
   - 网络连接测试

2. **Docker 检查**
   - Docker 安装验证
   - 服务状态检查
   - 镜像加速器配置检查

3. **基础测试**
   - Ubuntu 基础镜像拉取测试
   - 最小镜像构建测试
   - 项目文件检查

4. **生成报告**
   - 系统资源状态
   - 建议操作清单

## 🔧 故障排除

### 常见问题及解决方案

#### 问题 1：Docker 拉取镜像失败

**症状**：
```
Error response from daemon: failed to resolve reference
```

**解决方案**：
1. 检查网络连接
2. 验证镜像加速器配置
3. 尝试手动拉取基础镜像

```bash
# 测试基础镜像
docker pull ubuntu:22.04

# 检查加速器配置
docker info | grep -A 5 "Registry Mirrors"
```

#### 问题 2：构建超时

**症状**：
```
failed to solve: deadline exceeded
```

**解决方案**：
1. 增加构建超时时间
2. 检查网络稳定性
3. 使用简化版 Dockerfile

#### 问题 3：cuDNN 安装失败

**症状**：
```
Unable to locate package libcudnn8
```

**解决方案**：
- 脚本会自动跳过 cuDNN 错误
- 使用 CPU 版本继续构建
- 后续可手动配置 GPU 支持

#### 问题 4：服务启动失败

**症状**：
```
docker-compose up failed
```

**解决方案**：
1. 检查日志文件
2. 验证镜像构建成功
3. 检查端口占用情况

```bash
# 查看详细日志
docker-compose -f deployment/docker-compose.aliyun.yml logs

# 检查端口
netstat -tulpn | grep :5000
```

### 手动修复命令

如果自动部署失败，可以使用以下命令手动修复：

```bash
# 1. 重新配置 Docker
cat > /etc/docker/daemon.json << 'EOF'
{
  "registry-mirrors": [
    "https://ru7qnfjb.mirror.aliyuncs.com"
  ]
}
EOF

systemctl daemon-reload
systemctl restart docker

# 2. 重新创建 Secret 文件
mkdir -p /opt/chunking-validator/deployment/secrets
echo "sk-6551656db8e54b8a87b2e9727019f2a5-API" > /opt/chunking-validator/deployment/secrets/dashscope_api_key.txt
chmod 600 /opt/chunking-validator/deployment/secrets/dashscope_api_key.txt

# 3. 手动构建（如果自动构建失败）
cd /opt/chunking-validator
docker-compose -f deployment/docker-compose.aliyun.yml build
```

## 📈 性能优化

### 网络优化

脚本已包含以下网络优化：
- 阿里云镜像加速器
- Ubuntu 软件源替换为阿里云
- PyPI 源替换为清华源

### 存储优化

- 使用 Docker 项卷持久化数据
- 定期清理无用镜像和容器

```bash
# 清理 Docker 资源
docker system prune -a
```

### 资源监控

部署完成后，可以使用以下命令监控资源使用：

```bash
# 查看 Docker 资源使用
docker stats

# 查看系统资源
htop
df -h
```

## 🔐 安全注意事项

1. **API Key 安全**
   - Secret 文件已设置为 600 权限
   - 不要提交到版本控制系统

2. **网络安全**
   - 确保防火墙规则正确配置
   - 只开放必要的端口

3. **容器安全**
   - 使用非 root 用户运行容器（如需要）
   - 定期更新基础镜像

## 📞 获取帮助

如果遇到问题，可以：

1. **查看日志**
   ```bash
   # 部署日志
   ./auto_deploy.sh 2>&1 | tee deploy.log
   
   # 服务日志
   docker-compose -f deployment/docker-compose.aliyun.yml logs -f
   ```

2. **运行诊断**
   ```bash
   ./quick_test.sh
   ```

3. **手动检查环境**
   ```bash
   # 检查 Docker
   docker --version
   docker info
   
   # 检查服务
   docker-compose -f deployment/docker-compose.aliyun.yml ps
   ```

## 🎉 部署成功验证

部署成功后，您应该能够：

1. **访问 MLflow UI**
   - URL: http://localhost:5000
   - 如果配置了远程访问，使用公网 IP

2. **查看服务状态**
   ```bash
   docker-compose -f deployment/docker-compose.aliyun.yml ps
   ```

3. **运行实验**
   ```bash
   docker-compose -f deployment/docker-compose.aliyun.yml run experiments python experiments/smoke_test.py
   ```

---

## 📝 更新记录

- **v1.0** (2026-02-06): 初始版本，支持阿里云环境自动部署
- **v1.1** (2026-02-06): 添加简化版 Dockerfile 支持
- **v1.2** (2026-02-06): 完善错误处理和日志记录

---

**祝您部署顺利！** 🚀
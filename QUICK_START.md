# 快速开始指南

## 📦 已创建的文件

### 1. Conda环境配置文件
- `environment.yml` - 完整依赖（推荐用于开发）
- `environment-minimal.yml` - 最小依赖（用于快速测试）

### 2. 环境配置指南
- `ENVIRONMENT_GUIDE.md` - 详细的环境配置说明

### 3. 环境检查脚本
- `check_environment.py` - 自动检查当前环境

---

## 🚀 快速开始（3步）

### 方法1: Conda环境（推荐）

#### 步骤1: 安装Conda
访问 https://docs.conda.io/en/latest/miniconda.html 下载并安装Miniconda

#### 步骤2: 创建环境
```bash
# 使用完整配置
conda env create -f environment.yml

# 或使用最小配置
conda env create -f environment-minimal.yml
```

#### 步骤3: 激活环境
```bash
conda activate chunking-validator
```

#### 步骤4: 验证安装
```bash
python check_environment.py
```

### 方法2: venv虚拟环境

#### 步骤1: 创建虚拟环境
```bash
python -m venv venv
```

#### 步骤2: 激活虚拟环境
```bash
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

#### 步骤3: 安装依赖
```bash
# 升级pip
python -m pip install --upgrade pip

# 安装核心依赖（快速测试）
pip install numpy tqdm

# 或安装全部依赖
pip install -r requirements.txt
```

#### 步骤4: 验证安装
```bash
python check_environment.py
```

---

## ✅ 环境检查结果

运行 `python check_environment.py` 后，您应该看到：

```
============================================================
Check Summary
============================================================
Python version: [OK]
Core dependencies: [OK] All installed
Optional dependencies: [OK] All installed (or [PARTIAL] Partially installed)
Conda: [OK] Available
venv: [OK] Available
Disk space: [OK] Sufficient
```

---

## 🧪 测试项目

### 运行单元测试
```bash
python tests/test_chunkers.py
```

预期输出：
```
============================================================
Running Chunker Tests
============================================================
[OK] Fixed-size chunker test passed
[OK] Recursive chunker test passed
[OK] Sliding window chunker test passed
[OK] Sentence chunker test passed
============================================================
All tests passed!
============================================================
```

### 运行原型演示
```bash
python experiments/prototype_demo.py
```

这会展示所有4种切分方法的效果。

---

## 📋 当前环境状态

根据检查结果，您的环境：
- ✅ Python 3.9.13 - **符合要求**
- ⚠️ 核心依赖: 5/6 已安装
- ⚠️ 可选依赖: 1/10 已安装
- ❌ Conda - 未安装
- ✅ venv - 可用
- ✅ 磁盘空间: 39.0 GB - **充足**

---

## 🎯 推荐操作

### 选项1: 最小安装（最快）
只需2分钟：
```bash
pip install numpy tqdm pytest
```
然后运行：
```bash
python tests/test_chunkers.py
python experiments/prototype_demo.py
```

### 选项2: 完整安装（推荐用于开发）
需安装Conda，然后：
```bash
conda env create -f environment-minimal.yml
conda activate chunking-validator
```

### 选项3: 使用当前环境+补充依赖
在现有环境中添加缺失的包：
```bash
pip install pytest
pip install langchain sentence-transformers beir rank-bm25
pip install nltk spacy hydra-core omegaconf plotly
```

---

## 🔧 常见问题

### Q1: 我需要安装Conda吗？
**A**: 不是必须的。您可以使用venv。但Conda在管理复杂依赖（如PyTorch）方面更方便。

### Q2: 安装需要多长时间？
**A**: 
- 最小安装: 2-5分钟
- 完整安装: 5-10分钟

### Q3: 我可以跳过某些依赖吗？
**A**: 
- 运行原型演示: 只需要 numpy, tqdm
- 运行单元测试: numpy, tqdm, pytest
- 完整BEIR评价: 需要所有依赖

### Q4: 磁盘空间不足怎么办？
**A**: 
- 使用 `environment-minimal.yml`
- 清理conda缓存: `conda clean --all`
- 使用外部存储

### Q5: Windows下安装失败？
**A**: 
- 确保是PowerShell
- 以管理员身份运行
- 检查Visual C++ Redistributable

---

## 📚 详细文档

- **README.md** - 项目概述
- **PROJECT_REQUIREMENTS.md** - 完整需求文档
- **ENVIRONMENT_GUIDE.md** - 详细环境配置指南
- **PROTOTYPE_SUMMARY.md** - 原型总结和后续计划

---

## 🎉 开始使用

环境配置完成后，您可以：

1. 运行原型演示查看切分效果
2. 阅读文档了解项目设计
3. 根据需求开始开发或使用

祝您使用愉快！🚀

---

*最后更新: 2026-01-26*
*文档版本: 1.0*

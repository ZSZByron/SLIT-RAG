# Text Chunking Validator - 环境配置指南

## 📦 环境配置方式

本项目提供3种环境配置方式：

### 方式1: Conda环境（推荐）
适合大多数用户，易于管理依赖

### 方式2: venv虚拟环境
轻量级，Python原生支持

### 方式3: 系统级安装
不推荐，可能与系统其他包冲突

---

## 🚀 方式1: Conda环境（推荐）

### 1.1 创建环境

```bash
# 使用完整的environment.yml文件
conda env create -f environment.yml

# 或者使用最小版本（仅核心功能）
conda env create -f environment-minimal.yml
```

### 1.2 激活环境

```bash
# Windows
conda activate chunking-validator

# Linux/macOS
source activate chunking-validator
```

### 1.3 验证安装

```bash
# 检查Python版本
python --version
# 应该显示: Python 3.9.x

# 检查关键包
python -c "import langchain, sentence_transformers, beir; print('✅ 核心包安装成功')"

# 运行测试
python tests/test_chunkers.py
```

### 1.4 常用Conda命令

```bash
# 列出所有环境
conda env list

# 查看环境详情
conda info --envs

# 更新环境
conda env update -f environment.yml --prune

# 导出当前环境
conda env export > my-environment.yml

# 删除环境（谨慎使用）
conda env remove -n chunking-validator

# 退出环境
conda deactivate
```

---

## 💻 方式2: venv虚拟环境

### 2.1 创建虚拟环境

```bash
# Windows
python -m venv venv

# Linux/macOS
python3.9 -m venv venv
```

### 2.2 激活虚拟环境

```bash
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 2.3 升级pip和安装依赖

```bash
# 升级pip
python -m pip install --upgrade pip

# 安装核心依赖
pip install -r requirements.txt

# 或者分步安装
pip install langchain sentence-transformers beir rank-bm25
pip install numpy pandas scipy matplotlib tqdm pytest
```

### 2.4 验证安装

```bash
# 运行测试
python tests/test_chunkers.py

# 运行演示
python experiments/prototype_demo.py
```

### 2.5 退出虚拟环境

```bash
deactivate
```

---

## ⚡ 快速安装（最小依赖）

如果只想快速测试原型，可以只安装核心依赖：

### 快速安装命令

```bash
# Conda方式
conda create -n chunking-minimal python=3.9 -y
conda activate chunking-minimal
pip install numpy tqdm

# venv方式
python -m venv venv
venv\Scripts\activate  # Windows
pip install numpy tqdm
```

### 验证最小安装

```python
from src.chunkers import FixedSizeChunker

config = {'chunk_size': 256, 'chunk_overlap': 0.1, 'doc_id': 'test'}
chunker = FixedSizeChunker(config)
text = "This is a test. " * 100
chunks = chunker.chunk(text)
print(f"✓ 创建了 {len(chunks)} 个块")
```

---

## 🔧 环境变量配置（可选）

创建 `.env` 文件：

```bash
# .env
# API密钥（可选）
OPENAI_API_KEY=your_key_here
HF_TOKEN=your_huggingface_token

# 模型缓存目录
TRANSFORMERS_CACHE=./cache/models

# BEIR数据集缓存
BEIR_CACHE=./datasets

# 日志级别
LOG_LEVEL=INFO
```

加载环境变量：

```python
from dotenv import load_dotenv
load_dotenv()

import os
api_key = os.getenv('OPENAI_API_KEY')
```

---

## 🐛 常见问题排查

### 问题1: Conda创建环境失败

**错误信息**:
```
CondaHTTPError: HTTP 000 CONNECTION FAILED
```

**解决方案**:
```bash
# 使用国内镜像
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --set show_channel_urls yes

# 然后重新创建环境
conda env create -f environment.yml
```

### 问题2: pip安装速度慢

**解决方案**:
```bash
# 使用国内pip镜像
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 或者临时使用
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### 问题3: spaCy安装失败

**错误信息**:
```
Failed building wheel for spacy
```

**解决方案**:
```bash
# 先安装Microsoft C++ Build Tools (Windows)
# 或使用预编译的wheel
pip install spacy==3.6.1 --no-binary spacy
python -m spacy download en_core_web_sm
```

### 问题4: sentence-transformers安装慢

**解决方案**:
```bash
# 预下载模型到本地目录
mkdir -p ./cache/models
export TRANSFORMERS_CACHE=./cache/models  # Linux/macOS
set TRANSFORMERS_CACHE=./cache/models   # Windows

# 然后安装
pip install sentence-transformers
```

### 问题5: PyTorch与CUDA版本不匹配

**解决方案**:
访问 https://pytorch.org/get-started/locally/ 选择正确的CUDA版本，然后在environment.yml中修改：
```yaml
- pytorch>=2.0.0 *cuda118*  # CUDA 11.8
```

---

## 📊 环境检查清单

安装完成后，检查以下项目：

- [ ] Python版本 >= 3.9
- [ ] conda/venv环境已激活
- [ ] 核心包已安装（langchain, sentence-transformers, beir）
- [ ] 可以运行 `python tests/test_chunkers.py` 无错误
- [ ] 可以运行 `python experiments/prototype_demo.py` 无错误
- [ ] NLTK数据已下载
- [ ] spaCy语言模型已安装（如使用）

---

## 🔄 环境迁移

### 导出当前环境

```bash
# Conda方式
conda env export > my-environment.yml

# venv方式
pip freeze > requirements-current.txt
```

### 在新机器上导入

```bash
# Conda方式
conda env create -f my-environment.yml

# venv方式
python -m venv venv
venv\Scripts\activate
pip install -r requirements-current.txt
```

---

## 📝 开发环境配置（可选）

如果需要开发和调试项目，建议安装以下工具：

```bash
# 代码格式化
pip install black isort

# 代码检查
pip install flake8 pylint

# 类型检查
pip install mypy

# 测试覆盖率
pip install pytest-cov
```

使用示例：
```bash
# 格式化代码
black src/ tests/

# 检查代码风格
flake8 src/

# 类型检查
mypy src/
```

---

## 🎯 推荐工作流

1. **初次设置**（一次性）
   ```bash
   conda env create -f environment.yml
   conda activate chunking-validator
   python -c "import nltk; nltk.download('punkt')"
   ```

2. **日常开发**
   ```bash
   conda activate chunking-validator
   cd text-chunking-validator
   python experiments/prototype_demo.py
   ```

3. **退出环境**
   ```bash
   conda deactivate
   ```

---

## 📞 获取帮助

如果遇到问题：
1. 查看项目文档: README.md, PROJECT_REQUIREMENTS.md
2. 查看原型总结: PROTOTYPE_SUMMARY.md
3. 在GitHub创建issue

---

**最后更新**: 2026-01-26
**文档版本**: 1.0

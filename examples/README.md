# 示例目录

本目录包含演示如何使用文本切分验证系统的实用示例。

## 📁 文件

-   **`complete_demo.py`** - 所有模块的完整演示
-   **`beir_evaluation.py`** - BEIR数据集评估示例
-   **`advanced_usage.py`** - 高级用法示例（计划中）
-   **`custom_dataset.py`** - 自定义数据集使用示例（计划中）

## 🚀 运行示例

### 基础示例（1-2分钟）

```bash
# 运行完整演示（展示所有模块）
python examples/complete_demo.py

# 运行BEIR评估（需要完整依赖）
python experiments/beir_evaluation.py
```

### 先决条件

-   **基础演示**：只需Python 3.9+，无额外要求
-   **BEIR评估**：安装依赖 `pip install beir sentence-transformers rank-bm25`

## 📋 示例类别

### 1. **模块演示**
展示单个模块的用法：
- 文本预处理工具
- 所有4种切分方法
- 相似度计算
- 元数据提取

### 2. **集成示例**
展示如何组合模块：
- 切分 + 检索流水线
- BEIR数据集评估
- 多切分器比较

### 3. **评估示例**
展示如何运行实验：
- 单数据集评估
- 多切分器对比
- 结果分析与可视化

## 📊 预期输出

### `complete_demo.py` 输出
```
============================================================
文本切分验证器 - 完整用法示例
============================================================

1. 文本预处理演示
============================================================
原始文本长度: 1024
清理后长度: 1020
...
```

### `beir_evaluation.py` 输出
```
============================================================
文本切分验证系统 - BEIR评估实验
============================================================
✅ 所有依赖已安装

请选择运行模式:
1. 单个数据集评估（快速）
2. 多切分器对比（较慢）
3. 两者都运行
```

## 🎯 学习路径

### 初学者
1. 从 `complete_demo.py` 开始，了解所有模块
2. 阅读README.md以了解架构概述
3. 使用 `python tests/test_chunkers.py` 运行单元测试

### 实践者
1. 使用SciFact数据集运行 `beir_evaluation.py`
2. 尝试不同的切分器参数
3. 在多个数据集中比较结果

### 研究者
1. 修改 `beir_evaluation.py` 以进行自定义实验
2. 通过扩展BaseChunker添加新的切分器
3. 贡献新的评估指标

## 🔧 自定义

### 添加你自己的文本
```python
# 替换 complete_demo.py 中的 SAMPLE_TEXT
YOUR_TEXT = "你的文档内容在这里..."
```

### 更改参数
```python
# 修改切分器配置
chunker_configs = {
    'custom': {
        'chunker_type': 'fixed_size',
        'config': {'chunk_size': 1024, 'chunk_overlap': 0.2}
    }
}
```

### 添加新数据集
```python
# 扩展 beir_evaluation.py 中的 datasets_to_test
datasets_to_test = ['scifact', 'scidocs', 'nq']
```

## 📈 性能提示

1.  **从小开始**：从SciFact数据集（约5MB）开始
2.  **使用缓存**：结果会自动缓存
3.  **批量处理**：一起处理多个查询
4.  **GPU加速**：使用支持CUDA的sentence-transformers

## 🚨 常见问题

### 问题：缺少依赖
```
❌ 缺少以下依赖:
  - beir
```
**解决方案**：`pip install beir sentence-transformers rank-bm25`

### 问题：性能缓慢
**解决方案**：
- 使用更小的数据集进行测试
- 减小切分大小
- 使用CPU优化的嵌入模型

### 问题：内存错误
**解决方案**：
- 分批处理数据集
- 使用流式评估
- 增加系统内存

## 📚 延伸阅读

-   **README.md** - 项目概述
-   **PROJECT_REQUIREMENTS.md** - 详细需求
-   **ENVIRONMENT_GUIDE.md** - 环境设置
-   **QUICK_START.md** - 快速开始指南

---

## 🤝 贡献

贡献新示例：

1.  创建一个具有描述性名称的新文件
2.  遵循现有的代码结构
3.  添加全面的注释
4.  更新此README文件
5.  彻底测试你的示例

---

**示例版本**: 1.0  
**最后更新**: 2026-01-26  
**维护者**: AI助手
# 测试套件说明

本目录包含文本切分验证系统的完整测试套件。

## 测试文件

### 1. `test_chunk_to_doc_mapping.py` - 单元测试
测试块到文档映射功能的核心逻辑。

**测试内容:**
- 基本的块到文档映射
- 多查询的映射处理
- 边界情况处理
- 块ID提取逻辑

**运行方式:**
```bash
cd test
python test_chunk_to_doc_mapping.py
```

**特点:**
- 快速执行（秒级）
- 不需要外部依赖
- 不需要下载数据集
- 适合开发过程中频繁运行

### 2. `test_beir_evaluation.py` - 集成测试
测试完整的BEIR评估流程。

**测试内容:**
- 完整评估流程（scifact数据集）
- 有/无映射功能对比
- 调试输出和结果保存

**运行方式:**
```bash
cd test
python test_beir_evaluation.py
```

**注意:**
- 需要安装完整依赖（beir, sentence-transformers, rank-bm25）
- 首次运行会下载BEIR数据集（约几十MB）
- 执行时间较长（几分钟）
- 会生成测试结果文件 `test_evaluation_results.json`

### 3. `run_all_tests.py` - 测试运行器
交互式测试运行器，可以方便地选择和运行测试。

**运行方式:**
```bash
cd test
python run_all_tests.py
```

**功能:**
- 交互式菜单选择测试
- 运行单个或全部测试套件
- 显示详细的测试结果汇总
- 测试结果状态指示

## 快速开始

### 1. 运行单元测试（推荐首先运行）
```bash
python test/test_chunk_to_doc_mapping.py
```

### 2. 运行集成测试
```bash
python test/test_beir_evaluation.py
```

### 3. 使用测试运行器
```bash
python test/run_all_tests.py
```

## 修复说明

本次修复解决了BEIR评估中所有指标为零的问题：

### 问题根源
- 块级检索结果使用ID格式：`doc123_0`, `doc123_1`, ...
- BEIR相关性判断(qrels)使用文档级ID：`doc123`
- ID不匹配导致评估时找不到相关文档

### 解决方案
在`BEIREvaluator`类中添加了：
1. **新方法** `_map_chunk_results_to_docs()`: 将块级结果映射到文档级
2. **新参数** `use_chunk_mapping`: 可选择启用/禁用映射（默认启用）
3. **自动转换**: 在评估前自动将块级分数聚合为文档级分数

### 核心逻辑
```python
# 从块ID提取文档ID: "doc123_0" -> "doc123"
original_doc_id = chunk_id.rsplit('_', 1)[0]

# 使用同一文档所有块中的最高分
doc_scores[original_doc_id] = max(doc_scores[original_doc_id], chunk_score)
```

## 测试结果示例

运行单元测试后，你应该看到类似输出：
```
✅ 测试通过: 块到文档映射功能正常
   - 块级结果: 5 个块
   - 文档级结果: 3 个文档
   - doc123分数: 0.95 (来自2个块)
   - doc789分数: 0.82 (来自2个块)
```

运行集成测试后，评估指标应该不再是零：
```
NDCG@10: 0.xxxx (非零值)
Recall@10: 0.xxxx (非零值)
```

## 依赖要求

### 单元测试
- Python标准库
- 项目源码

### 集成测试
- beir
- sentence-transformers
- rank-bm25
- scikit-learn
- numpy

## 故障排除

### 问题1: 单元测试失败
- 检查是否在项目根目录运行
- 确保源码路径正确

### 问题2: 集成测试失败
- 检查是否安装了所有依赖
- 确保网络连接正常（需要下载BEIR数据集）
- 查看详细错误信息

### 问题3: 评估结果仍为零
- 检查是否启用了`use_chunk_mapping=True`
- 确认块ID格式正确（包含下划线和序号）
- 查看调试输出了解详细过程

## 贡献

添加新测试时，请：
1. 遵循现有测试文件命名规范
2. 包含清晰的测试文档
3. 提供详细的输出信息
4. 更新本README文件

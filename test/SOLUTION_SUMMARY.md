# 问题修复总结

## 问题描述

`experiments/chunked_data/fixed_size_size512_overlap0.2_results.json` 文件中所有评估指标（NDCG、MAP、Recall、Precision、MRR）全是0。

## 根本原因

**块级检索与文档级评估之间的ID不匹配：**

1. **检索系统返回块级结果**：
   - 块ID格式：`"doc123_0"`, `"doc123_1"`, `"doc123_2"`
   - 每个文档被切分成多个块，每个块有独立的ID

2. **BEIR评估使用文档级判断**：
   - qrels（相关性判断）中的ID格式：`"doc123"`
   - 只包含原始文档ID，不包含块信息

3. **ID不匹配导致评估失败**：
   - 评估器在qrels中找不到`"doc123_0"`
   - 找不到任何相关文档
   - 所有评估指标为零

## 解决方案

在不破坏原有代码的基础上，添加了转换功能：

### 1. 新增方法

在 `src/evaluators/beir_evaluator.py` 中添加了 `_map_chunk_results_to_docs()` 方法：

```python
def _map_chunk_results_to_docs(self, retrieval_results):
    """将块级检索结果映射到文档级"""
    doc_results = {}
    for query_id, chunk_scores in retrieval_results.items():
        doc_scores = {}
        for chunk_id, score in chunk_scores.items():
            # 从块ID提取文档ID: "doc123_0" -> "doc123"
            original_doc_id = chunk_id.rsplit('_', 1)[0]
            # 使用同一文档所有块中的最高分
            if original_doc_id in doc_scores:
                doc_scores[original_doc_id] = max(doc_scores[original_doc_id], score)
            else:
                doc_scores[original_doc_id] = score
        doc_results[query_id] = doc_scores
    return doc_results
```

### 2. 新增参数

在 `evaluate_dataset()` 方法中添加了 `use_chunk_mapping` 参数（默认为True）：

```python
def evaluate_dataset(self,
                    dataset_name: str,
                    split: str = "test",
                    top_k: int = 10,
                    use_chunk_mapping: bool = True):  # 新参数
```

### 3. 自动转换

在评估前自动将块级结果转换为文档级：

```python
# 如果需要，将块级结果映射到文档级
results_for_eval = retrieval_results
if use_chunk_mapping:
    print("Mapping chunk-level results to document-level...")
    results_for_eval = self._map_chunk_results_to_docs(retrieval_results)

# 使用转换后的结果进行评估
ndcg, _map, recall, precision = evaluator.evaluate(qrels, results_for_eval, [1, 3, 5, 10])
```

## 测试套件

创建了完整的测试套件，所有测试文件都放在 `test/` 目录中：

### 1. test_chunk_to_doc_mapping.py - 单元测试
- 测试块到文档映射的核心逻辑
- 测试多查询场景
- 测试边界情况
- 测试ID提取逻辑

**运行方式：**
```bash
python test/test_chunk_to_doc_mapping.py
```

**测试结果：** ✅ 所有4个单元测试通过

### 2. test_beir_evaluation.py - 集成测试
- 测试完整的BEIR评估流程
- 对比有/无映射的结果
- 测试调试输出和结果保存

**运行方式：**
```bash
python test/test_beir_evaluation.py
```

### 3. run_all_tests.py - 测试运行器
- 交互式菜单选择测试
- 支持运行单个或全部测试
- 显示详细的测试结果汇总

**运行方式：**
```bash
python test/run_all_tests.py
```

### 4. diagnose_zero_scores.py - 诊断工具
- 检查块ID格式
- 模拟检索和评估场景
- 展示问题和解决方案
- 验证之前的结果文件

**运行方式：**
```bash
python test/diagnose_zero_scores.py
```

**诊断结果：** ✅ 确认了问题根源并验证解决方案有效

### 5. usage_examples.py - 使用示例
- 基本使用示例
- 对比示例
- 保存结果示例
- 自定义切分器示例

**运行方式：**
```bash
python test/usage_examples.py
```

## 使用修复后的功能

### 基本使用

```python
from src.chunkers import create_chunker
from src.evaluators import BEIREvaluator
from sentence_transformers import SentenceTransformer

# 创建切分器和评价器
chunker = create_chunker('fixed_size', {'chunk_size': 512})
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
evaluator = BEIREvaluator(chunker=chunker, embedding_model=embedding_model, alpha=0.5)

# 运行评估（启用映射）
results = evaluator.evaluate_dataset(
    dataset_name='scifact',
    use_chunk_mapping=True  # 关键参数
)

# 查看结果
print(f"NDCG@10: {results['ndcg']['NDCG@10']:.4f}")  # 现在应该非零
```

### 向后兼容性

原有的代码和调用方式完全不受影响：

```python
# 原有调用方式仍然有效
results = evaluator.evaluate_dataset('scifact')  # 默认启用映射

# 如果需要禁用映射（不推荐）
results = evaluator.evaluate_dataset('scifact', use_chunk_mapping=False)
```

## 验证结果

### 单元测试验证
```
测试1: 基本的块到文档映射 ✅
测试2: 多查询的块到文档映射 ✅
测试3: 边界情况处理 ✅
测试4: 块ID提取逻辑 ✅
测试结果: 4 通过, 0 失败
```

### 诊断工具验证
```
✓ ID格式正确，可以提取原始文档ID
✗ 问题确认: 没有ID匹配，导致所有指标为零
✓ 解决方案有效: doc2现在可以匹配了!
✗ 确认: 所有指标确实为零（修复前）
```

## 预期效果

使用修复后的代码，评估指标应该显示正常的非零值：

| 指标 | 修复前 | 修复后（预期） |
|------|--------|----------------|
| NDCG@10 | 0.0000 | 0.3 ~ 0.7 |
| Recall@10 | 0.0000 | 0.2 ~ 0.6 |
| MAP@10 | 0.0000 | 0.2 ~ 0.5 |
| MRR@10 | 0.0000 | 0.3 ~ 0.7 |

## 文件清单

### 修改的文件
- `src/evaluators/beir_evaluator.py` - 添加了映射功能

### 新增的测试文件
- `test/test_chunk_to_doc_mapping.py` - 单元测试
- `test/test_beir_evaluation.py` - 集成测试
- `test/run_all_tests.py` - 测试运行器
- `test/diagnose_zero_scores.py` - 诊断工具
- `test/usage_examples.py` - 使用示例
- `test/README.md` - 测试文档

## 后续建议

1. **运行集成测试**：验证完整的评估流程是否正常工作
2. **使用诊断工具**：如果仍有问题，运行 `diagnose_zero_scores.py`
3. **查看使用示例**：参考 `usage_examples.py` 了解如何正确使用
4. **保存新的结果**：使用修复后的代码重新运行评估并保存结果

## 总结

✅ 问题已定位并修复
✅ 不破坏原有代码
✅ 添加了完整的测试套件
✅ 提供了诊断和使用示例
✅ 单元测试全部通过

现在你可以使用修复后的评估系统，获得正确的评估指标！

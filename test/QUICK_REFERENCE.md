# 快速参考卡片

## 🎯 问题：评估指标全是零

**症状：** NDCG、MAP、Recall等所有指标都是0.0

**原因：** 块级检索ID（`doc123_0`）与文档级评估ID（`doc123`）不匹配

## ✅ 解决方案

### 方法1：使用修复后的评估器（推荐）

```python
from src.chunkers import create_chunker
from src.evaluators import BEIREvaluator
from sentence_transformers import SentenceTransformer

chunker = create_chunker('fixed_size', {'chunk_size': 512})
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
evaluator = BEIREvaluator(chunker=chunker, embedding_model=embedding_model, alpha=0.5)

# 启用块到文档映射
results = evaluator.evaluate_dataset(
    dataset_name='scifact',
    use_chunk_mapping=True  # ← 关键参数
)

print(f"NDCG@10: {results['ndcg']['NDCG@10']:.4f}")  # 现在应该非零
```

### 方法2：运行测试验证

```bash
# 单元测试（快速）
cd test
python test_chunk_to_doc_mapping.py

# 诊断工具
python diagnose_zero_scores.py

# 集成测试（较慢，需要下载BEIR数据）
python test_beir_evaluation.py
```

## 📋 测试文件列表

| 文件 | 用途 | 运行时间 |
|------|------|----------|
| `test_chunk_to_doc_mapping.py` | 单元测试 | 秒级 |
| `test_beir_evaluation.py` | 集成测试 | 分钟级 |
| `run_all_tests.py` | 测试运行器 | 可选 |
| `diagnose_zero_scores.py` | 诊断工具 | 秒级 |
| `usage_examples.py` | 使用示例 | 秒级 |

## 🔧 修改的文件

- `src/evaluators/beir_evaluator.py`
  - 新增方法：`_map_chunk_results_to_docs()`
  - 新增参数：`use_chunk_mapping=True`
  - 自动转换块级结果为文档级

## 📊 预期结果

| 指标 | 修复前 | 修复后 |
|------|--------|--------|
| NDCG@10 | 0.0000 | 0.3~0.7 |
| Recall@10 | 0.0000 | 0.2~0.6 |
| MAP@10 | 0.0000 | 0.2~0.5 |

## 🚀 快速命令

```bash
# 运行所有单元测试
python test/test_chunk_to_doc_mapping.py

# 运行诊断工具
python test/diagnose_zero_scores.py

# 查看使用示例
python test/usage_examples.py

# 交互式测试菜单
python test/run_all_tests.py
```

## 📖 详细文档

- `test/README.md` - 测试套件详细说明
- `test/SOLUTION_SUMMARY.md` - 完整解决方案总结

## ⚠️ 注意事项

1. **始终使用 `use_chunk_mapping=True`**
2. 如果仍然得到零分，运行诊断工具检查
3. 集成测试需要网络连接（下载BEIR数据集）
4. 单元测试可以离线运行

## 🎉 验证成功

运行单元测试后应该看到：
```
✅ 测试通过: 块到文档映射功能正常
测试结果: 4 通过, 0 失败
```

运行诊断工具后应该看到：
```
✓ 解决方案有效: doc2现在可以匹配了!
评估指标将不再是零
```

"""
Simple tests for chunkers
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chunkers import create_chunker


def test_fixed_size_chunker():
    """测试固定大小切分器"""
    text = "This is a test. " * 100
    
    config = {
        'chunk_size': 100,
        'chunk_overlap': 0.2,
        'doc_id': 'test_doc'
    }
    
    chunker = create_chunker('fixed_size', config)
    chunks = chunker.chunk(text)
    
    assert len(chunks) > 0, "Should create at least one chunk"
    assert all(len(chunk.content) <= 120 for chunk in chunks), "All chunks should be within size limit"
    print("[OK] Fixed-size chunker test passed")


def test_recursive_chunker():
    """测试递归切分器"""
    text = "Paragraph 1.\n\nParagraph 2.\nParagraph 3.\nSentence 4."
    
    config = {
        'chunk_size': 50,
        'chunk_overlap': 0.1,
        'doc_id': 'test_doc'
    }
    
    chunker = create_chunker('recursive', config)
    chunks = chunker.chunk(text)
    
    assert len(chunks) > 0, "Should create at least one chunk"
    assert len(chunks) >= 2, "Should split into multiple chunks for this text"
    print("[OK] Recursive chunker test passed")


def test_sliding_window_chunker():
    """测试滑动窗口切分器"""
    text = "A" * 500
    
    config = {
        'window_size': 100,
        'stride': 50,
        'doc_id': 'test_doc'
    }
    
    chunker = create_chunker('sliding_window', config)
    chunks = chunker.chunk(text)
    
    assert len(chunks) > 1, "Should create multiple chunks"
    assert chunks[0].start_idx == 0, "First chunk should start at 0"
    assert chunks[1].start_idx == 50, "Second chunk should start at stride"
    print("[OK] Sliding window chunker test passed")


def test_sentence_chunker():
    """测试句子切分器"""
    text = "Sentence one. Sentence two. Sentence three. Sentence four."
    
    config = {
        'max_sentences': 2,
        'min_sentences': 1,
        'doc_id': 'test_doc'
    }
    
    chunker = create_chunker('sentence', config)
    chunks = chunker.chunk(text)
    
    assert len(chunks) > 0, "Should create at least one chunk"
    assert len(chunks) >= 2, "Should create at least 2 chunks for this text"
    print("[OK] Sentence chunker test passed")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Running Chunker Tests")
    print("="*60 + "\n")
    
    test_fixed_size_chunker()
    test_recursive_chunker()
    test_sliding_window_chunker()
    test_sentence_chunker()
    
    print("\n" + "="*60)
    print("All tests passed!")
    print("="*60 + "\n")
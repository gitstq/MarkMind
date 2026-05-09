"""
测试MarkdownAnalyzer模块
"""

import pytest
from markmind.analyzer import MarkdownAnalyzer


class TestMarkdownAnalyzer:
    """测试MarkdownAnalyzer类"""
    
    @pytest.fixture
    def analyzer(self):
        return MarkdownAnalyzer()
    
    def test_basic_statistics(self, analyzer):
        """测试基础统计"""
        content = "# Title\n\nThis is a paragraph.\n\n```python\nprint('hello')\n```"
        stats = analyzer._basic_statistics(content)
        
        assert stats['total_lines'] > 0
        assert stats['total_chars'] > 0
        assert stats['code_lines'] >= 1
    
    def test_analyze_structure(self, analyzer):
        """测试结构分析"""
        content = "# H1\n## H2\n- item\n1. numbered"
        structure = analyzer._analyze_structure(content)
        
        assert structure['headings'] == 2
        assert structure['unordered_lists'] == 1
        assert structure['ordered_lists'] == 1
    
    def test_analyze_headings(self, analyzer):
        """测试标题分析"""
        content = "# Title 1\n## Title 2\n### Title 3"
        headings = analyzer._analyze_headings(content)
        
        assert len(headings) == 3
        assert headings[0]['level'] == 1
        assert headings[0]['text'] == 'Title 1'
    
    def test_analyze_links(self, analyzer):
        """测试链接分析"""
        content = "[link](http://example.com) ![img](image.png)"
        links = analyzer._analyze_links(content)
        
        assert links['total_links'] == 1
        assert links['total_images'] == 1
    
    def test_quality_score(self, analyzer):
        """测试质量评分"""
        content = "# Good Document\n\nThis is well formatted."
        quality = analyzer._calculate_quality_score(content)
        
        assert quality['score'] > 0
        assert quality['grade'] in ['A', 'B', 'C', 'D', 'F']
    
    def test_check_links(self, analyzer):
        """测试链接检查"""
        content = "[internal](#section) [external](http://example.com) [empty]()"
        result = analyzer.check_links(content)
        
        assert len(result['internal_links']) >= 1
        assert len(result['external_links']) >= 1
        assert len(result['empty_links']) == 1


if __name__ == '__main__':
    pytest.main([__file__])

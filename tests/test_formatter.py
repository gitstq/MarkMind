"""
测试MarkdownFormatter模块
"""

import pytest
from markmind.formatter import MarkdownFormatter


class TestMarkdownFormatter:
    """测试MarkdownFormatter类"""
    
    @pytest.fixture
    def formatter(self):
        return MarkdownFormatter()
    
    def test_normalize_headings(self, formatter):
        """测试标题规范化"""
        input_text = "##Title\n###   Another Title"
        result = formatter.format(input_text)
        assert "## Title" in result
        assert "### Another Title" in result
    
    def test_fix_list_indentation(self, formatter):
        """测试列表缩进修复"""
        input_text = "-item1\n* item2\n+item3"
        result = formatter.format(input_text)
        assert "- item1" in result
        assert "- item2" in result
        assert "- item3" in result
    
    def test_normalize_whitespace(self, formatter):
        """测试空白字符规范化"""
        input_text = "Line with trailing spaces   \nAnother line"
        result = formatter.format(input_text)
        assert not result.endswith(' ')
    
    def test_fix_line_breaks(self, formatter):
        """测试换行修复"""
        input_text = "Text\n# Heading\nMore text"
        result = formatter.format(input_text)
        # 标题前后应该有空行
        assert "\n\n# Heading" in result or result.startswith("# Heading")
    
    def test_smart_punctuation(self, formatter):
        """测试智能标点"""
        input_text = "中文English混合"
        result = formatter._smart_punctuation(input_text)
        assert "中文 English" in result
        assert "English 混合" in result
    
    def test_format_table(self, formatter):
        """测试表格格式化"""
        input_text = "|A|B|\n|-|-|\n|1|2|"
        result = formatter._format_tables(input_text)
        assert "| A | B |" in result
    
    def test_fix_common_issues(self, formatter):
        """测试常见问题修复"""
        input_text = "* item\n+ another"
        result, issues = formatter.fix_common_issues(input_text)
        assert len(issues) > 0
        assert "- item" in result


if __name__ == '__main__':
    pytest.main([__file__])

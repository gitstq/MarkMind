"""
测试MarkdownConverter模块
"""

import pytest
import json
from markmind.converter import MarkdownConverter


class TestMarkdownConverter:
    """测试MarkdownConverter类"""
    
    @pytest.fixture
    def converter(self):
        return MarkdownConverter()
    
    def test_to_html_headings(self, converter):
        """测试HTML标题转换"""
        content = "# Title\n## Subtitle"
        html = converter.to_html(content)
        
        assert "<h1 id=\"title\">Title</h1>" in html
        assert "<h2 id=\"subtitle\">Subtitle</h2>" in html
    
    def test_to_html_code(self, converter):
        """测试HTML代码转换"""
        content = "`inline code`"
        html = converter.to_html(content)
        
        assert "<code>inline code</code>" in html
    
    def test_to_html_emphasis(self, converter):
        """测试HTML强调转换"""
        content = "**bold** *italic*"
        html = converter.to_html(content)
        
        assert "<strong>bold</strong>" in html
        assert "<em>italic</em>" in html
    
    def test_to_html_links(self, converter):
        """测试HTML链接转换"""
        content = "[text](http://example.com)"
        html = converter.to_html(content)
        
        assert '<a href="http://example.com">text</a>' in html
    
    def test_to_html_images(self, converter):
        """测试HTML图片转换"""
        content = "![alt](image.png)"
        html = converter.to_html(content)
        
        assert '<img src="image.png" alt="alt">' in html
    
    def test_to_text(self, converter):
        """测试纯文本转换"""
        content = "# Title\n\nThis is **bold** text."
        text = converter.to_text(content)
        
        assert "#" not in text
        assert "**" not in text
        assert "Title" in text
        assert "bold" in text
    
    def test_generate_toc(self, converter):
        """测试目录生成"""
        content = "# Title\n## Section 1\n### Subsection"
        toc = converter.generate_toc(content)
        
        assert "## 目录" in toc
        assert "[Title](#title)" in toc
        assert "[Section 1](#section-1)" in toc
    
    def test_to_json(self, converter):
        """测试JSON转换"""
        content = "# Title\n\nContent here."
        json_str = converter.to_json(content)
        
        data = json.loads(json_str)
        assert 'metadata' in data
        assert 'headings' in data


if __name__ == '__main__':
    pytest.main([__file__])

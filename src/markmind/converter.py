"""
Markdown转换模块
提供Markdown到其他格式的转换功能
"""

import re
import json
from typing import Dict, Any, List, Optional
from html import escape


class MarkdownConverter:
    """
    Markdown转换器
    
    支持转换格式：
    - HTML
    - JSON（结构化数据）
    - TOC（目录）
    - 纯文本
    """
    
    def __init__(self):
        pass
    
    def convert(
        self,
        content: str,
        target_format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        转换Markdown到目标格式
        
        Args:
            content: Markdown内容
            target_format: 目标格式 (html, json, text, toc)
            options: 转换选项
            
        Returns:
            转换后的内容
        """
        options = options or {}
        
        if target_format.lower() == 'html':
            return self.to_html(content, options)
        elif target_format.lower() == 'json':
            return self.to_json(content, options)
        elif target_format.lower() == 'text':
            return self.to_text(content, options)
        elif target_format.lower() == 'toc':
            return self.generate_toc(content, options.get('max_depth', 6))
        else:
            raise ValueError(f"不支持的转换格式: {target_format}")
    
    def to_html(self, content: str, options: Optional[Dict[str, Any]] = None) -> str:
        """
        转换为HTML
        
        Args:
            content: Markdown内容
            options: 转换选项
            
        Returns:
            HTML内容
        """
        options = options or {}
        
        html = content
        
        # 转义HTML特殊字符（在代码块内）
        html = self._escape_code_blocks(html)
        
        # 转换标题
        html = self._convert_headings(html)
        
        # 转换代码块
        html = self._convert_code_blocks(html)
        
        # 转换行内代码
        html = self._convert_inline_code(html)
        
        # 转换粗体和斜体
        html = self._convert_emphasis(html)
        
        # 转换图片（必须在链接之前）
        html = self._convert_images(html)
        
        # 转换链接
        html = self._convert_links(html)
        
        # 转换列表
        html = self._convert_lists(html)
        
        # 转换表格
        html = self._convert_tables(html)
        
        # 转换引用
        html = self._convert_blockquotes(html)
        
        # 转换水平线
        html = self._convert_horizontal_rules(html)
        
        # 转换段落
        html = self._convert_paragraphs(html)
        
        # 包装HTML文档
        if options.get('full_document', False):
            html = self._wrap_document(html, options)
        
        return html
    
    def _escape_code_blocks(self, content: str) -> str:
        """转义代码块中的HTML特殊字符"""
        result = []
        in_code_block = False
        code_buffer = []
        
        for line in content.split('\n'):
            if line.strip().startswith('```'):
                if in_code_block:
                    # 结束代码块
                    code_content = '\n'.join(code_buffer)
                    result.append(f"<pre><code>{escape(code_content)}</code></pre>")
                    code_buffer = []
                    in_code_block = False
                else:
                    # 开始代码块
                    in_code_block = True
            elif in_code_block:
                code_buffer.append(line)
            else:
                result.append(line)
        
        # 处理未闭合的代码块
        if code_buffer:
            code_content = '\n'.join(code_buffer)
            result.append(f"<pre><code>{escape(code_content)}</code></pre>")
        
        return '\n'.join(result)
    
    def _convert_headings(self, content: str) -> str:
        """转换标题"""
        def replace_heading(match):
            hashes = match.group(1)
            text = match.group(2).strip()
            level = len(hashes)
            anchor = self._text_to_anchor(text)
            return f'<h{level} id="{anchor}">{text}</h{level}>'
        
        return re.sub(r'^(#{1,6})\s*(.+)$', replace_heading, content, flags=re.MULTILINE)
    
    def _convert_code_blocks(self, content: str) -> str:
        """转换代码块（已在_escape_code_blocks中处理）"""
        return content
    
    def _convert_inline_code(self, content: str) -> str:
        """转换行内代码"""
        def replace_code(match):
            code = match.group(1)
            return f'<code>{escape(code)}</code>'
        
        return re.sub(r'`([^`]+)`', replace_code, content)
    
    def _convert_emphasis(self, content: str) -> str:
        """转换粗体和斜体"""
        # 粗体 (**text** 或 __text__)
        content = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', content)
        content = re.sub(r'__([^_]+)__', r'<strong>\1</strong>', content)
        
        # 斜体 (*text* 或 _text_)
        content = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', content)
        content = re.sub(r'_([^_]+)_', r'<em>\1</em>', content)
        
        return content
    
    def _convert_links(self, content: str) -> str:
        """转换链接"""
        # 内联链接
        content = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', content)
        
        # 自动链接
        content = re.sub(r'<(https?://[^>]+)>', r'<a href="\1">\1</a>', content)
        
        return content
    
    def _convert_images(self, content: str) -> str:
        """转换图片"""
        return re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1">', content)
    
    def _convert_lists(self, content: str) -> str:
        """转换列表"""
        lines = content.split('\n')
        result = []
        in_ul = False
        in_ol = False
        
        for line in lines:
            ul_match = re.match(r'^[\s]*[-*+]\s+(.+)$', line)
            ol_match = re.match(r'^[\s]*\d+\.\s+(.+)$', line)
            
            if ul_match:
                if not in_ul:
                    if in_ol:
                        result.append('</ol>')
                        in_ol = False
                    result.append('<ul>')
                    in_ul = True
                result.append(f'<li>{ul_match.group(1)}</li>')
            elif ol_match:
                if not in_ol:
                    if in_ul:
                        result.append('</ul>')
                        in_ul = False
                    result.append('<ol>')
                    in_ol = True
                result.append(f'<li>{ol_match.group(1)}</li>')
            else:
                if in_ul:
                    result.append('</ul>')
                    in_ul = False
                if in_ol:
                    result.append('</ol>')
                    in_ol = False
                result.append(line)
        
        if in_ul:
            result.append('</ul>')
        if in_ol:
            result.append('</ol>')
        
        return '\n'.join(result)
    
    def _convert_tables(self, content: str) -> str:
        """转换表格"""
        lines = content.split('\n')
        result = []
        i = 0
        
        while i < len(lines):
            if '|' in lines[i]:
                # 收集表格行
                table_lines = []
                while i < len(lines) and '|' in lines[i]:
                    table_lines.append(lines[i])
                    i += 1
                
                if len(table_lines) >= 2:
                    html_table = self._convert_table_block(table_lines)
                    result.append(html_table)
            else:
                result.append(lines[i])
                i += 1
        
        return '\n'.join(result)
    
    def _convert_table_block(self, lines: List[str]) -> str:
        """转换表格块"""
        rows = []
        for line in lines:
            cells = [cell.strip() for cell in line.split('|')]
            if cells and not cells[0]:
                cells = cells[1:]
            if cells and not cells[-1]:
                cells = cells[:-1]
            if cells:
                rows.append(cells)
        
        if len(rows) < 2:
            return '\n'.join(lines)
        
        # 检查第二行是否为分隔行
        header = rows[0]
        if all(c in ':-|' for c in ''.join(rows[1])):
            body = rows[2:]
        else:
            body = rows[1:]
        
        html = ['<table>']
        
        # 表头
        html.append('<thead>')
        html.append('<tr>' + ''.join(f'<th>{cell}</th>' for cell in header) + '</tr>')
        html.append('</thead>')
        
        # 表体
        if body:
            html.append('<tbody>')
            for row in body:
                html.append('<tr>' + ''.join(f'<td>{cell}</td>' for cell in row) + '</tr>')
            html.append('</tbody>')
        
        html.append('</table>')
        
        return '\n'.join(html)
    
    def _convert_blockquotes(self, content: str) -> str:
        """转换引用"""
        lines = content.split('\n')
        result = []
        in_quote = False
        quote_lines = []
        
        for line in lines:
            if line.strip().startswith('>'):
                if not in_quote:
                    in_quote = True
                quote_lines.append(line.strip()[1:].strip())
            else:
                if in_quote:
                    quote_content = "\n".join(quote_lines)
                    result.append(f'<blockquote>\n{quote_content}\n</blockquote>')
                    quote_lines = []
                    in_quote = False
                result.append(line)
        
        if in_quote:
            quote_content = "\n".join(quote_lines)
            result.append(f'<blockquote>\n{quote_content}\n</blockquote>')
        
        return '\n'.join(result)
    
    def _convert_horizontal_rules(self, content: str) -> str:
        """转换水平线"""
        return re.sub(r'^[\s]*[-*_]{3,}[\s]*$', '<hr>', content, flags=re.MULTILINE)
    
    def _convert_paragraphs(self, content: str) -> str:
        """转换段落"""
        lines = content.split('\n')
        result = []
        paragraph = []
        
        for line in lines:
            stripped = line.strip()
            
            # 跳过空行和块级元素
            if (not stripped or
                stripped.startswith('<h') or
                stripped.startswith('<ul') or
                stripped.startswith('<ol') or
                stripped.startswith('<li') or
                stripped.startswith('<pre') or
                stripped.startswith('<blockquote') or
                stripped.startswith('<table') or
                stripped.startswith('<hr') or
                stripped.startswith('</')):
                
                if paragraph:
                    result.append(f'<p>{" ".join(paragraph)}</p>')
                    paragraph = []
                result.append(line)
            else:
                paragraph.append(stripped)
        
        if paragraph:
            result.append(f'<p>{" ".join(paragraph)}</p>')
        
        return '\n'.join(result)
    
    def _wrap_document(self, html: str, options: Dict[str, Any]) -> str:
        """包装为完整HTML文档"""
        title = options.get('title', 'MarkMind Export')
        css = options.get('css', '')
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; }}
        h1, h2, h3, h4, h5, h6 {{ margin-top: 24px; margin-bottom: 16px; }}
        code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: monospace; }}
        pre {{ background: #f4f4f4; padding: 16px; border-radius: 6px; overflow-x: auto; }}
        pre code {{ background: none; padding: 0; }}
        blockquote {{ border-left: 4px solid #ddd; margin: 0; padding-left: 16px; color: #666; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #f4f4f4; }}
        img {{ max-width: 100%; }}
        {css}
    </style>
</head>
<body>
{html}
</body>
</html>'''
    
    def to_json(self, content: str, options: Optional[Dict[str, Any]] = None) -> str:
        """
        转换为JSON结构化数据
        
        Args:
            content: Markdown内容
            options: 转换选项
            
        Returns:
            JSON字符串
        """
        options = options or {}
        
        data = {
            'metadata': {
                'title': self._extract_title(content),
                'word_count': len(content),
            },
            'headings': self._extract_headings(content),
            'sections': self._extract_sections(content),
            'links': self._extract_links(content),
            'images': self._extract_images(content),
            'code_blocks': self._extract_code_blocks(content),
        }
        
        return json.dumps(data, ensure_ascii=False, indent=2)
    
    def to_text(self, content: str, options: Optional[Dict[str, Any]] = None) -> str:
        """
        转换为纯文本
        
        Args:
            content: Markdown内容
            options: 转换选项
            
        Returns:
            纯文本内容
        """
        options = options or {}
        
        text = content
        
        # 移除代码块
        text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
        
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        
        # 移除Markdown标记
        text = re.sub(r'[#*`\[\]!()]', '', text)
        
        # 规范化空白
        text = re.sub(r'\n+', '\n', text)
        text = re.sub(r'  +', ' ', text)
        
        return text.strip()
    
    def generate_toc(self, content: str, max_depth: int = 6) -> str:
        """
        生成目录
        
        Args:
            content: Markdown内容
            max_depth: 最大标题层级
            
        Returns:
            目录Markdown内容
        """
        headings = []
        pattern = r'^(#{1,6})\s*(.+)$'
        
        for match in re.finditer(pattern, content, re.MULTILINE):
            level = len(match.group(1))
            if level > max_depth:
                continue
            text = match.group(2).strip()
            anchor = self._text_to_anchor(text)
            headings.append({'level': level, 'text': text, 'anchor': anchor})
        
        if not headings:
            return "<!-- 未检测到标题 -->"
        
        # 生成目录
        toc_lines = ['## 目录\n']
        
        for h in headings:
            indent = '  ' * (h['level'] - 1)
            toc_lines.append(f"{indent}- [{h['text']}](#{h['anchor']})")
        
        return '\n'.join(toc_lines)
    
    def _text_to_anchor(self, text: str) -> str:
        """将文本转换为锚点ID"""
        anchor = text.lower()
        anchor = re.sub(r'[^\w\s-]', '', anchor)
        anchor = re.sub(r'\s+', '-', anchor)
        return anchor.strip('-')
    
    def _extract_title(self, content: str) -> str:
        """提取标题"""
        match = re.search(r'^#\s*(.+)$', content, re.MULTILINE)
        return match.group(1).strip() if match else 'Untitled'
    
    def _extract_headings(self, content: str) -> List[Dict[str, Any]]:
        """提取所有标题"""
        headings = []
        pattern = r'^(#{1,6})\s*(.+)$'
        
        for match in re.finditer(pattern, content, re.MULTILINE):
            headings.append({
                'level': len(match.group(1)),
                'text': match.group(2).strip(),
            })
        
        return headings
    
    def _extract_sections(self, content: str) -> List[Dict[str, Any]]:
        """提取章节内容"""
        sections = []
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            heading_match = re.match(r'^(#{1,6})\s*(.+)$', line)
            
            if heading_match:
                if current_section:
                    current_section['content'] = '\n'.join(current_content).strip()
                    sections.append(current_section)
                
                current_section = {
                    'level': len(heading_match.group(1)),
                    'title': heading_match.group(2).strip(),
                    'content': '',
                }
                current_content = []
            elif current_section:
                current_content.append(line)
        
        if current_section:
            current_section['content'] = '\n'.join(current_content).strip()
            sections.append(current_section)
        
        return sections
    
    def _extract_links(self, content: str) -> List[Dict[str, str]]:
        """提取链接"""
        links = []
        for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', content):
            links.append({
                'text': match.group(1),
                'url': match.group(2),
            })
        return links
    
    def _extract_images(self, content: str) -> List[Dict[str, str]]:
        """提取图片"""
        images = []
        for match in re.finditer(r'!\[([^\]]*)\]\(([^)]+)\)', content):
            images.append({
                'alt': match.group(1),
                'url': match.group(2),
            })
        return images
    
    def _extract_code_blocks(self, content: str) -> List[Dict[str, Any]]:
        """提取代码块"""
        code_blocks = []
        pattern = r'```(\w*)\n(.*?)```'
        
        for match in re.finditer(pattern, content, re.DOTALL):
            code_blocks.append({
                'language': match.group(1) or 'text',
                'code': match.group(2),
            })
        
        return code_blocks

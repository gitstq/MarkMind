"""
Markdown格式化模块
提供Markdown文档的美化、规范化功能
"""

import re
from typing import Dict, Any, List, Tuple


class MarkdownFormatter:
    """
    Markdown格式化器
    
    提供以下功能：
    - 规范化标题层级
    - 统一列表格式
    - 优化代码块
    - 修复常见格式问题
    - 智能排版优化
    """
    
    def __init__(self):
        self.rules = self._init_rules()
    
    def _init_rules(self) -> Dict[str, Any]:
        """初始化格式化规则"""
        return {
            'normalize_headings': True,
            'fix_list_indentation': True,
            'optimize_code_blocks': True,
            'fix_line_breaks': True,
            'normalize_whitespace': True,
            'smart_punctuation': True,
            'table_formatting': True,
        }
    
    def format(self, content: str, options: Dict[str, Any] = None) -> str:
        """
        格式化Markdown内容
        
        Args:
            content: 原始Markdown内容
            options: 格式化选项
            
        Returns:
            格式化后的内容
        """
        if options is None:
            options = {}
        
        # 合并选项
        config = {**self.rules, **options}
        
        result = content
        
        # 1. 规范化空白字符
        if config.get('normalize_whitespace', True):
            result = self._normalize_whitespace(result)
        
        # 2. 规范化标题
        if config.get('normalize_headings', True):
            result = self._normalize_headings(result)
        
        # 3. 修复列表缩进
        if config.get('fix_list_indentation', True):
            result = self._fix_list_indentation(result)
        
        # 4. 优化代码块
        if config.get('optimize_code_blocks', True):
            result = self._optimize_code_blocks(result)
        
        # 5. 修复换行
        if config.get('fix_line_breaks', True):
            result = self._fix_line_breaks(result)
        
        # 6. 智能标点
        if config.get('smart_punctuation', True):
            result = self._smart_punctuation(result)
        
        # 7. 格式化表格
        if config.get('table_formatting', True):
            result = self._format_tables(result)
        
        return result.strip()
    
    def _normalize_whitespace(self, content: str) -> str:
        """规范化空白字符"""
        # 移除行尾空白
        lines = [line.rstrip() for line in content.split('\n')]
        return '\n'.join(lines)
    
    def _normalize_headings(self, content: str) -> str:
        """规范化标题"""
        lines = content.split('\n')
        result = []
        
        for line in lines:
            # 统一ATX标题格式 (# 标题)
            match = re.match(r'^(#{1,6})\s*(.+?)$', line.strip())
            if match:
                hashes, title = match.groups()
                # 确保#后有一个空格
                line = f"{hashes} {title.strip()}"
            
            # 转换Setext标题为ATX格式
            if len(result) >= 1:
                prev_line = result[-1].strip()
                if line.strip() and all(c == '=' for c in line.strip()) and prev_line:
                    # H1
                    result[-1] = f"# {prev_line}"
                    line = ""
                elif line.strip() and all(c == '-' for c in line.strip()) and prev_line:
                    # H2
                    result[-1] = f"## {prev_line}"
                    line = ""
            
            result.append(line)
        
        return '\n'.join(result)
    
    def _fix_list_indentation(self, content: str) -> str:
        """修复列表缩进"""
        lines = content.split('\n')
        result = []
        in_code_block = False
        
        for line in lines:
            # 检测代码块
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                result.append(line)
                continue
            
            if in_code_block:
                result.append(line)
                continue
            
            # 修复无序列表 - 统一使用 -
            if re.match(r'^[\s]*[-*+][^\s]', line):
                line = re.sub(r'^(\s*)([-*+])([^\s])', r'\1- \3', line)
            # 修复已经是正确格式的列表，统一标记
            elif re.match(r'^[\s]*\*\s', line):
                line = re.sub(r'^(\s*)\*\s', r'\1- ', line)
            elif re.match(r'^[\s]*\+\s', line):
                line = re.sub(r'^(\s*)\+\s', r'\1- ', line)
            
            # 修复有序列表
            if re.match(r'^[\s]*\d+\.[^\s]', line):
                line = re.sub(r'^(\s*)(\d+\.)([^\s])', r'\1\2 \3', line)
            
            result.append(line)
        
        return '\n'.join(result)
    
    def _optimize_code_blocks(self, content: str) -> str:
        """优化代码块"""
        # 确保代码块语言标识小写
        pattern = r'^```(\w+)'
        
        def lower_lang(match):
            return f"```{match.group(1).lower()}"
        
        lines = content.split('\n')
        result = []
        
        for line in lines:
            if line.strip().startswith('```') and len(line.strip()) > 3:
                line = re.sub(pattern, lower_lang, line.strip())
            result.append(line)
        
        return '\n'.join(result)
    
    def _fix_line_breaks(self, content: str) -> str:
        """修复换行"""
        # 确保标题前后有空行
        content = re.sub(r'([^\n])\n(#{1,6}\s)', r'\1\n\n\2', content)
        content = re.sub(r'(#{1,6}\s.+?)\n([^\n#])', r'\1\n\n\2', content)
        
        # 确保代码块前后有空行
        content = re.sub(r'([^\n])\n(```)', r'\1\n\n\2', content)
        content = re.sub(r'(```[^\n]*)\n([^`\n])', r'\1\n\n\2', content)
        
        # 移除多余空行
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content
    
    def _smart_punctuation(self, content: str) -> str:
        """智能标点处理"""
        # 中英文之间添加空格
        content = re.sub(r'([\u4e00-\u9fa5])([a-zA-Z0-9])', r'\1 \2', content)
        content = re.sub(r'([a-zA-Z0-9])([\u4e00-\u9fa5])', r'\1 \2', content)
        
        # 修复多个连续空格
        content = re.sub(r'  +', ' ', content)
        
        return content
    
    def _format_tables(self, content: str) -> str:
        """格式化表格"""
        lines = content.split('\n')
        result = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # 检测表格行
            if '|' in line and not line.strip().startswith('```'):
                # 收集整个表格
                table_lines = []
                while i < len(lines) and '|' in lines[i]:
                    table_lines.append(lines[i])
                    i += 1
                
                # 格式化表格
                formatted_table = self._format_table_block(table_lines)
                result.extend(formatted_table)
            else:
                result.append(line)
                i += 1
        
        return '\n'.join(result)
    
    def _format_table_block(self, lines: List[str]) -> List[str]:
        """格式化表格块"""
        if not lines:
            return lines
        
        # 解析表格
        rows = []
        for line in lines:
            cells = [cell.strip() for cell in line.split('|')]
            # 移除首尾空单元格
            if cells and not cells[0]:
                cells = cells[1:]
            if cells and not cells[-1]:
                cells = cells[:-1]
            if cells:
                rows.append(cells)
        
        if not rows:
            return lines
        
        # 计算每列最大宽度
        col_widths = []
        for row in rows:
            for i, cell in enumerate(row):
                if i >= len(col_widths):
                    col_widths.append(0)
                col_widths[i] = max(col_widths[i], len(cell))
        
        # 格式化行
        formatted = []
        for row_idx, row in enumerate(rows):
            formatted_cells = []
            for i, cell in enumerate(row):
                width = col_widths[i] if i < len(col_widths) else 0
                # 分隔行使用 :--- 格式
                if row_idx == 1 and all(c in ':-|' for c in ''.join(row)):
                    formatted_cells.append('-' * (width + 2))
                else:
                    formatted_cells.append(f" {cell:<{width}} ")
            
            formatted.append('|' + '|'.join(formatted_cells) + '|')
        
        return formatted
    
    def fix_common_issues(self, content: str) -> Tuple[str, List[str]]:
        """
        修复常见问题并返回修复报告
        
        Args:
            content: 原始内容
            
        Returns:
            (修复后的内容, 修复报告列表)
        """
        issues = []
        result = content
        
        # 检测并修复混合列表标记
        if re.search(r'^[\s]*[-*+]', result, re.MULTILINE):
            result = re.sub(r'^[\s]*[*+]', '-', result, flags=re.MULTILINE)
            issues.append("统一无序列表标记为 '-'")
        
        # 检测并修复不规范的链接
        broken_links = re.findall(r'\[([^\]]+)\]\s*\(([^)]+)\s+[^)]+\)', result)
        if broken_links:
            issues.append(f"发现 {len(broken_links)} 个可能不规范的链接")
        
        # 检测空链接
        empty_links = re.findall(r'\[([^\]]*)\]\(\s*\)', result)
        if empty_links:
            issues.append(f"发现 {len(empty_links)} 个空链接")
        
        # 检测未闭合的代码块
        code_blocks = result.count('```')
        if code_blocks % 2 != 0:
            issues.append("检测到未闭合的代码块")
        
        return result, issues

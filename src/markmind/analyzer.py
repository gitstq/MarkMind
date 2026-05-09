"""
Markdown分析模块
提供Markdown文档的结构分析、统计信息等功能
"""

import re
from typing import Dict, Any, List, Tuple, Optional
from collections import Counter


class MarkdownAnalyzer:
    """
    Markdown分析器
    
    提供以下分析功能：
    - 文档结构分析（标题、段落、列表等）
    - 统计信息（字数、行数、链接数等）
    - 质量评估
    - 链接检查
    """
    
    def __init__(self):
        pass
    
    def analyze(self, content: str, detailed: bool = False) -> Dict[str, Any]:
        """
        分析Markdown文档
        
        Args:
            content: Markdown内容
            detailed: 是否进行详细分析
            
        Returns:
            分析结果字典
        """
        result = {
            'basic_stats': self._basic_statistics(content),
            'structure': self._analyze_structure(content),
            'headings': self._analyze_headings(content),
            'links': self._analyze_links(content),
            'code_blocks': self._analyze_code_blocks(content),
            'quality_score': self._calculate_quality_score(content),
        }
        
        if detailed:
            result['detailed'] = {
                'word_frequency': self._word_frequency(content),
                'readability': self._analyze_readability(content),
                'images': self._analyze_images(content),
                'tables': self._analyze_tables(content),
            }
        
        return result
    
    def _basic_statistics(self, content: str) -> Dict[str, int]:
        """基础统计信息"""
        lines = content.split('\n')
        
        # 计算字符数（不含空白）
        char_count = len(re.sub(r'\s', '', content))
        
        # 计算中文字符数
        chinese_chars = len(re.findall(r'[\u4e00-\u9fa5]', content))
        
        # 计算英文单词数
        english_words = len(re.findall(r'[a-zA-Z]+', content))
        
        # 计算代码行数
        code_lines = 0
        in_code_block = False
        for line in lines:
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                continue
            if in_code_block and line.strip():
                code_lines += 1
        
        return {
            'total_lines': len(lines),
            'total_chars': len(content),
            'content_chars': char_count,
            'chinese_chars': chinese_chars,
            'english_words': english_words,
            'code_lines': code_lines,
            'paragraphs': len([l for l in lines if l.strip() and not l.strip().startswith('#')]),
        }
    
    def _analyze_structure(self, content: str) -> Dict[str, int]:
        """分析文档结构"""
        return {
            'headings': len(re.findall(r'^#{1,6}\s', content, re.MULTILINE)),
            'unordered_lists': len(re.findall(r'^[\s]*[-*+]\s', content, re.MULTILINE)),
            'ordered_lists': len(re.findall(r'^[\s]*\d+\.\s', content, re.MULTILINE)),
            'code_blocks': len(re.findall(r'^```', content, re.MULTILINE)) // 2,
            'inline_code': len(re.findall(r'`[^`]+`', content)),
            'blockquotes': len(re.findall(r'^[\s]*>', content, re.MULTILINE)),
            'horizontal_rules': len(re.findall(r'^[\s]*[-*_]{3,}[\s]*$', content, re.MULTILINE)),
            'tables': len(re.findall(r'\|.*\|.*\|', content)),
        }
    
    def _analyze_headings(self, content: str) -> List[Dict[str, Any]]:
        """分析标题结构"""
        headings = []
        pattern = r'^(#{1,6})\s*(.+)$'
        
        for match in re.finditer(pattern, content, re.MULTILINE):
            level = len(match.group(1))
            text = match.group(2).strip()
            headings.append({
                'level': level,
                'text': text,
                'line': content[:match.start()].count('\n') + 1,
            })
        
        return headings
    
    def _analyze_links(self, content: str) -> Dict[str, Any]:
        """分析链接"""
        # 图片 ![alt](url) - 先提取图片
        images = re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', content)
        
        # 从内联链接中排除图片
        # 内联链接 [text](url) - 不匹配 ![ 开头的
        inline_links = re.findall(r'(?<!!)\[([^\]]+)\]\(([^)]+)\)', content)
        
        # 引用式链接 [text][ref] - 不匹配 ![ 开头的
        ref_links = re.findall(r'(?<!!)\[([^\]]+)\]\[([^\]]*)\]', content)
        
        # 自动链接 <url>
        auto_links = re.findall(r'<(https?://[^>]+)>', content)
        
        return {
            'inline_links': [{'text': t, 'url': u} for t, u in inline_links],
            'reference_links': [{'text': t, 'ref': r} for t, r in ref_links],
            'auto_links': auto_links,
            'images': [{'alt': a, 'url': u} for a, u in images],
            'total_links': len(inline_links) + len(ref_links) + len(auto_links),
            'total_images': len(images),
        }
    
    def _analyze_code_blocks(self, content: str) -> List[Dict[str, Any]]:
        """分析代码块"""
        code_blocks = []
        pattern = r'```(\w*)\n(.*?)```'
        
        for match in re.finditer(pattern, content, re.DOTALL):
            language = match.group(1) or 'text'
            code = match.group(2)
            code_blocks.append({
                'language': language,
                'lines': code.count('\n') + 1,
                'chars': len(code),
            })
        
        return code_blocks
    
    def _calculate_quality_score(self, content: str) -> Dict[str, Any]:
        """计算文档质量评分"""
        score = 100
        issues = []
        
        # 检查是否有H1标题
        if not re.search(r'^#\s', content, re.MULTILINE):
            score -= 10
            issues.append("缺少一级标题(H1)")
        
        # 检查标题层级是否连续
        headings = self._analyze_headings(content)
        levels = [h['level'] for h in headings]
        for i in range(1, len(levels)):
            if levels[i] > levels[i-1] + 1:
                score -= 5
                issues.append(f"标题层级不连续: H{levels[i-1]} 后直接出现 H{levels[i]}")
                break
        
        # 检查是否有空链接
        empty_links = re.findall(r'\[([^\]]*)\]\(\s*\)', content)
        if empty_links:
            score -= len(empty_links) * 5
            issues.append(f"发现 {len(empty_links)} 个空链接")
        
        # 检查代码块是否闭合
        code_blocks = content.count('```')
        if code_blocks % 2 != 0:
            score -= 15
            issues.append("代码块未闭合")
        
        # 检查长段落
        long_paragraphs = 0
        for line in content.split('\n'):
            if len(line) > 500 and not line.startswith('```'):
                long_paragraphs += 1
        if long_paragraphs > 0:
            score -= min(long_paragraphs * 2, 10)
            issues.append(f"发现 {long_paragraphs} 个超长段落(>500字符)")
        
        return {
            'score': max(0, score),
            'grade': self._get_grade(max(0, score)),
            'issues': issues,
        }
    
    def _get_grade(self, score: int) -> str:
        """根据分数获取等级"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _word_frequency(self, content: str) -> Dict[str, int]:
        """词频统计"""
        # 移除代码块
        content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
        
        # 提取单词
        words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
        
        # 过滤常见停用词
        stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'who', 'boy', 'did', 'she', 'use', 'her', 'way', 'many', 'oil', 'sit', 'set', 'run', 'eat', 'far', 'sea', 'eye', 'ago', 'off', 'too', 'any', 'say', 'man', 'try', 'ask', 'end', 'why', 'let', 'put', 'say', 'she', 'try', 'way', 'own', 'say', 'too', 'old', 'tell', 'very', 'when', 'much', 'would', 'there', 'their', 'what', 'said', 'each', 'which', 'will', 'about', 'could', 'other', 'after', 'first', 'never', 'these', 'think', 'where', 'being', 'every', 'great', 'might', 'shall', 'still', 'those', 'while', 'this', 'that', 'with', 'have', 'from', 'they', 'know', 'want', 'been', 'good', 'come', 'make', 'well', 'just', 'like', 'over', 'also', 'back', 'only', 'work', 'life', 'even', 'more', 'here', 'look', 'down', 'most', 'long', 'last', 'find', 'give', 'does', 'made', 'part', 'such', 'keep', 'call', 'came', 'need', 'feel', 'seem', 'turn', 'hand', 'high', 'sure', 'upon', 'head', 'help', 'home', 'side', 'move', 'both', 'five', 'once', 'same', 'must', 'name', 'left', 'each', 'done', 'open', 'case', 'show', 'live', 'play', 'went', 'told', 'seen', 'hear', 'talk', 'soon', 'read', 'stop', 'face', 'fact', 'land', 'line', 'kind', 'next', 'word', 'came', 'went', 'told', 'seen', 'hear', 'talk', 'soon', 'read', 'stop', 'face', 'fact', 'land', 'line', 'kind', 'next', 'word'}
        
        filtered_words = [w for w in words if w not in stop_words]
        
        return dict(Counter(filtered_words).most_common(20))
    
    def _analyze_readability(self, content: str) -> Dict[str, float]:
        """分析可读性"""
        # 移除代码块和标记
        text = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
        text = re.sub(r'[#*`\[\]()]', '', text)
        
        sentences = re.split(r'[.!?。！？]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        words = re.findall(r'\b\w+\b', text)
        
        if not sentences or not words:
            return {'avg_sentence_length': 0, 'avg_word_length': 0}
        
        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = sum(len(w) for w in words) / len(words)
        
        return {
            'avg_sentence_length': round(avg_sentence_length, 2),
            'avg_word_length': round(avg_word_length, 2),
            'sentence_count': len(sentences),
            'word_count': len(words),
        }
    
    def _analyze_images(self, content: str) -> List[Dict[str, str]]:
        """分析图片"""
        images = []
        
        # 标准Markdown图片
        for match in re.finditer(r'!\[([^\]]*)\]\(([^)]+)\)', content):
            images.append({
                'type': 'markdown',
                'alt': match.group(1),
                'url': match.group(2),
            })
        
        # HTML图片
        for match in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>', content):
            alt_match = re.search(r'alt=["\']([^"\']*)["\']', match.group(0))
            images.append({
                'type': 'html',
                'alt': alt_match.group(1) if alt_match else '',
                'url': match.group(1),
            })
        
        return images
    
    def _analyze_tables(self, content: str) -> List[Dict[str, Any]]:
        """分析表格"""
        tables = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines):
            if '|' in lines[i]:
                table_lines = []
                while i < len(lines) and '|' in lines[i]:
                    table_lines.append(lines[i])
                    i += 1
                
                if len(table_lines) >= 2:
                    rows = len(table_lines)
                    cols = len(table_lines[0].split('|')) - 1
                    tables.append({
                        'rows': rows,
                        'columns': cols,
                    })
            else:
                i += 1
        
        return tables
    
    def check_links(
        self,
        content: str,
        check_external: bool = False
    ) -> Dict[str, List[str]]:
        """
        检查链接
        
        Args:
            content: Markdown内容
            check_external: 是否检查外部链接可访问性
            
        Returns:
            链接检查结果
        """
        result = {
            'internal_links': [],
            'external_links': [],
            'broken_internal': [],
            'broken_external': [],
            'empty_links': [],
        }
        
        # 提取所有链接（排除图片）- 使用更宽松的正则允许空URL
        links = re.findall(r'(?<!!)\[([^\]]*)\]\(([^)]*)\)', content)
        
        for text, url in links:
            if not url.strip():
                result['empty_links'].append({'text': text, 'url': url})
            elif url.startswith('#'):
                result['internal_links'].append({'text': text, 'url': url})
            elif url.startswith('http://') or url.startswith('https://'):
                result['external_links'].append({'text': text, 'url': url})
            elif not url.startswith('mailto:'):
                result['internal_links'].append({'text': text, 'url': url})
        
        # 检查内部锚点链接
        headings = self._analyze_headings(content)
        heading_ids = [self._heading_to_id(h['text']) for h in headings]
        
        for link in result['internal_links']:
            if link['url'].startswith('#'):
                anchor = link['url'][1:]
                if anchor not in heading_ids:
                    result['broken_internal'].append(link)
        
        return result
    
    def _heading_to_id(self, text: str) -> str:
        """将标题文本转换为锚点ID"""
        # 简单的锚点ID生成逻辑
        text = text.lower()
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'\s+', '-', text)
        return text.strip('-')

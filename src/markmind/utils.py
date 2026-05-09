"""
工具模块
提供文件处理、日志等通用功能
"""

import os
import sys
import chardet
from pathlib import Path
from typing import Union, List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.text import Text


class FileHandler:
    """文件处理器"""
    
    @staticmethod
    def read_file(file_path: Union[str, Path], encoding: Optional[str] = None) -> str:
        """
        读取文件内容
        
        Args:
            file_path: 文件路径
            encoding: 指定编码（可选，自动检测）
            
        Returns:
            文件内容
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        if encoding is None:
            # 自动检测编码
            with open(file_path, 'rb') as f:
                raw = f.read()
                result = chardet.detect(raw)
                encoding = result.get('encoding', 'utf-8') or 'utf-8'
        
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            return f.read()
    
    @staticmethod
    def write_file(file_path: Union[str, Path], content: str, encoding: str = 'utf-8') -> None:
        """
        写入文件内容
        
        Args:
            file_path: 文件路径
            content: 文件内容
            encoding: 编码
        """
        file_path = Path(file_path)
        
        # 确保目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding=encoding) as f:
            f.write(content)
    
    @staticmethod
    def find_files(
        directory: Union[str, Path],
        pattern: str = "**/*.md",
        exclude_dirs: Optional[List[str]] = None
    ) -> List[Path]:
        """
        查找文件
        
        Args:
            directory: 搜索目录
            pattern: 匹配模式
            exclude_dirs: 排除的目录
            
        Returns:
            文件路径列表
        """
        directory = Path(directory)
        exclude_dirs = exclude_dirs or ['.git', 'node_modules', '__pycache__', '.venv', 'venv']
        
        files = []
        for path in directory.glob(pattern):
            # 检查是否在排除目录中
            if any(excluded in path.parts for excluded in exclude_dirs):
                continue
            if path.is_file():
                files.append(path)
        
        return sorted(files)


class Logger:
    """日志器"""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.console = Console()
    
    def info(self, message: str) -> None:
        """信息日志"""
        if self.verbose:
            self.console.print(f"[cyan]ℹ️ {message}[/cyan]")
    
    def success(self, message: str) -> None:
        """成功日志"""
        self.console.print(f"[green]✅ {message}[/green]")
    
    def warning(self, message: str) -> None:
        """警告日志"""
        self.console.print(f"[yellow]⚠️ {message}[/yellow]")
    
    def error(self, message: str) -> None:
        """错误日志"""
        self.console.print(f"[red]❌ {message}[/red]")
    
    def debug(self, message: str) -> None:
        """调试日志"""
        if self.verbose:
            self.console.print(f"[dim]🔍 {message}[/dim]")
    
    def print_banner(self) -> None:
        """打印横幅"""
        banner = Panel.fit(
            Text("🧠 MarkMind", style="bold cyan") + 
            Text(" - 智能Markdown文档处理工具", style="dim"),
            border_style="cyan"
        )
        self.console.print(banner)
    
    def print_analysis_report(self, analysis: dict) -> None:
        """打印分析报告"""
        from rich.table import Table
        
        # 基础统计
        basic = analysis.get('basic_stats', {})
        table = Table(title="📊 文档统计", show_header=True)
        table.add_column("指标", style="cyan")
        table.add_column("数值", style="green")
        
        table.add_row("总行数", str(basic.get('total_lines', 0)))
        table.add_row("总字符数", str(basic.get('total_chars', 0)))
        table.add_row("内容字符", str(basic.get('content_chars', 0)))
        table.add_row("中文字符", str(basic.get('chinese_chars', 0)))
        table.add_row("英文单词", str(basic.get('english_words', 0)))
        table.add_row("代码行数", str(basic.get('code_lines', 0)))
        
        self.console.print(table)
        
        # 质量评分
        quality = analysis.get('quality_score', {})
        score = quality.get('score', 0)
        grade = quality.get('grade', 'N/A')
        
        score_color = "green" if score >= 80 else "yellow" if score >= 60 else "red"
        self.console.print(f"\n[bold]质量评分: [{score_color}]{score}/100 (等级: {grade})[/{score_color}][/bold]")
        
        issues = quality.get('issues', [])
        if issues:
            self.console.print("\n[yellow]⚠️ 发现的问题:[/yellow]")
            for issue in issues:
                self.console.print(f"  • {issue}")


def get_version() -> str:
    """获取版本号"""
    try:
        from . import __version__
        return __version__
    except ImportError:
        return "unknown"

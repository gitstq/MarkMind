"""
MarkMind核心模块
整合所有功能的主入口
"""

import os
from pathlib import Path
from typing import List, Optional, Dict, Any, Union

from .formatter import MarkdownFormatter
from .analyzer import MarkdownAnalyzer
from .converter import MarkdownConverter
from .utils import FileHandler, Logger


class MarkMind:
    """
    MarkMind主类 - 智能Markdown文档处理引擎
    
    整合格式化、分析、转换三大核心功能，提供统一的API接口
    """
    
    def __init__(self, verbose: bool = False):
        """
        初始化MarkMind实例
        
        Args:
            verbose: 是否启用详细日志输出
        """
        self.verbose = verbose
        self.logger = Logger(verbose=verbose)
        self.formatter = MarkdownFormatter()
        self.analyzer = MarkdownAnalyzer()
        self.converter = MarkdownConverter()
        self.file_handler = FileHandler()
    
    def format_file(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        格式化单个Markdown文件
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径（可选，默认覆盖原文件）
            options: 格式化选项
            
        Returns:
            格式化后的内容
        """
        self.logger.info(f"📝 正在格式化文件: {input_path}")
        
        content = self.file_handler.read_file(input_path)
        formatted = self.formatter.format(content, options or {})
        
        if output_path:
            self.file_handler.write_file(output_path, formatted)
            self.logger.success(f"✅ 格式化完成，已保存至: {output_path}")
        else:
            self.file_handler.write_file(input_path, formatted)
            self.logger.success(f"✅ 格式化完成，已更新: {input_path}")
            
        return formatted
    
    def format_directory(
        self,
        directory: Union[str, Path],
        pattern: str = "**/*.md",
        options: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        批量格式化目录中的Markdown文件
        
        Args:
            directory: 目标目录
            pattern: 文件匹配模式
            options: 格式化选项
            
        Returns:
            处理的文件列表
        """
        self.logger.info(f"📁 正在批量格式化目录: {directory}")
        
        files = self.file_handler.find_files(directory, pattern)
        processed = []
        
        for file_path in files:
            try:
                self.format_file(file_path, options=options)
                processed.append(str(file_path))
            except Exception as e:
                self.logger.error(f"❌ 处理失败 {file_path}: {e}")
                
        self.logger.success(f"✅ 批量格式化完成，共处理 {len(processed)} 个文件")
        return processed
    
    def analyze_file(
        self,
        input_path: Union[str, Path],
        detailed: bool = False
    ) -> Dict[str, Any]:
        """
        分析Markdown文件结构
        
        Args:
            input_path: 输入文件路径
            detailed: 是否进行详细分析
            
        Returns:
            分析结果字典
        """
        self.logger.info(f"🔍 正在分析文件: {input_path}")
        
        content = self.file_handler.read_file(input_path)
        analysis = self.analyzer.analyze(content, detailed=detailed)
        
        self.logger.success(f"✅ 分析完成")
        return analysis
    
    def convert_file(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        target_format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        转换Markdown文件为其他格式
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            target_format: 目标格式 (html, json, toc, etc.)
            options: 转换选项
            
        Returns:
            转换后的内容
        """
        self.logger.info(f"🔄 正在转换文件: {input_path} -> {target_format}")
        
        content = self.file_handler.read_file(input_path)
        converted = self.converter.convert(content, target_format, options or {})
        
        self.file_handler.write_file(output_path, converted)
        self.logger.success(f"✅ 转换完成，已保存至: {output_path}")
        
        return converted
    
    def generate_toc(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
        max_depth: int = 6
    ) -> str:
        """
        生成目录(Table of Contents)
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径（可选）
            max_depth: 最大标题层级深度
            
        Returns:
            生成的目录内容
        """
        self.logger.info(f"📑 正在生成目录: {input_path}")
        
        content = self.file_handler.read_file(input_path)
        toc = self.converter.generate_toc(content, max_depth=max_depth)
        
        if output_path:
            self.file_handler.write_file(output_path, toc)
            self.logger.success(f"✅ 目录生成完成，已保存至: {output_path}")
        else:
            self.logger.success(f"✅ 目录生成完成")
            
        return toc
    
    def check_links(
        self,
        input_path: Union[str, Path],
        check_external: bool = False
    ) -> Dict[str, List[str]]:
        """
        检查Markdown文件中的链接
        
        Args:
            input_path: 输入文件路径
            check_external: 是否检查外部链接
            
        Returns:
            链接检查结果
        """
        self.logger.info(f"🔗 正在检查链接: {input_path}")
        
        content = self.file_handler.read_file(input_path)
        result = self.analyzer.check_links(content, check_external=check_external)
        
        self.logger.success(f"✅ 链接检查完成")
        return result
    
    def merge_files(
        self,
        input_paths: List[Union[str, Path]],
        output_path: Union[str, Path],
        add_toc: bool = True,
        separator: str = "\n\n---\n\n"
    ) -> str:
        """
        合并多个Markdown文件
        
        Args:
            input_paths: 输入文件路径列表
            output_path: 输出文件路径
            add_toc: 是否添加总目录
            separator: 文件分隔符
            
        Returns:
            合并后的内容
        """
        self.logger.info(f"📚 正在合并 {len(input_paths)} 个文件")
        
        contents = []
        for path in input_paths:
            content = self.file_handler.read_file(path)
            contents.append(content)
        
        merged = separator.join(contents)
        
        if add_toc:
            toc = self.converter.generate_toc(merged)
            merged = f"{toc}\n\n{merged}"
        
        self.file_handler.write_file(output_path, merged)
        self.logger.success(f"✅ 合并完成，已保存至: {output_path}")
        
        return merged

"""
命令行接口模块
提供MarkMind的CLI命令
"""

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table

from .core import MarkMind
from .utils import Logger, get_version


console = Console()


@click.group()
@click.version_option(version=get_version(), prog_name="markmind")
@click.option('--verbose', '-v', is_flag=True, help='启用详细输出')
@click.pass_context
def cli(ctx: click.Context, verbose: bool):
    """
    🧠 MarkMind - 智能Markdown文档处理工具
    
    支持格式化、分析、转换等多种功能
    """
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['markmind'] = MarkMind(verbose=verbose)
    
    if verbose:
        logger = Logger(verbose=True)
        logger.print_banner()


@cli.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='输出文件路径')
@click.option('--in-place', '-i', is_flag=True, help='原地修改文件')
@click.option('--normalize-headings', is_flag=True, default=True, help='规范化标题')
@click.option('--fix-lists', is_flag=True, default=True, help='修复列表缩进')
@click.option('--optimize-code', is_flag=True, default=True, help='优化代码块')
@click.pass_context
def format(
    ctx: click.Context,
    input_path: str,
    output: Optional[str],
    in_place: bool,
    normalize_headings: bool,
    fix_lists: bool,
    optimize_code: bool,
):
    """
    格式化Markdown文件
    
    INPUT_PATH: 输入文件或目录路径
    """
    mm = ctx.obj['markmind']
    path = Path(input_path)
    
    options = {
        'normalize_headings': normalize_headings,
        'fix_list_indentation': fix_lists,
        'optimize_code_blocks': optimize_code,
    }
    
    try:
        if path.is_file():
            if in_place or not output:
                mm.format_file(path, options=options)
            else:
                mm.format_file(path, output, options=options)
        elif path.is_dir():
            files = mm.format_directory(path, options=options)
            console.print(f"[green]✅ 成功格式化 {len(files)} 个文件[/green]")
    except Exception as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.option('--detailed', '-d', is_flag=True, help='显示详细分析')
@click.option('--output', '-o', type=click.Path(), help='输出JSON报告')
@click.pass_context
def analyze(ctx: click.Context, input_path: str, detailed: bool, output: Optional[str]):
    """
    分析Markdown文件结构
    
    INPUT_PATH: 输入文件路径
    """
    mm = ctx.obj['markmind']
    
    try:
        result = mm.analyze_file(input_path, detailed=detailed)
        
        # 打印分析报告
        logger = Logger(verbose=ctx.obj['verbose'])
        logger.print_analysis_report(result)
        
        # 详细分析
        if detailed and 'detailed' in result:
            detailed_info = result['detailed']
            
            if 'word_frequency' in detailed_info:
                console.print("\n[bold]🔤 高频词汇:[/bold]")
                for word, count in list(detailed_info['word_frequency'].items())[:10]:
                    console.print(f"  {word}: {count}")
            
            if 'readability' in detailed_info:
                readability = detailed_info['readability']
                console.print(f"\n[bold]📖 可读性:[/bold]")
                console.print(f"  平均句长: {readability.get('avg_sentence_length', 0)}")
                console.print(f"  平均词长: {readability.get('avg_word_length', 0)}")
        
        # 保存报告
        if output:
            import json
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            console.print(f"\n[green]✅ 报告已保存至: {output}[/green]")
            
    except Exception as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.argument('output_path', type=click.Path())
@click.option('--format', '-f', 'target_format', 
              type=click.Choice(['html', 'json', 'text', 'toc'], case_sensitive=False),
              default='html', help='目标格式')
@click.option('--title', '-t', help='HTML文档标题')
@click.pass_context
def convert(
    ctx: click.Context,
    input_path: str,
    output_path: str,
    target_format: str,
    title: Optional[str],
):
    """
    转换Markdown文件格式
    
    INPUT_PATH: 输入文件路径
    OUTPUT_PATH: 输出文件路径
    """
    mm = ctx.obj['markmind']
    
    options = {}
    if target_format.lower() == 'html':
        options['full_document'] = True
        options['title'] = title or Path(input_path).stem
    
    try:
        mm.convert_file(input_path, output_path, target_format, options)
    except Exception as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='输出文件路径')
@click.option('--max-depth', '-d', type=int, default=6, help='最大标题层级')
@click.pass_context
def toc(ctx: click.Context, input_path: str, output: Optional[str], max_depth: int):
    """
    生成文档目录
    
    INPUT_PATH: 输入文件路径
    """
    mm = ctx.obj['markmind']
    
    try:
        result = mm.generate_toc(input_path, output, max_depth=max_depth)
        if not output:
            console.print(result)
    except Exception as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.option('--check-external', is_flag=True, help='检查外部链接')
@click.pass_context
def check_links(ctx: click.Context, input_path: str, check_external: bool):
    """
    检查文档中的链接
    
    INPUT_PATH: 输入文件路径
    """
    mm = ctx.obj['markmind']
    
    try:
        result = mm.check_links(input_path, check_external=check_external)
        
        table = Table(title="🔗 链接检查结果")
        table.add_column("类型", style="cyan")
        table.add_column("数量", style="green")
        
        table.add_row("内部链接", str(len(result.get('internal_links', []))))
        table.add_row("外部链接", str(len(result.get('external_links', []))))
        table.add_row("损坏的内部链接", str(len(result.get('broken_internal', []))))
        table.add_row("损坏的外部链接", str(len(result.get('broken_external', []))))
        table.add_row("空链接", str(len(result.get('empty_links', []))))
        
        console.print(table)
        
        # 显示问题链接
        broken = result.get('broken_internal', []) + result.get('empty_links', [])
        if broken:
            console.print("\n[yellow]⚠️ 问题链接:[/yellow]")
            for link in broken:
                console.print(f"  • {link.get('text', 'N/A')}: {link.get('url', 'N/A')}")
                
    except Exception as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('input_paths', nargs=-1, required=True)
@click.argument('output_path', type=click.Path())
@click.option('--no-toc', is_flag=True, help='不添加总目录')
@click.pass_context
def merge(
    ctx: click.Context,
    input_paths: tuple,
    output_path: str,
    no_toc: bool,
):
    """
    合并多个Markdown文件
    
    INPUT_PATHS: 输入文件路径列表
    OUTPUT_PATH: 输出文件路径
    """
    mm = ctx.obj['markmind']
    
    try:
        mm.merge_files(list(input_paths), output_path, add_toc=not no_toc)
    except Exception as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        sys.exit(1)


@cli.command()
def init():
    """
    初始化配置文件
    """
    config_content = '''# MarkMind 配置文件
# 复制此文件为 .markmind.toml 或 markmind.toml

[format]
normalize_headings = true
fix_list_indentation = true
optimize_code_blocks = true
fix_line_breaks = true
normalize_whitespace = true
smart_punctuation = true
table_formatting = true

[convert]
default_format = "html"
full_document = true
'''
    
    config_path = Path('.markmind.toml')
    if config_path.exists():
        console.print("[yellow]⚠️ 配置文件已存在[/yellow]")
    else:
        config_path.write_text(config_content, encoding='utf-8')
        console.print(f"[green]✅ 配置文件已创建: {config_path}[/green]")


def main():
    """CLI入口点"""
    cli()


if __name__ == '__main__':
    main()

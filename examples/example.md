# MarkMind 使用示例

这是一个展示 MarkMind 功能的示例文档。

## 功能特性

MarkMind 提供以下核心功能：

- **格式化**：自动修复Markdown格式问题
- **分析**：深度分析文档结构
- **转换**：支持多种格式导出

## 代码示例

```python
from markmind import MarkMind

# 初始化
mm = MarkMind()

# 格式化文件
mm.format_file("input.md", "output.md")

# 分析文档
analysis = mm.analyze_file("document.md", detailed=True)
```

## 表格示例

| 功能 | 描述 | 状态 |
|------|------|------|
| 格式化 | 修复格式问题 | ✅ |
| 分析 | 文档统计 | ✅ |
| 转换 | 多格式导出 | ✅ |

## 链接示例

- [GitHub](https://github.com)
- [MarkMind 文档](#功能特性)

---

*由 MarkMind 自动生成*

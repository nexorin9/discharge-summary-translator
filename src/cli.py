# -*- coding: utf-8 -*-
"""
命令行界面模块

支持通过命令行参数指定输入源、输出格式和模型选择
"""

import argparse
import sys
import logging
from typing import Optional, Tuple


def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器

    Returns:
        配置好的 ArgumentParser 实例
    """
    parser = argparse.ArgumentParser(
        prog="discharge-summary-translator",
        description="出院小结双向翻译器 - 将出院小结同时输出为医生版（标准医学用语）和患者版（通俗易懂）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 通过文本直接输入
  %(prog)s --text "患者张伟，男，65岁，因胸痛入院..."

  # 通过文件输入
  %(prog)s --file input.txt --output result.html

  # 指定输出格式
  %(prog)s --file input.txt --format markdown --output result.md

  # 使用特定模型
  %(prog)s --file input.txt --model gpt-4o --verbose
        """
    )

    # 输入源：--text 和 --file 互斥
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--text",
        type=str,
        help="直接输入出院小结文本"
    )
    input_group.add_argument(
        "--file",
        type=str,
        help="从文件读取出院小结（支持 .txt、.md 文件）"
    )

    # 输出相关参数
    parser.add_argument(
        "--output",
        type=str,
        default="output.html",
        help="输出文件路径（默认：output.html）"
    )

    parser.add_argument(
        "--format",
        type=str,
        choices=["html", "markdown", "text"],
        default="html",
        help="输出格式（默认：html）"
    )

    # 模型相关参数
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4o-mini",
        help="LLM 模型名称（默认：gpt-4o-mini）"
    )

    # 日志相关参数
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="启用详细日志输出（INFO 级别）"
    )

    # 文件编码参数
    parser.add_argument(
        "--input-encoding",
        type=str,
        default="utf-8",
        help="输入文件编码（默认：utf-8）"
    )

    return parser


def validate_args(args: argparse.Namespace) -> Tuple[bool, Optional[str]]:
    """
    验证命令行参数的合法性

    Args:
        args: 解析后的参数对象

    Returns:
        (是否有效, 错误信息)
    """
    # 检查 --text 输入
    if args.text is not None:
        text = args.text.strip()
        if len(text) < 50:
            return False, "文本输入过短，至少需要 50 个字符"
        if len(text) > 10000:
            return False, "文本输入过长，最多支持 10000 个字符"

    # 检查 --file 输入
    if args.file is not None:
        import os
        if not os.path.exists(args.file):
            return False, f"输入文件不存在：{args.file}"
        if not args.file.endswith(('.txt', '.md')):
            return False, "输入文件格式不支持，仅支持 .txt 和 .md 文件"

    # 检查输出格式与文件扩展名匹配
    output_lower = args.output.lower()
    if args.format == "html" and not output_lower.endswith(".html"):
        args.output = output_lower.rsplit(".", 1)[0] + ".html" if "." in output_lower else output_lower + ".html"
    elif args.format == "markdown" and not output_lower.endswith((".md", ".markdown")):
        args.output = output_lower.rsplit(".", 1)[0] + ".md" if "." in output_lower else output_lower + ".md"
    elif args.format == "text" and not output_lower.endswith(".txt"):
        args.output = output_lower.rsplit(".", 1)[0] + ".txt" if "." in output_lower else output_lower + ".txt"

    return True, None


def read_input(args: argparse.Namespace) -> str:
    """
    根据参数读取输入文本

    Args:
        args: 解析后的参数对象

    Returns:
        输入文本内容

    Raises:
        FileNotFoundError: 文件不存在
        UnicodeDecodeError: 文件编码错误
        ValueError: 输入为空或无效
    """
    if args.text is not None:
        return args.text.strip()

    # 读取文件
    with open(args.file, "r", encoding=args.input_encoding) as f:
        content = f.read().strip()

    if not content:
        raise ValueError("输入文件内容为空")

    return content


def setup_logging(verbose: bool) -> None:
    """
    配置日志输出

    Args:
        verbose: 是否启用详细日志
    """
    level = logging.DEBUG if verbose else logging.INFO

    # 配置根日志器
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # 设置第三方库日志级别为 WARNING，避免过多输出
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)


def parse_args(argv: Optional[list] = None) -> Tuple[argparse.Namespace, str]:
    """
    解析命令行参数

    Args:
        argv: 命令行参数列表（默认为 sys.argv）

    Returns:
        (解析后的参数对象, 输入文本)
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # 验证参数
    valid, error_msg = validate_args(args)
    if not valid:
        parser.error(error_msg)

    # 配置日志
    setup_logging(args.verbose)

    # 读取输入
    try:
        input_text = read_input(args)
    except FileNotFoundError as e:
        parser.error(f"文件未找到：{e}")
    except UnicodeDecodeError as e:
        parser.error(f"文件编码错误：{e}，请尝试使用 --input-encoding 参数指定正确编码")
    except ValueError as e:
        parser.error(f"输入错误：{e}")

    return args, input_text
# -*- coding: utf-8 -*-
"""
出院小结双向翻译器 - 主入口

将出院小结同时输出为医生版（标准医学用语）和患者版（通俗易懂）
"""

import sys
import logging

from src.config import load_config, get_api_key
from src.cli import parse_args
from src.pipeline import DischargeSummaryPipeline
from src.llm_client import LLMClient


def main():
    """
    主入口函数

    流程：初始化日志 → 加载配置 → 解析 CLI 参数 → 读取输入 → 运行 Pipeline → 导出结果
    """
    # Step 1: 解析 CLI 参数（cli.parse_args 内部已配置日志）
    args, input_text = parse_args()

    # Step 2: 获取 logger
    logger = logging.getLogger(__name__)

    logger.info("=" * 50)
    logger.info("出院小结双向翻译器启动")
    logger.info("=" * 50)

    # Step 3: 加载配置
    logger.info("加载配置文件...")
    config = load_config()
    api_key, provider = get_api_key()

    if api_key is None:
        logger.warning("未检测到 API key，将使用模拟模式（无真实 LLM 调用）")
        logger.warning("如需真实翻译，请配置 .env 文件（参考 .env.example）")

    # Step 4: 初始化 LLM 客户端
    logger.info(f"初始化 LLM 客户端，模型：{args.model}")
    llm_client = LLMClient(
        api_key=api_key,
        model_name=args.model,
        provider=provider
    )

    # Step 5: 初始化翻译流程编排器
    logger.info("初始化翻译流程编排器...")
    pipeline = DischargeSummaryPipeline(llm_client)

    # Step 6: 执行翻译流程
    logger.info("开始执行翻译流程...")
    try:
        pipeline.run(input_text)
        logger.info("翻译流程执行成功")
    except ValueError as e:
        logger.error(f"输入验证失败：{e}")
        print(f"\n错误：输入验证失败 - {e}", file=sys.stderr)
        print("提示：出院小结文本长度应在 50-10000 字之间", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"翻译流程执行失败：{e}")
        print(f"\n错误：翻译流程执行失败 - {e}", file=sys.stderr)
        print("提示：请检查网络连接或 API key 配置", file=sys.stderr)
        sys.exit(1)

    # Step 7: 导出结果
    logger.info(f"导出结果，格式：{args.format}，路径：{args.output}")
    try:
        if args.format == "html":
            pipeline.export_html(args.output)
        elif args.format == "markdown":
            pipeline.export_markdown(args.output)
        elif args.format == "text":
            pipeline.export_text(args.output)

        logger.info("结果导出成功")
        print(f"\n翻译完成！")
        print(f"输出文件：{args.output}")
        print(f"医生版字数：{len(pipeline.get_doctor_version())} 字")
        print(f"患者版字数：{len(pipeline.get_patient_version())} 字")
        print(f"患者版可读性评分：{pipeline.get_readability_score():.1f}（{pipeline.get_readability_level()}）")

    except FileNotFoundError as e:
        logger.error(f"输出路径无效：{e}")
        print(f"\n错误：输出路径无效 - {e}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        logger.error(f"文件写入权限不足：{e}")
        print(f"\n错误：文件写入权限不足 - {e}", file=sys.stderr)
        print("提示：请检查输出目录是否可写", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"导出失败：{e}")
        print(f"\n错误：导出失败 - {e}", file=sys.stderr)
        sys.exit(1)

    logger.info("=" * 50)
    logger.info("出院小结双向翻译器执行完成")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
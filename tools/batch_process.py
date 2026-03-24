# -*- coding: utf-8 -*-
"""
批量处理脚本

读取 CSV 文件（每行一个出院小结文本），批量调用翻译，
输出 CSV 结果文件。
"""

import argparse
import csv
import sys
import time
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

# 添加项目根目录到 path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import load_config, get_api_key
from src.pipeline import DischargeSummaryPipeline
from src.llm_client import LLMClient
from src.logging_config import setup_logging

logger = logging.getLogger(__name__)


def parse_args():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(
        description="批量处理出院小结翻译",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m tools.batch_process --input-csv input.csv --output-csv output.csv
  python -m tools.batch_process --input-csv input.csv --output-csv output.csv --rate-limit 2
  python -m tools.batch_process --input-csv input.csv --output-csv output.csv --format markdown
        """
    )

    parser.add_argument(
        "--input-csv",
        required=True,
        help="输入 CSV 文件路径，每行包含 id 和 text 列"
    )

    parser.add_argument(
        "--output-csv",
        required=True,
        help="输出 CSV 文件路径"
    )

    parser.add_argument(
        "--rate-limit",
        type=float,
        default=1.0,
        help="每秒请求数限制（默认 1.0，即每秒最多处理 1 条）"
    )

    parser.add_argument(
        "--format",
        choices=["html", "markdown", "text"],
        default="markdown",
        help="输出格式（默认 markdown）"
    )

    parser.add_argument(
        "--model",
        default="gpt-4o-mini",
        help="LLM 模型名称（默认 gpt-4o-mini）"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="输出详细日志"
    )

    parser.add_argument(
        "--id-column",
        default="id",
        help="CSV 中 ID 列的名称（默认 id）"
    )

    parser.add_argument(
        "--text-column",
        default="text",
        help="CSV 中文本列的名称（默认 text）"
    )

    return parser.parse_args()


def read_input_csv(input_path: str, id_column: str = "id", text_column: str = "text") -> List[Dict[str, str]]:
    """
    读取输入 CSV 文件

    Args:
        input_path: CSV 文件路径
        id_column: ID 列名
        text_column: 文本列名

    Returns:
        包含 id 和 text 的字典列表

    Raises:
        FileNotFoundError: 文件不存在
        ValueError: CSV 格式错误
    """
    logger.info(f"读取输入文件：{input_path}")

    rows = []
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):
                if id_column not in row or text_column not in row:
                    raise ValueError(
                        f"CSV 文件缺少必需的列：id_column='{id_column}', text_column='{text_column}'"
                    )
                rows.append({
                    "id": row[id_column],
                    "text": row[text_column]
                })
    except FileNotFoundError:
        logger.error(f"输入文件不存在：{input_path}")
        raise
    except Exception as e:
        logger.error(f"读取 CSV 文件失败：{e}")
        raise

    logger.info(f"成功读取 {len(rows)} 条记录")
    return rows


def write_output_csv(output_path: str, results: List[Dict[str, Any]]) -> None:
    """
    写入输出 CSV 文件

    Args:
        output_path: 输出文件路径
        results: 处理结果列表
    """
    logger.info(f"写入输出文件：{output_path}")

    fieldnames = [
        "id",
        "original_text",
        "doctor_version",
        "patient_version",
        "readability_score",
        "readability_level",
        "status",
        "error_message",
        "cache_hit"
    ]

    try:
        with open(output_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        logger.info(f"成功写入 {len(results)} 条记录")
    except Exception as e:
        logger.error(f"写入 CSV 文件失败：{e}")
        raise


def process_single(
    item: Dict[str, str],
    pipeline: DischargeSummaryPipeline,
    rate_limit: float
) -> Dict[str, Any]:
    """
    处理单条出院小结

    Args:
        item: 包含 id 和 text 的字典
        pipeline: DischargeSummaryPipeline 实例
        rate_limit: 每条处理间隔时间（秒）

    Returns:
        处理结果字典
    """
    item_id = item["id"]
    text = item["text"]

    result = {
        "id": item_id,
        "original_text": text,
        "doctor_version": "",
        "patient_version": "",
        "readability_score": 0.0,
        "readability_level": "",
        "status": "success",
        "error_message": "",
        "cache_hit": False
    }

    start_time = time.time()

    try:
        # 检查是否使用缓存（通过 pipeline 的缓存机制）
        pipeline.run(text)

        # 检查缓存命中（通过比较原始文本是否被重新处理）
        # 由于 run() 会返回缓存结果，我们通过执行时间来近似判断
        elapsed = time.time() - start_time
        result["cache_hit"] = elapsed < 0.5  # 快速返回说明使用了缓存

        # 获取翻译结果
        result["doctor_version"] = pipeline.get_doctor_version()
        result["patient_version"] = pipeline.get_patient_version()
        result["readability_score"] = round(pipeline.get_readability_score(), 1)
        result["readability_level"] = pipeline.get_readability_level()

    except ValueError as e:
        result["status"] = "validation_error"
        result["error_message"] = str(e)
        logger.warning(f"ID={item_id} 验证失败：{e}")
    except Exception as e:
        result["status"] = "processing_error"
        result["error_message"] = str(e)
        logger.error(f"ID={item_id} 处理失败：{e}")

    # 速率限制
    elapsed = time.time() - start_time
    if elapsed < rate_limit:
        time.sleep(rate_limit - elapsed)

    return result


def process_csv(
    input_csv: str,
    output_csv: str,
    rate_limit: float = 1.0,
    output_format: str = "markdown",
    model: str = "gpt-4o-mini",
    id_column: str = "id",
    text_column: str = "text",
    verbose: bool = False
) -> List[Dict[str, Any]]:
    """
    批量处理 CSV 文件中的出院小结

    Args:
        input_csv: 输入 CSV 文件路径
        output_csv: 输出 CSV 文件路径
        rate_limit: 每秒请求数限制
        output_format: 输出格式 (html/markdown/text)
        model: LLM 模型名称
        id_column: CSV 中 ID 列名
        text_column: CSV 中文本列名
        verbose: 是否输出详细日志

    Returns:
        处理结果列表
    """
    # 读取输入文件
    items = read_input_csv(input_csv, id_column, text_column)

    # 初始化组件
    config = load_config()
    api_key, provider = get_api_key()

    if api_key is None:
        logger.warning("未检测到 API key，将使用模拟模式")

    llm_client = LLMClient(api_key=api_key, model_name=model, provider=provider)
    pipeline = DischargeSummaryPipeline(llm_client)

    # 批量处理
    results = []
    total = len(items)

    logger.info(f"开始批量处理，共 {total} 条记录")
    logger.info(f"速率限制：{rate_limit} 秒/条")

    for idx, item in enumerate(items, start=1):
        logger.info(f"处理进度：{idx}/{total}，ID={item['id']}")
        result = process_single(item, pipeline, rate_limit)
        results.append(result)

        # 每 10 条输出一次进度
        if idx % 10 == 0 or idx == total:
            success_count = sum(1 for r in results if r["status"] == "success")
            cache_count = sum(1 for r in results if r.get("cache_hit", False))
            logger.info(f"进度：{idx}/{total}，成功：{success_count}，缓存命中：{cache_count}")

    # 写入输出文件
    write_output_csv(output_csv, results)

    # 统计信息
    success_count = sum(1 for r in results if r["status"] == "success")
    error_count = total - success_count
    cache_count = sum(1 for r in results if r.get("cache_hit", False))

    logger.info("=" * 50)
    logger.info("批量处理完成")
    logger.info(f"总计：{total} 条")
    logger.info(f"成功：{success_count} 条")
    logger.info(f"失败：{error_count} 条")
    logger.info(f"缓存命中：{cache_count} 条")
    logger.info(f"输出文件：{output_csv}")
    logger.info("=" * 50)

    return results


def main():
    """
    主入口函数
    """
    args = parse_args()

    # 设置日志
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(level=log_level)

    logger.info("=" * 50)
    logger.info("出院小结批量翻译器启动")
    logger.info("=" * 50)
    logger.info(f"输入文件：{args.input_csv}")
    logger.info(f"输出文件：{args.output_csv}")
    logger.info(f"速率限制：{args.rate_limit} 秒/条")

    try:
        process_csv(
            input_csv=args.input_csv,
            output_csv=args.output_csv,
            rate_limit=args.rate_limit,
            output_format=args.format,
            model=args.model,
            id_column=args.id_column,
            text_column=args.text_column,
            verbose=args.verbose
        )
        print(f"\n批量处理完成！")
        print(f"输出文件：{args.output_csv}")

    except FileNotFoundError as e:
        print(f"\n错误：文件不存在 - {e}", file=sys.stderr)
        logger.error(f"文件不存在：{e}")
        sys.exit(1)
    except ValueError as e:
        print(f"\n错误：CSV 格式错误 - {e}", file=sys.stderr)
        logger.error(f"CSV 格式错误：{e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n错误：处理失败 - {e}", file=sys.stderr)
        logger.exception("批量处理失败")
        sys.exit(1)


if __name__ == "__main__":
    main()

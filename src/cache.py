# -*- coding: utf-8 -*-
"""
结果缓存模块

基于输入文本 hash 的结果缓存，避免相同文本重复调用 LLM
缓存存储在 data/cache/ 目录（JSON 文件）
"""

import hashlib
import json
import os
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

# 缓存目录
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'cache')


class CacheManager:
    """
    缓存管理器

    使用 MD5 hash 作为缓存键，避免相同文本重复调用 LLM
    """

    def __init__(self, cache_dir: str = CACHE_DIR):
        """
        初始化缓存管理器

        Args:
            cache_dir: 缓存目录路径
        """
        self.cache_dir = cache_dir
        self._ensure_cache_dir()

    def _ensure_cache_dir(self):
        """确保缓存目录存在"""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
            logger.info(f"创建缓存目录：{self.cache_dir}")

    def get_cache_key(self, text: str) -> str:
        """
        根据文本生成缓存键（MD5 hash）

        Args:
            text: 输入文本

        Returns:
            MD5 hash 字符串
        """
        # 使用 MD5 生成缓存键
        hash_obj = hashlib.md5(text.encode('utf-8'))
        return hash_obj.hexdigest()

    def get_cache_path(self, text: str) -> str:
        """
        根据文本获取缓存文件路径

        Args:
            text: 输入文本

        Returns:
            缓存文件路径（.json）
        """
        cache_key = self.get_cache_key(text)
        return os.path.join(self.cache_dir, f"{cache_key}.json")

    def load(self, text: str) -> Optional[Dict[str, Any]]:
        """
        加载缓存

        Args:
            text: 输入文本

        Returns:
            如果缓存存在，返回缓存数据；否则返回 None
        """
        cache_path = self.get_cache_path(text)

        if not os.path.exists(cache_path):
            logger.debug(f"缓存不存在：{cache_path}")
            return None

        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            logger.info(f"缓存命中：{cache_path}")
            return cache_data
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"读取缓存失败：{cache_path}，错误：{e}")
            return None

    def save(self, text: str, data: Dict[str, Any]) -> bool:
        """
        保存缓存

        Args:
            text: 输入文本（用于生成缓存键）
            data: 要缓存的数据

        Returns:
            保存成功返回 True，否则返回 False
        """
        cache_path = self.get_cache_path(text)

        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"缓存已保存：{cache_path}")
            return True
        except IOError as e:
            logger.error(f"保存缓存失败：{cache_path}，错误：{e}")
            return False

    def clear(self, text: Optional[str] = None) -> int:
        """
        清除缓存

        Args:
            text: 如果指定，只清除该文本的缓存；否则清除所有缓存

        Returns:
            清除的缓存文件数量
        """
        if text:
            # 清除指定文本的缓存
            cache_path = self.get_cache_path(text)
            if os.path.exists(cache_path):
                os.remove(cache_path)
                logger.info(f"已清除缓存：{cache_path}")
                return 1
            return 0
        else:
            # 清除所有缓存
            count = 0
            if os.path.exists(self.cache_dir):
                for filename in os.listdir(self.cache_dir):
                    if filename.endswith('.json'):
                        file_path = os.path.join(self.cache_dir, filename)
                        os.remove(file_path)
                        count += 1
                logger.info(f"已清除 {count} 个缓存文件")
            return count

    def get_cache_size(self) -> int:
        """
        获取缓存文件数量

        Returns:
            缓存文件数量
        """
        if not os.path.exists(self.cache_dir):
            return 0
        return len([f for f in os.listdir(self.cache_dir) if f.endswith('.json')])

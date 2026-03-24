"""
LLM 客户端封装
支持 OpenAI SDK 或兼容接口，统一调用接口，超时处理，失败重试
"""
import time
import logging
from typing import Optional, Literal

from openai import OpenAI
from openai import APIError, APITimeoutError, RateLimitError

from .config import get_api_key, get_model_name


logger = logging.getLogger(__name__)


class LLMClient:
    """
    LLM 客户端封装类
    支持 OpenAI SDK，统一调用接口，超时 60 秒，失败重试 2 次
    """

    def __init__(self, model_name: Optional[str] = None, api_key: Optional[str] = None, provider: Optional[str] = None):
        """
        初始化 LLM 客户端

        Args:
            model_name: 模型名称，默认从配置读取
            api_key: API key，默认从配置读取
            provider: 提供商 (openai/anthropic/dashscope)，默认自动检测
        """
        self.api_key, detected_provider = get_api_key() if api_key is None else (api_key, provider)
        self.provider = provider or detected_provider
        self.model_name = model_name or get_model_name()

        if self.api_key is None:
            logger.warning("未配置 API key，LLM 调用将使用模拟模式")

        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """初始化底层客户端"""
        if self.provider == "openai" and self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        elif self.provider == "anthropic" and self.api_key:
            # Anthropic SDK will be initialized when needed
            pass
        elif self.provider == "dashscope" and self.api_key:
            # DashScope uses different initialization
            pass
        else:
            logger.info(f"Provider: {self.provider}, API key: {'已配置' if self.api_key else '未配置'}")

    def call_llm(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        调用 LLM API

        Args:
            prompt: 用户 prompt
            system_prompt: 系统 prompt，可选
            temperature: 温度参数，控制随机性
            max_tokens: 最大 token 数

        Returns:
            LLM 生成的文本

        Raises:
            Exception: 调用失败时抛出异常
        """
        if not self.api_key:
            logger.warning("API key 未配置，返回模拟响应")
            return self._mock_response(prompt)

        # 重试逻辑：最多重试 2 次
        last_error = None
        for attempt in range(3):
            try:
                return self._call_with_timeout(prompt, system_prompt, temperature, max_tokens)
            except (APITimeoutError, RateLimitError) as e:
                last_error = e
                logger.warning(f"LLM 调用失败 (尝试 {attempt + 1}/3): {e}")
                if attempt < 2:
                    wait_time = (attempt + 1) * 2  # 指数退避: 2s, 4s
                    logger.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
            except APIError as e:
                last_error = e
                logger.warning(f"LLM API 错误 (尝试 {attempt + 1}/3): {e}")
                if attempt < 2:
                    wait_time = (attempt + 1) * 2
                    logger.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
            except Exception as e:
                last_error = e
                logger.error(f"LLM 调用未知错误: {e}")
                break

        # 所有尝试都失败
        error_msg = f"LLM 调用失败，已重试 2 次。最后错误: {last_error}"
        logger.error(error_msg)
        raise Exception(error_msg)

    def _call_with_timeout(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int],
    ) -> str:
        """
        执行实际的 LLM 调用（带超时）
        """
        if self.provider == "openai":
            return self._call_openai(prompt, system_prompt, temperature, max_tokens)
        elif self.provider == "anthropic":
            return self._call_anthropic(prompt, system_prompt, temperature, max_tokens)
        elif self.provider == "dashscope":
            return self._call_dashscope(prompt, system_prompt, temperature, max_tokens)
        else:
            logger.warning(f"未知的 provider: {self.provider}，使用模拟响应")
            return self._mock_response(prompt)

    def _call_openai(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int],
    ) -> str:
        """
        调用 OpenAI API
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        kwargs = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "timeout": 60,  # 60 秒超时
        }
        if max_tokens:
            kwargs["max_tokens"] = max_tokens

        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content

    def _call_anthropic(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int],
    ) -> str:
        """
        调用 Anthropic API (Claude)
        """
        try:
            from anthropic import Anthropic
        except ImportError:
            raise Exception("请安装 anthropic SDK: pip install anthropic")

        client = Anthropic(api_key=self.api_key)
        kwargs = {
            "model": self.model_name,
            "max_tokens": max_tokens or 4096,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            kwargs["system"] = system_prompt

        response = client.messages.create(**kwargs)
        return response.content[0].text

    def _call_dashscope(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int],
    ) -> str:
        """
        调用 DashScope API (阿里云通义千问)
        """
        try:
            import dashscope
            dashscope.api_key = self.api_key
        except ImportError:
            raise Exception("请安装 dashscope SDK: pip install dashscope")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        kwargs = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "timeout": 60,
        }
        if max_tokens:
            kwargs["max_tokens"] = max_tokens

        response = dashscope.Generation.call(**kwargs)
        if response.status_code == 200:
            return response.output.text
        else:
            raise Exception(f"DashScope 调用失败: {response.message}")

    def _mock_response(self, prompt: str) -> str:
        """
        返回模拟响应（当 API key 未配置时）
        返回格式化的 JSON 模拟数据，便于解析测试
        """
        import json
        mock_data = {
            "diagnoses": ["2型糖尿病", "糖尿病酮症酸中毒"],
            "surgeries": ["胰岛素泵持续皮下注射治疗"],
            "medications": ["门冬胰岛素30注射液，早餐前12U，晚餐前10U，皮下注射"],
            "instructions": ["继续糖尿病饮食", "监测血糖变化", "定期复查糖化血红蛋白"],
            "admission_date": "2024-01-15",
            "discharge_date": "2024-01-28",
            "patient_basic_info": {"姓名": "张某某", "性别": "男", "年龄": "65岁"}
        }
        return json.dumps(mock_data, ensure_ascii=False)
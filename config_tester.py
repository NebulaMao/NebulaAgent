#!/usr/bin/env python3
"""
API 配置测试模块
负责验证用户配置的 OpenAI 兼容 API 连接是否可用
"""

import time
from dataclasses import dataclass
import openai


@dataclass
class TestResult:
    """测试结果数据类"""
    success: bool           # 测试是否成功
    model: str              # 测试使用的模型名称
    response: str           # LLM 响应内容（成功时）
    error: str              # 错误信息（失败时）
    latency_ms: float       # 响应延迟（毫秒）


async def test_api_config(
    base_url: str,
    api_key: str,
    model: str,
    timeout: float = 30.0
) -> TestResult:
    """
    测试 API 配置是否可用
    
    Args:
        base_url: OpenAI 兼容 API 的基础 URL
        api_key: API 密钥
        model: 模型名称
        timeout: 请求超时时间（秒），默认 30 秒
    
    Returns:
        TestResult: 包含测试结果的结构化对象
    """
    start_time = time.time()
    
    try:
        client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout
        )
        
        # 使用简单 prompt 以最小化 token 使用
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=50
        )
        
        latency_ms = (time.time() - start_time) * 1000
        content = response.choices[0].message.content or ""
        
        return TestResult(
            success=True,
            model=model,
            response=content,
            error="",
            latency_ms=latency_ms
        )
        
    except openai.APITimeoutError:
        latency_ms = (time.time() - start_time) * 1000
        return TestResult(
            success=False,
            model=model,
            response="",
            error="连接超时，请检查网络或 Base URL",
            latency_ms=latency_ms
        )
        
    except openai.AuthenticationError:
        latency_ms = (time.time() - start_time) * 1000
        return TestResult(
            success=False,
            model=model,
            response="",
            error="API Key 无效或已过期",
            latency_ms=latency_ms
        )
        
    except openai.NotFoundError:
        latency_ms = (time.time() - start_time) * 1000
        return TestResult(
            success=False,
            model=model,
            response="",
            error="模型不存在，请检查模型名称",
            latency_ms=latency_ms
        )
        
    except openai.RateLimitError:
        latency_ms = (time.time() - start_time) * 1000
        return TestResult(
            success=False,
            model=model,
            response="",
            error="API 配额不足或请求过于频繁",
            latency_ms=latency_ms
        )
        
    except openai.APIError as e:
        latency_ms = (time.time() - start_time) * 1000
        return TestResult(
            success=False,
            model=model,
            response="",
            error=f"API 错误: {str(e)}",
            latency_ms=latency_ms
        )
        
    except Exception as e:
        latency_ms = (time.time() - start_time) * 1000
        return TestResult(
            success=False,
            model=model,
            response="",
            error=f"未知错误: {str(e)}",
            latency_ms=latency_ms
        )

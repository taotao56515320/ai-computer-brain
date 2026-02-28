"""
AI Computer Brain API客户端模块

提供优化的API调用功能，包括：
- 自动重试机制
- 连接池管理
- 请求缓存
- 速率限制
- 超时控制
"""

import requests
import time
import hashlib
import json
from typing import Dict, Any, Optional, Callable, Union
from dataclasses import dataclass
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter
from .logging_config import main_logger, log_api_call
from .error_handler import handle_api_error


@dataclass
class RetryConfig:
    """重试配置"""
    max_attempts: int = 3
    backoff_factor: float = 1.0
    status_forcelist: tuple = (429, 500, 502, 503, 504)
    method_whitelist: tuple = ("HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE")


@dataclass
class CacheConfig:
    """缓存配置"""
    enabled: bool = True
    ttl_seconds: int = 300  # 5分钟缓存
    max_size: int = 100


class APICache:
    """API响应缓存"""

    def __init__(self, config: CacheConfig):
        self.config = config
        self.cache: Dict[str, Dict[str, Any]] = {}

    def _generate_key(self, url: str, method: str, data: Optional[Dict[str, Any]] = None) -> str:
        """生成缓存键"""
        key_data = {
            "url": url,
            "method": method,
            "data": data or {}
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()

    def get(self, url: str, method: str, data: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """获取缓存的响应"""
        if not self.config.enabled:
            return None

        key = self._generate_key(url, method, data)
        if key in self.cache:
            entry = self.cache[key]
            if time.time() - entry["timestamp"] < self.config.ttl_seconds:
                main_logger.debug(f"使用缓存响应: {url}")
                return entry["response"]

            # 缓存过期，删除
            del self.cache[key]

        return None

    def set(self, url: str, method: str, data: Optional[Dict[str, Any]], response: Any):
        """设置缓存响应"""
        if not self.config.enabled:
            return

        key = self._generate_key(url, method, data)
        self.cache[key] = {
            "response": response,
            "timestamp": time.time()
        }

        # 限制缓存大小
        if len(self.cache) > self.config.max_size:
            # 删除最旧的条目
            oldest_key = min(self.cache.keys(),
                           key=lambda k: self.cache[k]["timestamp"])
            del self.cache[oldest_key]


class RateLimiter:
    """速率限制器"""

    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests = []
        self.min_interval = 60.0 / requests_per_minute

    def wait_if_needed(self):
        """如果需要，等待以遵守速率限制"""
        now = time.time()

        # 移除一分钟前的请求
        self.requests = [req_time for req_time in self.requests
                        if now - req_time < 60]

        if len(self.requests) >= self.requests_per_minute:
            # 计算需要等待的时间
            oldest_request = min(self.requests)
            wait_time = 60 - (now - oldest_request)

            if wait_time > 0:
                main_logger.debug(".2f")
                time.sleep(wait_time)

        self.requests.append(now)


class APIClient:
    """优化的API客户端"""

    def __init__(self,
                 base_url: str = "",
                 timeout: int = 30,
                 retry_config: Optional[RetryConfig] = None,
                 cache_config: Optional[CacheConfig] = None,
                 rate_limit: int = 60):
        """
        初始化API客户端

        Args:
            base_url: 基础URL
            timeout: 请求超时时间（秒）
            retry_config: 重试配置
            cache_config: 缓存配置
            rate_limit: 每分钟请求数限制
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.retry_config = retry_config or RetryConfig()
        self.cache_config = cache_config or CacheConfig()
        self.rate_limiter = RateLimiter(rate_limit)

        # 创建带重试机制的会话
        self.session = requests.Session()
        retry_strategy = Retry(
            total=self.retry_config.max_attempts,
            backoff_factor=self.retry_config.backoff_factor,
            status_forcelist=self.retry_config.status_forcelist,
            method_whitelist=self.retry_config.method_whitelist
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # 初始化缓存
        self.cache = APICache(self.cache_config)

        main_logger.info(f"API客户端初始化完成 - 基础URL: {base_url}, 超时: {timeout}s")

    def _build_url(self, endpoint: str) -> str:
        """构建完整URL"""
        if endpoint.startswith('http'):
            return endpoint
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def _prepare_request_data(self, method: str, data: Optional[Dict[str, Any]] = None,
                            json_data: Optional[Dict[str, Any]] = None,
                            headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """准备请求数据"""
        request_data = {
            "headers": headers or {},
            "timeout": self.timeout
        }

        if json_data is not None:
            request_data["json"] = json_data
        elif data is not None:
            request_data["data"] = data

        return request_data

    def request(self, method: str, endpoint: str,
               data: Optional[Dict[str, Any]] = None,
               json_data: Optional[Dict[str, Any]] = None,
               headers: Optional[Dict[str, str]] = None,
               use_cache: bool = True,
               skip_rate_limit: bool = False) -> Dict[str, Any]:
        """
        发送HTTP请求

        Args:
            method: HTTP方法
            endpoint: API端点
            data: 表单数据
            json_data: JSON数据
            headers: 请求头
            use_cache: 是否使用缓存
            skip_rate_limit: 是否跳过速率限制

        Returns:
            包含响应数据的字典
        """
        url = self._build_url(endpoint)

        # 检查缓存
        if use_cache and method.upper() in ("GET", "HEAD"):
            cached_response = self.cache.get(url, method, json_data or data)
            if cached_response:
                return cached_response

        # 速率限制
        if not skip_rate_limit:
            self.rate_limiter.wait_if_needed()

        request_data = self._prepare_request_data(method, data, json_data, headers)

        with log_api_call(main_logger, "api_client", f"{method}_{endpoint}"):
            try:
                main_logger.debug(f"发送{method}请求到: {url}")

                start_time = time.time()
                response = self.session.request(method, url, **request_data)
                response_time = time.time() - start_time

                main_logger.info(".2f")

                # 检查响应状态
                response.raise_for_status()

                # 解析响应
                try:
                    response_data = response.json()
                except ValueError:
                    response_data = {"text": response.text}

                result = {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "data": response_data,
                    "response_time": response_time,
                    "cached": False
                }

                # 缓存响应
                if use_cache and method.upper() in ("GET", "HEAD"):
                    self.cache.set(url, method, json_data or data, result)

                return result

            except requests.exceptions.RequestException as e:
                error_msg = handle_api_error(e, "api_client", f"{method}_{endpoint}")
                main_logger.error(f"API请求失败: {error_msg}")
                raise Exception(error_msg)
            except Exception as e:
                error_msg = handle_api_error(e, "api_client", f"{method}_{endpoint}")
                main_logger.error(f"API请求异常: {error_msg}")
                raise Exception(error_msg)

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None,
           headers: Optional[Dict[str, str]] = None, use_cache: bool = True) -> Dict[str, Any]:
        """GET请求"""
        if params:
            endpoint += "?" + "&".join([f"{k}={v}" for k, v in params.items()])
        return self.request("GET", endpoint, headers=headers, use_cache=use_cache)

    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
            json_data: Optional[Dict[str, Any]] = None,
            headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """POST请求"""
        return self.request("POST", endpoint, data=data, json_data=json_data, headers=headers)

    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
           json_data: Optional[Dict[str, Any]] = None,
           headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """PUT请求"""
        return self.request("PUT", endpoint, data=data, json_data=json_data, headers=headers)

    def delete(self, endpoint: str, headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """DELETE请求"""
        return self.request("DELETE", endpoint, headers=headers)

    def health_check(self) -> bool:
        """健康检查"""
        try:
            response = self.get("/health", use_cache=False, skip_rate_limit=True)
            return response["status_code"] == 200
        except:
            return False

    def clear_cache(self):
        """清除缓存"""
        self.cache.cache.clear()
        main_logger.info("API缓存已清除")

    def get_cache_stats(self) -> Dict[str, int]:
        """获取缓存统计信息"""
        return {
            "cache_size": len(self.cache.cache),
            "max_cache_size": self.cache.config.max_size,
            "cache_ttl": self.cache.config.ttl_seconds
        }


# 全局API客户端实例
doubao_client = APIClient(
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    timeout=30,
    retry_config=RetryConfig(max_attempts=3, backoff_factor=1.0),
    cache_config=CacheConfig(enabled=False),  # API响应不适合缓存
    rate_limit=30  # 豆包API限制
)

cursor_client = APIClient(
    base_url="http://127.0.0.1:3000",
    timeout=30,
    retry_config=RetryConfig(max_attempts=2, backoff_factor=0.5),
    cache_config=CacheConfig(enabled=False),
    rate_limit=60  # Cursor本地API
)
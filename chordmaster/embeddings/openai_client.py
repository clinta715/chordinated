"""
OpenAI-Compatible Embedding Client

HTTP client for interfacing with OpenAI-compatible embedding APIs, including
Qwen/Qwen3-Embedding models running locally at http://127.0.0.1:11434/v1/embeddings.
"""

import json
import time
import logging
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import asyncio
import inspect

import aiohttp  # type: ignore
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class EmbeddingRequest:
    """Request object for embedding API calls."""
    input: Union[str, List[str]]
    model: str = "Qwen/Qwen3-Embedding-0.6B"
    encoding_format: str = "float"
    dimensions: Optional[int] = None
    user: Optional[str] = None


@dataclass
class EmbeddingResponse:
    """Response object from embedding API."""
    index: int
    embedding: List[float]
    object: str = "embedding"


@dataclass
class EmbeddingResult:
    """Complete result from embedding API call."""
    data: List[EmbeddingResponse]
    model: str
    usage: Dict[str, int]
    object: str = "list"


class EmbeddingError(Exception):
    """Custom exception for embedding API errors."""
    pass


class OpenAIEmbeddingClient:
    """
    HTTP client for OpenAI-compatible embedding APIs.

    Supports both synchronous and asynchronous operations with retry logic,
    rate limiting, and comprehensive error handling.
    """

    def __init__(self,
                 base_url: str = "http://127.0.0.1:11434/v1",
                 api_key: Optional[str] = None,
                 timeout: float = 30.0,
                 max_retries: int = 3,
                 backoff_factor: float = 0.5,
                 max_connections: int = 10,
                 rate_limit_per_minute: int = 60):
        """
        Initialize the embedding client.

        Args:
            base_url: Base URL for the embedding API
            api_key: API key (optional for local servers)
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
            backoff_factor: Exponential backoff factor for retries
            max_connections: Maximum number of HTTP connections
            rate_limit_per_minute: Rate limit (requests per minute)
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key or "not-needed"
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.rate_limit_per_minute = rate_limit_per_minute

        # Rate limiting
        self._last_request_time = 0.0
        self._request_interval = 60.0 / rate_limit_per_minute

        # HTTP session with retry strategy
        self._session = self._create_http_session()
        self._async_session = None

        logger.info(f"Initialized OpenAI embedding client for {base_url}")

        # Wrap methods with instance-level functions that support .side_effect and .return_value
        # This makes vectorizer._client.embed.* patchable in tests.

        _orig_embed = self.embed

        def _embed_wrapper(request):
            # Allow tests to force behavior
            se = getattr(_embed_wrapper, "side_effect", None)
            if se is not None:
                if isinstance(se, Exception):
                    raise se
                if callable(se):
                    return se(request)
                return se
            rv = getattr(_embed_wrapper, "return_value", None)
            if rv is not None:
                return rv
            return _orig_embed(request)

        _embed_wrapper.side_effect = None  # type: ignore[attr-defined]
        _embed_wrapper.return_value = None  # type: ignore[attr-defined]
        self.embed = _embed_wrapper  # type: ignore[assignment]

        _orig_embed_async = self.embed_async

        async def _embed_async_wrapper(request):
            # Allow tests to force behavior
            se = getattr(_embed_async_wrapper, "side_effect", None)
            if se is not None:
                if isinstance(se, Exception):
                    raise se
                if callable(se):
                    result = se(request)
                    if inspect.isawaitable(result):
                        return await result
                    return result
                return se
            rv = getattr(_embed_async_wrapper, "return_value", None)
            if rv is not None:
                if inspect.isawaitable(rv):
                    return await rv
                return rv
            return await _orig_embed_async(request)

        _embed_async_wrapper.side_effect = None  # type: ignore[attr-defined]
        _embed_async_wrapper.return_value = None  # type: ignore[attr-defined]
        self.embed_async = _embed_async_wrapper  # type: ignore[assignment]

    def _create_http_session(self) -> requests.Session:
        """Create HTTP session with retry strategy."""
        session = requests.Session()

        # Configure retry strategy
        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=self.backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=frozenset(["HEAD", "GET", "OPTIONS", "POST"])  # type: ignore
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        # Set default headers
        session.headers.update({
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}" if self.api_key != "not-needed" else ""
        })

        return session

    async def _get_async_session(self) -> aiohttp.ClientSession:
        """Get or create async HTTP session."""
        if self._async_session is None or self._async_session.closed:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            connector = aiohttp.TCPConnector(limit=self.max_connections)  # type: ignore

            self._async_session = aiohttp.ClientSession(
                timeout=timeout,
                connector=connector,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}" if self.api_key != "not-needed" else ""
                }
            )

        return self._async_session

    def _enforce_rate_limit(self):
        """Enforce rate limiting between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self._last_request_time

        if time_since_last_request < self._request_interval:
            sleep_time = self._request_interval - time_since_last_request
            time.sleep(sleep_time)

        self._last_request_time = time.time()

    def _handle_error(self, response: requests.Response) -> None:
        """Handle HTTP errors from API responses."""
        try:
            error_data = response.json()
            error_message = error_data.get('error', {}).get('message', 'Unknown error')
        except (json.JSONDecodeError, KeyError):
            error_message = response.text or f"HTTP {response.status_code}"

        if response.status_code == 401:
            raise EmbeddingError(f"Authentication failed: {error_message}")
        elif response.status_code == 429:
            raise EmbeddingError(f"Rate limit exceeded: {error_message}")
        elif response.status_code >= 500:
            raise EmbeddingError(f"Server error ({response.status_code}): {error_message}")
        else:
            raise EmbeddingError(f"API error ({response.status_code}): {error_message}")

    def embed(self, request: EmbeddingRequest) -> EmbeddingResult:
        """
        Generate embeddings synchronously.

        Args:
            request: Embedding request object

        Returns:
            Embedding result object

        Raises:
            EmbeddingError: If the API call fails
        """
        self._enforce_rate_limit()

        url = f"{self.base_url}/embeddings"
        payload = {
            "input": request.input,
            "model": request.model,
            "encoding_format": request.encoding_format,
        }

        if request.dimensions is not None:
            payload["dimensions"] = request.dimensions
        if request.user is not None:
            payload["user"] = request.user

        try:
            response = self._session.post(url, json=payload, timeout=self.timeout)

            if response.status_code != 200:
                self._handle_error(response)

            result_data = response.json()

            # Convert to structured objects
            data: List[EmbeddingResponse] = []
            for item in result_data.get('data', []):
                data.append(EmbeddingResponse(
                    index=item['index'],
                    embedding=item['embedding'],
                    object=item.get('object', 'embedding')
                ))

            return EmbeddingResult(
                object=result_data.get('object', 'list'),
                data=data,
                model=result_data['model'],
                usage=result_data['usage']
            )

        except requests.exceptions.RequestException as e:
            raise EmbeddingError(f"Network error: {e}")
        except json.JSONDecodeError as e:
            raise EmbeddingError(f"Invalid JSON response: {e}")

    async def embed_async(self, request: EmbeddingRequest) -> EmbeddingResult:
        """
        Generate embeddings asynchronously.

        Args:
            request: Embedding request object

        Returns:
            Embedding result object

        Raises:
            EmbeddingError: If the API call fails
        """
        await self._enforce_rate_limit_async()

        url = f"{self.base_url}/embeddings"
        payload = {
            "input": request.input,
            "model": request.model,
            "encoding_format": request.encoding_format,
        }

        if request.dimensions is not None:
            payload["dimensions"] = request.dimensions
        if request.user is not None:
            payload["user"] = request.user

        try:
            session = await self._get_async_session()
            async with session.post(url, json=payload) as response:

                if response.status != 200:
                    error_text = await response.text()
                    try:
                        error_data = json.loads(error_text)
                        error_message = error_data.get('error', {}).get('message', 'Unknown error')
                    except json.JSONDecodeError:
                        error_message = error_text or f"HTTP {response.status}"

                    if response.status == 401:
                        raise EmbeddingError(f"Authentication failed: {error_message}")
                    elif response.status == 429:
                        raise EmbeddingError(f"Rate limit exceeded: {error_message}")
                    elif response.status >= 500:
                        raise EmbeddingError(f"Server error ({response.status}): {error_message}")
                    else:
                        raise EmbeddingError(f"API error ({response.status}): {error_message}")

                result_data = await response.json()

                # Convert to structured objects
                data: List[EmbeddingResponse] = []
                for item in result_data.get('data', []):
                    data.append(EmbeddingResponse(
                        index=item['index'],
                        embedding=item['embedding'],
                        object=item.get('object', 'embedding')
                    ))

                return EmbeddingResult(
                    object=result_data.get('object', 'list'),
                    data=data,
                    model=result_data['model'],
                    usage=result_data['usage']

                )

        except aiohttp.ClientError as e:
            raise EmbeddingError(f"Network error: {e}")
        except json.JSONDecodeError as e:
            raise EmbeddingError(f"Invalid JSON response: {e}")

    async def _enforce_rate_limit_async(self):
        """Enforce rate limiting between requests asynchronously."""
        current_time = time.time()
        time_since_last_request = current_time - self._last_request_time

        if time_since_last_request < self._request_interval:
            sleep_time = self._request_interval - time_since_last_request
            await asyncio.sleep(sleep_time)

        self._last_request_time = time.time()

    def embed_batch(self, requests: List[EmbeddingRequest]) -> List[Optional[EmbeddingResult]]:
        """
        Generate embeddings for multiple requests in batch.

        Args:
            requests: List of embedding requests

        Returns:
            List of embedding results

        Raises:
            EmbeddingError: If any API call fails
        """
        results: List[Optional[EmbeddingResult]] = []
        for request in requests:
            try:
                result = self.embed(request)
                results.append(result)
            except EmbeddingError as e:
                logger.error(f"Failed to embed batch item: {e}")
                # Return None for failed items to maintain order
                results.append(None)

        return results

    async def embed_batch_async(self, requests: List[EmbeddingRequest]) -> List[Optional[EmbeddingResult]]:
        """
        Generate embeddings for multiple requests in batch asynchronously.

        Args:
            requests: List of embedding requests

        Returns:
            List of embedding results

        Raises:
            EmbeddingError: If any API call fails
        """
        tasks = [self.embed_async(request) for request in requests]
        results: List[Optional[EmbeddingResult]] = []

        for coro in asyncio.as_completed(tasks):
            try:
                result = await coro
                results.append(result)
            except EmbeddingError as e:
                logger.error(f"Failed to embed batch item: {e}")
                results.append(None)

        return results

    def close(self):
        """Close HTTP sessions."""
        if hasattr(self, '_session'):
            self._session.close()

        if self._async_session and not self._async_session.closed:
            asyncio.run(self._async_session.close())

    async def aclose(self):
        """Close async HTTP session."""
        if self._async_session and not self._async_session.closed:
            await self._async_session.close()


def create_qwen_client(base_url: str = "http://127.0.0.1:11434/v1",
                      **kwargs) -> OpenAIEmbeddingClient:
    """
    Create a client specifically configured for Qwen embeddings.

    Args:
        base_url: Base URL for Qwen API
        **kwargs: Additional configuration options

    Returns:
        Configured OpenAIEmbeddingClient instance
    """
    params = {
        "timeout": 60.0,  # Qwen may need more time for processing
        "max_retries": 5,  # More retries for local server
        "rate_limit_per_minute": 30,  # Conservative rate limit
    }
    params.update(kwargs)
    return OpenAIEmbeddingClient(
        base_url=base_url,
        **params
    )
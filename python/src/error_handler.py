"""
统一的错误处理和重试机制
提供详细的错误信息、重试逻辑和错误分类
"""
import logging
import time
from typing import Optional, Callable, TypeVar, Any, Dict, Tuple, Type, Union
from functools import wraps
from enum import Enum

logger = logging.getLogger(__name__)

T = TypeVar('T')


class ErrorCategory(str, Enum):
    """错误分类"""
    NETWORK = "network"  # 网络错误
    BLOCKCHAIN = "blockchain"  # 区块链相关错误
    VALIDATION = "validation"  # 验证错误
    DATABASE = "database"  # 数据库错误
    CONFIGURATION = "configuration"  # 配置错误
    BUSINESS_LOGIC = "business_logic"  # 业务逻辑错误
    UNKNOWN = "unknown"  # 未知错误


class RetryableError(Exception):
    """可重试的错误"""
    def __init__(
        self, 
        message: str, 
        category: ErrorCategory = ErrorCategory.UNKNOWN, 
        original_error: Optional[Exception] = None
    ) -> None:
        super().__init__(message)
        self.category: ErrorCategory = category
        self.original_error: Optional[Exception] = original_error


class NonRetryableError(Exception):
    """不可重试的错误"""
    def __init__(
        self, 
        message: str, 
        category: ErrorCategory = ErrorCategory.UNKNOWN,
        original_error: Optional[Exception] = None
    ) -> None:
        super().__init__(message)
        self.category: ErrorCategory = category
        self.original_error: Optional[Exception] = original_error


class ErrorHandler:
    """错误处理器"""
    
    @staticmethod
    def classify_error(error: Exception) -> ErrorCategory:
        """分类错误"""
        error_type = type(error).__name__
        error_msg = str(error).lower()
        
        # 网络错误
        if any(keyword in error_msg for keyword in ['connection', 'timeout', 'network', 'unreachable']):
            return ErrorCategory.NETWORK
        
        # 区块链错误
        if any(keyword in error_msg for keyword in ['transaction', 'block', 'gas', 'nonce', 'revert']):
            return ErrorCategory.BLOCKCHAIN
        
        # 验证错误
        if any(keyword in error_msg for keyword in ['invalid', 'validation', 'required', 'missing']):
            return ErrorCategory.VALIDATION
        
        # 数据库错误
        if any(keyword in error_msg for keyword in ['database', 'sql', 'connection pool']):
            return ErrorCategory.DATABASE
        
        # 配置错误
        if any(keyword in error_msg for keyword in ['config', 'environment', 'not found']):
            return ErrorCategory.CONFIGURATION
        
        return ErrorCategory.UNKNOWN
    
    @staticmethod
    def is_retryable(error: Exception) -> bool:
        """判断错误是否可重试"""
        category = ErrorHandler.classify_error(error)
        
        # 网络错误通常可重试
        if category == ErrorCategory.NETWORK:
            return True
        
        # 区块链错误中的某些情况可重试（如nonce错误）
        if category == ErrorCategory.BLOCKCHAIN:
            error_msg = str(error).lower()
            if 'nonce' in error_msg or 'timeout' in error_msg:
                return True
        
        # 数据库连接错误可重试
        if category == ErrorCategory.DATABASE:
            error_msg = str(error).lower()
            if 'connection' in error_msg or 'timeout' in error_msg:
                return True
        
        return False
    
    @staticmethod
    def format_error(error: Exception, context: Optional[Dict[str, Any]] = None) -> str:
        """格式化错误信息"""
        error_type = type(error).__name__
        error_msg = str(error)
        category = ErrorHandler.classify_error(error)
        
        parts = [
            f"错误类型: {error_type}",
            f"错误分类: {category.value}",
            f"错误信息: {error_msg}"
        ]
        
        if context:
            context_str = ", ".join(f"{k}={v}" for k, v in context.items())
            parts.append(f"上下文: {context_str}")
        
        if hasattr(error, 'original_error') and error.original_error:
            parts.append(f"原始错误: {type(error.original_error).__name__}: {error.original_error}")
        
        return " | ".join(parts)


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable[[Exception, int], None]] = None
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    重试装饰器
    
    Args:
        max_attempts: 最大尝试次数
        delay: 初始延迟（秒）
        backoff: 延迟倍数
        exceptions: 要捕获的异常类型
        on_retry: 重试时的回调函数
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            last_exception = None
            current_delay = delay
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    # 检查是否可重试
                    if not ErrorHandler.is_retryable(e):
                        logger.error(f"不可重试的错误: {ErrorHandler.format_error(e)}")
                        raise
                    
                    if attempt < max_attempts:
                        logger.warning(
                            f"尝试 {attempt}/{max_attempts} 失败，{current_delay:.2f}秒后重试: "
                            f"{ErrorHandler.format_error(e)}"
                        )
                        
                        if on_retry:
                            try:
                                on_retry(e, attempt)
                            except Exception as callback_error:
                                logger.warning(f"重试回调函数出错: {callback_error}")
                        
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"所有 {max_attempts} 次尝试均失败: {ErrorHandler.format_error(e)}"
                        )
            
            # 如果所有重试都失败，抛出最后一个异常
            raise last_exception
        
        return wrapper
    return decorator


def safe_execute(
    func: Callable[..., T],
    default: Optional[T] = None,
    log_error: bool = True,
    context: Optional[Dict[str, Any]] = None
) -> Optional[T]:
    """
    安全执行函数，捕获异常并返回默认值
    
    Args:
        func: 要执行的函数
        default: 出错时返回的默认值
        log_error: 是否记录错误日志
        context: 上下文信息（用于错误日志）
    
    Returns:
        函数返回值或默认值
    """
    try:
        return func()
    except Exception as e:
        if log_error:
            error_msg = ErrorHandler.format_error(e, context)
            logger.error(f"安全执行失败: {error_msg}")
        return default


class ErrorContext:
    """错误上下文管理器"""
    
    def __init__(self, operation: str, **kwargs: Any) -> None:
        self.operation: str = operation
        self.context: Dict[str, Any] = kwargs
        self.start_time: Optional[float] = None
    
    def __enter__(self) -> 'ErrorContext':
        self.start_time = time.time()
        logger.debug(f"开始操作: {self.operation}")
        return self
    
    def __exit__(
        self, 
        exc_type: Optional[Type[BaseException]], 
        exc_val: Optional[BaseException], 
        exc_tb: Optional[Any]
    ) -> bool:
        duration = time.time() - self.start_time if self.start_time else 0
        
        if exc_type is None:
            logger.debug(f"操作成功: {self.operation} (耗时: {duration:.2f}秒)")
        else:
            if exc_val is not None:
                error_msg = ErrorHandler.format_error(exc_val, self.context)
                logger.error(f"操作失败: {self.operation} (耗时: {duration:.2f}秒) - {error_msg}")
        
        return False  # 不抑制异常


# 便捷函数
def handle_error(error: Exception, context: Optional[Dict[str, Any]] = None) -> str:
    """处理错误并返回格式化的错误信息"""
    return ErrorHandler.format_error(error, context)


def is_retryable_error(error: Exception) -> bool:
    """判断错误是否可重试"""
    return ErrorHandler.is_retryable(error)


def classify_error(error: Exception) -> ErrorCategory:
    """分类错误"""
    return ErrorHandler.classify_error(error)

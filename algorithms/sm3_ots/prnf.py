"""
伪随机数生成函数 (PRNF - Pseudo-Random Number Function)

使用HMAC-SHA256实现密码学安全的伪随机数生成。
"""

import hmac
import hashlib


def prnf(seed: bytes, index: int) -> bytes:
    """
    伪随机数生成函数
    
    根据GUIDE.md中的定义：
    PRNF(Seed, i) = HMAC-SHA256(Seed, Seed || i)
    其中 || 表示连接操作，i 为4字节大端序整数
    
    Args:
        seed: 32字节的秘密种子
        index: 索引值（0-47）
        
    Returns:
        32字节的伪随机数据，作为私钥块ski
        
    Raises:
        ValueError: 如果seed长度不是32字节
    """
    if len(seed) != 32:
        raise ValueError(f"Seed must be 32 bytes, got {len(seed)} bytes")
    
    # 将index转换为4字节大端序整数
    index_bytes = index.to_bytes(4, 'big')
    
    # 构造数据：Seed || i
    data = seed + index_bytes
    
    # 使用HMAC-SHA256生成伪随机数
    # HMAC(key, message) = HMAC(Seed, Seed || i)
    return hmac.new(seed, data, hashlib.sha256).digest()


"""
签名验证算法 (Verify)

从签名值中还原公钥并与原始公钥进行比较。
"""

from typing import List

from .utils import (
    compute_message_digest,
    get_binary_steps,
    get_hex_steps,
    hash_chain
)


def verify(message: bytes, sigma: List[bytes], pk: List[bytes]) -> bool:
    """
    签名验证算法
    
    算法步骤：
    1. 计算消息M的SM3摘要值：m = H(M)
    2. 计算step值（与签名生成相同）
    3. 前32个验证公钥：对签名块σi进行(255-step[i])次哈希运算得到pk'i
    4. 后16个验证公钥：对签名块σi+32进行(255-step[i+32])次哈希运算得到pk'i+32
    5. 比较计算出的验证公钥pk'与原始公钥pk是否完全相等
    
    Args:
        message: 原始消息
        sigma: 48个签名块（每个32字节）
        pk: 48个公钥块（每个32字节）
        
    Returns:
        True如果签名有效，False如果签名无效
        
    Raises:
        ValueError: 如果签名块或公钥块数量不是48个，或某个块长度不是32字节
    """
    if len(sigma) != 48:
        raise ValueError(f"Signature must contain 48 blocks, got {len(sigma)}")
    if len(pk) != 48:
        raise ValueError(f"Public key must contain 48 blocks, got {len(pk)}")
    
    for i, sigmai in enumerate(sigma):
        if len(sigmai) != 32:
            raise ValueError(f"Signature block {i} must be 32 bytes, got {len(sigmai)}")
    
    for i, pki in enumerate(pk):
        if len(pki) != 32:
            raise ValueError(f"Public key block {i} must be 32 bytes, got {len(pki)}")
    
    # 1. 计算消息摘要
    m = compute_message_digest(message)
    
    # 2. 计算step值（与签名生成相同）
    binary_steps = get_binary_steps(m)
    hex_steps = get_hex_steps(m)
    
    # 3. 前32个验证公钥
    pk_prime = []
    for i in range(32):
        step = binary_steps[i]
        remaining = 255 - step
        # 对签名块进行remaining次哈希运算得到验证公钥块
        pk_prime_i = hash_chain(sigma[i], remaining)
        pk_prime.append(pk_prime_i)
    
    # 4. 后16个验证公钥
    for i in range(16):
        step = hex_steps[i]
        remaining = 255 - step
        # 对签名块进行remaining次哈希运算得到验证公钥块
        pk_prime_i = hash_chain(sigma[32 + i], remaining)
        pk_prime.append(pk_prime_i)
    
    # 5. 常量时间比较（避免时序攻击）
    return constant_time_compare(pk_prime, pk)


def constant_time_compare(a: List[bytes], b: List[bytes]) -> bool:
    """
    常量时间比较两个字节列表
    
    使用常量时间比较避免时序攻击。
    注意：在Python中完全实现常量时间比较是困难的，此实现尽可能接近。
    
    Args:
        a: 第一个字节列表
        b: 第二个字节列表
        
    Returns:
        True如果两个列表完全相等，False否则
    """
    # 长度不匹配直接返回False（这是安全的，因为长度是公开信息）
    if len(a) != len(b):
        return False
    
    result = 0
    # 处理所有块，不提前返回
    for ai, bi in zip(a, b):
        # 块长度不匹配
        if len(ai) != len(bi):
            result |= 1
            continue
        # 逐字节比较，使用异或运算
        for aj, bj in zip(ai, bi):
            result |= aj ^ bj
    
    return result == 0


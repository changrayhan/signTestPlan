"""
签名生成算法 (Sign)

将消息摘要的信息映射到哈希链节点的过程。
"""

from typing import List

from .utils import (
    compute_message_digest,
    get_binary_steps,
    get_hex_steps,
    hash_chain
)


def sign(message: bytes, sk: List[bytes]) -> List[bytes]:
    """
    签名生成算法
    
    算法步骤：
    1. 计算消息M的SM3摘要值：m = H(M)
    2. 前32个签名块：使用消息摘要的二进制信息
       - 将32字节消息摘要的每个字节值作为step[i]
       - 对私钥块ski进行step[i]次哈希运算得到签名块σi
    3. 后16个签名块：使用消息摘要的十六进制信息
       - 计算每个十六进制字符的位置和，模255得到step[i+32]
       - 对私钥块ski+32进行step[i+32]次哈希运算得到签名块σi+32
    
    Args:
        message: 待签名的消息
        sk: 48个私钥块（每个32字节）
        
    Returns:
        48个签名块（每个32字节）
        
    Raises:
        ValueError: 如果私钥块数量不是48个，或某个私钥块长度不是32字节
    """
    if len(sk) != 48:
        raise ValueError(f"Private key must contain 48 blocks, got {len(sk)}")
    
    for i, ski in enumerate(sk):
        if len(ski) != 32:
            raise ValueError(f"Private key block {i} must be 32 bytes, got {len(ski)}")
    
    # 1. 计算消息摘要
    m = compute_message_digest(message)
    
    # 2. 前32个签名块（基于二进制信息）
    sigma = []
    binary_steps = get_binary_steps(m)
    
    for i in range(32):
        step = binary_steps[i]
        # 对私钥块进行step次哈希运算
        sigmai = hash_chain(sk[i], step)
        sigma.append(sigmai)
    
    # 3. 后16个签名块（基于十六进制信息）
    hex_steps = get_hex_steps(m)
    
    for i in range(16):
        step = hex_steps[i]
        # 对私钥块进行step次哈希运算
        sigmai = hash_chain(sk[32 + i], step)
        sigma.append(sigmai)
    
    return sigma


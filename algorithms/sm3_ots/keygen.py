"""
密钥生成算法 (KeyGen)

生成48个私钥块和48个公钥块。
"""

import os
from typing import Tuple, List

from .prnf import prnf
from .utils import hash_chain


def keygen(seed: bytes = None) -> Tuple[List[bytes], List[bytes]]:
    """
    密钥生成算法
    
    算法步骤：
    1. 生成或使用提供的随机种子Seed（32字节）
    2. 使用PRNF函数生成48个私钥块：ski = PRNF(Seed, i)
    3. 对每个私钥块进行255次SM3哈希运算生成公钥块：pki = H^255(ski)
    
    Args:
        seed: 可选的32字节随机种子。如果为None，则使用os.urandom(32)生成
        
    Returns:
        (私钥列表, 公钥列表)，每个列表包含48个32字节的块
        
    Raises:
        ValueError: 如果提供的seed长度不是32字节
    """
    # 1. 生成或使用提供的随机种子
    if seed is None:
        seed = os.urandom(32)
    elif len(seed) != 32:
        raise ValueError(f"Seed must be 32 bytes, got {len(seed)} bytes")
    
    # 2. 生成48个私钥块
    sk = []
    for i in range(48):
        ski = prnf(seed, i)
        sk.append(ski)
    
    # 3. 生成48个公钥块（对每个私钥块进行255次哈希运算）
    pk = []
    for i in range(48):
        pki = hash_chain(sk[i], 255)
        pk.append(pki)
    
    return sk, pk


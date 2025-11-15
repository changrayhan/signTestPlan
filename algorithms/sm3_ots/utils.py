"""
工具函数：消息摘要处理和哈希链计算
"""

from gmssl.sm3 import sm3_hash


def compute_message_digest(message: bytes) -> bytes:
    """
    计算消息的SM3摘要值
    
    Args:
        message: 待签名的消息
        
    Returns:
        32字节的SM3摘要值
    """
    # sm3_hash函数接受字节列表，返回十六进制字符串
    hex_digest = sm3_hash(list(message))
    # 将十六进制字符串转换为bytes
    return bytes.fromhex(hex_digest)


def hash_chain(data: bytes, steps: int) -> bytes:
    """
    计算哈希链：对数据进行指定次数的SM3哈希运算
    
    节点i+1 = H(节点i)，其中H为SM3哈希函数
    
    Args:
        data: 输入数据（32字节）
        steps: 哈希运算次数（0-255）
        
    Returns:
        经过steps次哈希运算后的数据（32字节）
    """
    if steps == 0:
        return data
    
    current = data
    for _ in range(steps):
        # sm3_hash接受字节列表，返回十六进制字符串
        hex_result = sm3_hash(list(current))
        # 转换为bytes
        current = bytes.fromhex(hex_result)
    
    return current


def get_binary_steps(digest: bytes) -> list[int]:
    """
    提取前32个step值（基于消息摘要的二进制信息）
    
    将32字节的消息摘要m按字节读取，每个字节值（0-255）直接作为step[i]
    即：step[i] = m[i]（m[i]为第i个字节的整数值）
    
    Args:
        digest: 32字节的消息摘要
        
    Returns:
        包含32个step值的列表，每个值在0-255之间
    """
    if len(digest) != 32:
        raise ValueError(f"Digest must be 32 bytes, got {len(digest)} bytes")
    
    # 直接使用每个字节的整数值作为step
    return list(digest)


def get_hex_steps(digest: bytes) -> list[int]:
    """
    计算后16个step值（基于消息摘要的十六进制信息）
    
    将32字节的消息摘要转换为64个十六进制字符（小写）
    对于每个十六进制字符（0-9, a-f），计算其在字符串中所有出现位置的和
    位置从1开始计数（第一个字符位置为1，最后一个字符位置为64）
    将位置和模255得到step[i+32]
    
    Args:
        digest: 32字节的消息摘要
        
    Returns:
        包含16个step值的列表，每个值在0-254之间（模255后的结果）
    """
    if len(digest) != 32:
        raise ValueError(f"Digest must be 32 bytes, got {len(digest)} bytes")
    
    # 转换为小写十六进制字符串（64个字符）
    m_hex = digest.hex().lower()
    
    # 十六进制符号数组
    hex_symbols = "0123456789abcdef"
    
    steps = []
    for i in range(16):
        symbol = hex_symbols[i]
        positions_sum = 0
        
        # 计算字符在所有位置的和（位置从1开始）
        for pos, char in enumerate(m_hex, 1):
            if char == symbol:
                positions_sum += pos
        
        # 将位置和模255
        step = positions_sum % 255
        steps.append(step)
    
    return steps


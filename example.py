#!/usr/bin/env python3
"""
SM3-OTS签名方案使用示例

注意：此示例使用旧的直接导入方式。
推荐使用测试系统：python main.py --algorithm algorithms/sm3_ots
"""

from algorithms.sm3_ots.keygen import keygen
from algorithms.sm3_ots.sign import sign
from algorithms.sm3_ots.verify import verify
from algorithms.sm3_ots.utils import compute_message_digest


def main():
    print("=== SM3-OTS 签名方案示例 ===\n")
    
    # 1. 生成密钥对
    print("1. 生成密钥对...")
    sk, pk = keygen()
    print(f"   私钥大小: {sum(len(s) for s in sk)} 字节 (48个块 × 32字节)")
    print(f"   公钥大小: {sum(len(p) for p in pk)} 字节 (48个块 × 32字节)")
    
    # 2. 准备消息
    message = b"Hello World!"
    print(f"\n2. 待签名消息: {message.decode()}")
    
    # 3. 计算消息摘要
    digest = compute_message_digest(message)
    print(f"   SM3摘要值: {digest.hex()}")
    
    # 4. 生成签名
    print("\n3. 生成签名...")
    sigma = sign(message, sk)
    print(f"   签名大小: {sum(len(s) for s in sigma)} 字节 (48个块 × 32字节)")
    
    # 5. 验证签名
    print("\n4. 验证签名...")
    is_valid = verify(message, sigma, pk)
    print(f"   验证结果: {'✓ 签名有效' if is_valid else '✗ 签名无效'}")
    
    # 6. 测试篡改检测
    print("\n5. 测试篡改检测...")
    tampered_message = b"Hello World?"
    is_valid_tampered = verify(tampered_message, sigma, pk)
    print(f"   篡改消息验证: {'✗ 检测到篡改' if not is_valid_tampered else '✗ 未检测到篡改（错误）'}")
    
    print("\n=== 示例完成 ===")


if __name__ == "__main__":
    main()


"""
SM3-OTS算法适配器

将SM3-OTS实现封装为符合BaseAlgorithm接口的适配器类。
"""

import sys
import os
from typing import Tuple, List, Dict, Any, Optional

# 添加项目根目录到路径，以便导入test_framework
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from test_framework.base_algorithm import BaseAlgorithm

# 使用importlib直接加载模块文件，避免相对导入问题
import importlib.util

_adapter_dir = os.path.dirname(os.path.abspath(__file__))

def _load_module(name):
    """加载算法模块"""
    file_path = os.path.join(_adapter_dir, f"{name}.py")
    spec = importlib.util.spec_from_file_location(name, file_path)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        # 设置__package__属性，使相对导入能够工作
        module.__package__ = 'algorithms.sm3_ots'
        spec.loader.exec_module(module)
        return module
    return None

# 按依赖顺序加载模块
_prnf_module = _load_module('prnf')
_keygen_module = _load_module('keygen')
_utils_module = _load_module('utils')
_sign_module = _load_module('sign')
_verify_module = _load_module('verify')

sm3_keygen = _keygen_module.keygen if _keygen_module else None
sm3_sign = _sign_module.sign if _sign_module else None
sm3_verify = _verify_module.verify if _verify_module else None
sm3_compute_message_digest = _utils_module.compute_message_digest if _utils_module else None


class SM3OTSAdapter(BaseAlgorithm):
    """
    SM3-OTS算法适配器
    """
    
    def __init__(self, algorithm_path: str):
        """
        初始化SM3-OTS适配器
        
        Args:
            algorithm_path: 算法目录路径
        """
        super().__init__(algorithm_path)
    
    def keygen(self, seed: Optional[bytes] = None, params: Optional[Dict[str, Any]] = None) -> Tuple[List[bytes], List[bytes]]:
        """
        密钥生成算法
        
        Args:
            seed: 可选的32字节随机种子
            params: 可选的参数集字典（当前实现不使用，保留接口兼容性）
            
        Returns:
            (私钥列表, 公钥列表)，每个列表包含48个32字节的块
        """
        # SM3-OTS当前只有一个参数集，params参数保留用于未来扩展
        return sm3_keygen(seed=seed)
    
    def sign(self, message: bytes, private_key: List[bytes], params: Optional[Dict[str, Any]] = None) -> List[bytes]:
        """
        签名生成算法
        
        Args:
            message: 待签名的消息
            private_key: 48个私钥块（每个32字节）
            params: 可选的参数集字典（当前实现不使用，保留接口兼容性）
            
        Returns:
            48个签名块（每个32字节）
        """
        return sm3_sign(message, private_key)
    
    def verify(self, message: bytes, signature: List[bytes], public_key: List[bytes], params: Optional[Dict[str, Any]] = None) -> bool:
        """
        签名验证算法
        
        Args:
            message: 原始消息
            signature: 48个签名块（每个32字节）
            public_key: 48个公钥块（每个32字节）
            params: 可选的参数集字典（当前实现不使用，保留接口兼容性）
            
        Returns:
            True如果签名有效，False如果签名无效
        """
        return sm3_verify(message, signature, public_key)
    
    def get_key_sizes(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, int]:
        """
        获取密钥和签名尺寸信息
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            包含密钥和签名尺寸的字典
        """
        # SM3-OTS的尺寸是固定的
        return {
            'private_key_size': 48 * 32,  # 48个块 × 32字节
            'public_key_size': 48 * 32,   # 48个块 × 32字节
            'signature_size': 48 * 32     # 48个块 × 32字节
        }
    
    def compute_message_digest(self, message: bytes) -> bytes:
        """
        计算消息摘要（用于性能测试中的哈希计算时间测试）
        
        Args:
            message: 待计算摘要的消息
            
        Returns:
            消息摘要值
        """
        return sm3_compute_message_digest(message)


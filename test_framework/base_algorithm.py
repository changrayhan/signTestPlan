"""
算法基类接口定义

所有参与测试的签名算法必须实现此接口。
"""

from abc import ABC, abstractmethod
from typing import Tuple, List, Dict, Any, Optional
import json
import os


class BaseAlgorithm(ABC):
    """
    签名算法基类
    
    所有签名算法必须继承此类并实现所有抽象方法。
    """
    
    def __init__(self, algorithm_path: str):
        """
        初始化算法实例
        
        Args:
            algorithm_path: 算法目录路径
        """
        self.algorithm_path = algorithm_path
        self.algorithm_name = os.path.basename(algorithm_path.rstrip('/'))
        self._params_config = self._load_params_config()
    
    def _load_params_config(self) -> Dict[str, Any]:
        """
        加载参数配置文件
        
        Returns:
            参数配置字典，如果文件不存在则返回空字典
        """
        params_file = os.path.join(self.algorithm_path, 'params.json')
        if os.path.exists(params_file):
            try:
                with open(params_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Failed to load params.json: {e}")
                return {}
        return {}
    
    @abstractmethod
    def keygen(self, seed: Optional[bytes] = None, params: Optional[Dict[str, Any]] = None) -> Tuple[Any, Any]:
        """
        密钥生成算法
        
        Args:
            seed: 可选的随机种子
            params: 可选的参数集字典
            
        Returns:
            (private_key, public_key) 元组
        """
        pass
    
    @abstractmethod
    def sign(self, message: bytes, private_key: Any, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        签名生成算法
        
        Args:
            message: 待签名的消息
            private_key: 私钥
            params: 可选的参数集字典
            
        Returns:
            签名值
        """
        pass
    
    @abstractmethod
    def verify(self, message: bytes, signature: Any, public_key: Any, params: Optional[Dict[str, Any]] = None) -> bool:
        """
        签名验证算法
        
        Args:
            message: 原始消息
            signature: 签名值
            public_key: 公钥
            params: 可选的参数集字典
            
        Returns:
            True如果签名有效，False否则
        """
        pass
    
    def get_available_params(self) -> List[Dict[str, Any]]:
        """
        获取算法支持的所有参数集列表
        
        Returns:
            参数集列表，每个参数集是一个字典
        """
        if 'params' in self._params_config:
            return self._params_config['params']
        # 如果没有定义参数集，返回默认参数集
        return [self.get_default_params()]
    
    def get_default_params(self) -> Dict[str, Any]:
        """
        获取默认参数集
        
        Returns:
            默认参数集字典
        """
        if 'default' in self._params_config:
            default_name = self._params_config['default']
            for param_set in self._params_config.get('params', []):
                if param_set.get('name') == default_name:
                    return param_set
        
        # 如果没有定义，返回空字典作为默认参数
        return {'name': 'default', 'description': 'Default parameter set'}
    
    def get_params_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        根据名称获取参数集
        
        Args:
            name: 参数集名称
            
        Returns:
            参数集字典，如果不存在则返回None
        """
        for param_set in self.get_available_params():
            if param_set.get('name') == name:
                return param_set
        return None
    
    def validate_params(self, params: Dict[str, Any]) -> bool:
        """
        验证参数集是否有效
        
        Args:
            params: 待验证的参数集字典
            
        Returns:
            True如果参数集有效，False否则
        """
        # 默认实现：检查参数集是否在可用参数列表中
        if not params:
            return True
        
        param_name = params.get('name')
        if param_name:
            return self.get_params_by_name(param_name) is not None
        
        return True
    
    def get_key_sizes(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, int]:
        """
        获取指定参数集下的密钥和签名尺寸信息
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            包含以下键的字典：
            - private_key_size: 私钥大小（字节）
            - public_key_size: 公钥大小（字节）
            - signature_size: 签名大小（字节）
        """
        # 默认实现：生成密钥并计算大小
        # 子类可以重写此方法以提供更高效的实现
        try:
            sk, pk = self.keygen(params=params)
            sig = self.sign(b"test", sk, params=params)
            
            return {
                'private_key_size': self._calculate_size(sk),
                'public_key_size': self._calculate_size(pk),
                'signature_size': self._calculate_size(sig)
            }
        except Exception:
            return {
                'private_key_size': 0,
                'public_key_size': 0,
                'signature_size': 0
            }
    
    def _calculate_size(self, obj: Any) -> int:
        """
        计算对象的大小（字节）
        
        Args:
            obj: 待计算的对象（可能是bytes、list、dict等）
            
        Returns:
            对象的大小（字节）
        """
        if isinstance(obj, bytes):
            return len(obj)
        elif isinstance(obj, (list, tuple)):
            return sum(self._calculate_size(item) for item in obj)
        elif isinstance(obj, dict):
            return sum(self._calculate_size(v) for v in obj.values())
        else:
            # 尝试获取len属性
            try:
                return len(obj)
            except:
                return 0
    
    def get_algorithm_info(self) -> Dict[str, Any]:
        """
        获取算法基本信息
        
        Returns:
            包含算法信息的字典：
            - name: 算法名称
            - description: 算法描述
            - version: 算法版本
            - author: 作者信息
            - security_levels: 支持的安全级别列表
        """
        info = {
            'name': self.algorithm_name,
            'description': self._params_config.get('description', ''),
            'version': self._params_config.get('version', '1.0.0'),
            'author': self._params_config.get('author', ''),
            'security_levels': []
        }
        
        # 从参数集中提取安全级别
        for param_set in self.get_available_params():
            security_level = param_set.get('security_level')
            if security_level and security_level not in info['security_levels']:
                info['security_levels'].append(security_level)
        
        return info


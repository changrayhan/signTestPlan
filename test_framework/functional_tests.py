"""
功能完整性测试模块

参考NIST的KAT（Known Answer Test）和FMT（Functional Mode Test）测试方法。
"""

from typing import Dict, Any, List, Tuple
import os


class FunctionalTests:
    """
    功能完整性测试类
    """
    
    def __init__(self, algorithm, test_messages: List[bytes] = None):
        """
        初始化功能测试
        
        Args:
            algorithm: 实现了BaseAlgorithm接口的算法实例
            test_messages: 测试消息列表，如果为None则使用默认消息集
        """
        self.algorithm = algorithm
        self.test_messages = test_messages or self._get_default_messages()
        self.results = {
            'basic_functionality': {},
            'boundary_tests': {},
            'consistency_tests': {},
            'error_handling': {},
            'overall_status': 'PASS'
        }
    
    def _get_default_messages(self) -> List[bytes]:
        """
        获取默认测试消息集
        
        Returns:
            测试消息列表
        """
        return [
            b"",  # 空消息
            b"Hello World!",  # 基本ASCII消息
            "测试消息".encode('utf-8'),  # UTF-8消息
            b"A" * 100,  # 长消息
            b"\x00\x01\x02\x03",  # 二进制数据
            b"Special chars: !@#$%^&*()",  # 特殊字符
        ]
    
    def run_all_tests(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        运行所有功能测试
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        print("  运行功能完整性测试...")
        
        # 基本功能测试
        self.results['basic_functionality'] = self.test_basic_functionality(params)
        
        # 边界测试
        self.results['boundary_tests'] = self.test_boundary_cases(params)
        
        # 一致性测试
        self.results['consistency_tests'] = self.test_consistency(params)
        
        # 错误处理测试
        self.results['error_handling'] = self.test_error_handling(params)
        
        # 确定总体状态
        all_passed = (
            self.results['basic_functionality'].get('status') == 'PASS' and
            self.results['boundary_tests'].get('status') == 'PASS' and
            self.results['consistency_tests'].get('status') == 'PASS' and
            self.results['error_handling'].get('status') == 'PASS'
        )
        self.results['overall_status'] = 'PASS' if all_passed else 'FAIL'
        
        return self.results
    
    def test_basic_functionality(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        基本功能测试：验证密钥生成、签名、验证的正确性
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'errors': []
        }
        
        try:
            # 测试密钥生成
            sk, pk = self.algorithm.keygen(params=params)
            result['tests'].append({
                'name': '密钥生成',
                'status': 'PASS',
                'message': f'成功生成密钥对（私钥: {len(sk)}块, 公钥: {len(pk)}块）'
            })
            
            # 测试签名和验证
            for i, message in enumerate(self.test_messages[:3]):  # 测试前3个消息
                try:
                    # 生成签名
                    signature = self.algorithm.sign(message, sk, params=params)
                    
                    # 验证签名
                    is_valid = self.algorithm.verify(message, signature, pk, params=params)
                    
                    if is_valid:
                        result['tests'].append({
                            'name': f'消息{i+1}签名验证',
                            'status': 'PASS',
                            'message': f'消息长度: {len(message)}字节'
                        })
                    else:
                        result['status'] = 'FAIL'
                        error_msg = f'消息{i+1}签名验证失败'
                        result['errors'].append(error_msg)
                        result['tests'].append({
                            'name': f'消息{i+1}签名验证',
                            'status': 'FAIL',
                            'message': error_msg
                        })
                except Exception as e:
                    result['status'] = 'FAIL'
                    error_msg = f'消息{i+1}测试异常: {str(e)}'
                    result['errors'].append(error_msg)
                    result['tests'].append({
                        'name': f'消息{i+1}签名验证',
                        'status': 'FAIL',
                        'message': error_msg
                    })
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['errors'].append(f'基本功能测试异常: {str(e)}')
        
        return result
    
    def test_boundary_cases(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        边界测试：测试空消息、长消息、特殊字符等边界情况
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'errors': []
        }
        
        try:
            sk, pk = self.algorithm.keygen(params=params)
            
            # 测试所有边界消息
            for i, message in enumerate(self.test_messages):
                try:
                    signature = self.algorithm.sign(message, sk, params=params)
                    is_valid = self.algorithm.verify(message, signature, pk, params=params)
                    
                    if is_valid:
                        result['tests'].append({
                            'name': f'边界消息{i+1}',
                            'status': 'PASS',
                            'message': f'长度: {len(message)}字节'
                        })
                    else:
                        result['status'] = 'FAIL'
                        error_msg = f'边界消息{i+1}验证失败'
                        result['errors'].append(error_msg)
                        result['tests'].append({
                            'name': f'边界消息{i+1}',
                            'status': 'FAIL',
                            'message': error_msg
                        })
                except Exception as e:
                    result['status'] = 'FAIL'
                    error_msg = f'边界消息{i+1}异常: {str(e)}'
                    result['errors'].append(error_msg)
                    result['tests'].append({
                        'name': f'边界消息{i+1}',
                        'status': 'FAIL',
                        'message': error_msg
                    })
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['errors'].append(f'边界测试异常: {str(e)}')
        
        return result
    
    def test_consistency(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        一致性测试：验证相同输入产生相同输出
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'errors': []
        }
        
        try:
            # 使用固定种子测试密钥生成一致性
            seed = b'\x00' * 32
            sk1, pk1 = self.algorithm.keygen(seed=seed, params=params)
            sk2, pk2 = self.algorithm.keygen(seed=seed, params=params)
            
            # 验证密钥一致性
            if self._compare_keys(sk1, sk2) and self._compare_keys(pk1, pk2):
                result['tests'].append({
                    'name': '密钥生成一致性',
                    'status': 'PASS',
                    'message': '相同种子生成相同密钥'
                })
            else:
                result['status'] = 'FAIL'
                error_msg = '相同种子生成不同密钥'
                result['errors'].append(error_msg)
                result['tests'].append({
                    'name': '密钥生成一致性',
                    'status': 'FAIL',
                    'message': error_msg
                })
            
            # 测试签名一致性
            message = b"Test message"
            sig1 = self.algorithm.sign(message, sk1, params=params)
            sig2 = self.algorithm.sign(message, sk1, params=params)
            
            if self._compare_signatures(sig1, sig2):
                result['tests'].append({
                    'name': '签名生成一致性',
                    'status': 'PASS',
                    'message': '相同消息和密钥生成相同签名'
                })
            else:
                result['status'] = 'FAIL'
                error_msg = '相同消息和密钥生成不同签名'
                result['errors'].append(error_msg)
                result['tests'].append({
                    'name': '签名生成一致性',
                    'status': 'FAIL',
                    'message': error_msg
                })
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['errors'].append(f'一致性测试异常: {str(e)}')
        
        return result
    
    def test_error_handling(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        错误处理测试：测试无效输入、格式错误检测
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'errors': []
        }
        
        try:
            sk, pk = self.algorithm.keygen(params=params)
            message = b"Test message"
            signature = self.algorithm.sign(message, sk, params=params)
            
            # 测试篡改消息检测
            tampered_message = b"Tampered message"
            is_valid = self.algorithm.verify(tampered_message, signature, pk, params=params)
            if not is_valid:
                result['tests'].append({
                    'name': '消息篡改检测',
                    'status': 'PASS',
                    'message': '成功检测到消息篡改'
                })
            else:
                result['status'] = 'FAIL'
                error_msg = '未能检测到消息篡改'
                result['errors'].append(error_msg)
                result['tests'].append({
                    'name': '消息篡改检测',
                    'status': 'FAIL',
                    'message': error_msg
                })
            
            # 测试篡改签名检测
            if isinstance(signature, list) and len(signature) > 0:
                tampered_sig = signature.copy()
                tampered_sig[0] = bytes([(b ^ 0xFF) for b in tampered_sig[0]])
                is_valid = self.algorithm.verify(message, tampered_sig, pk, params=params)
                if not is_valid:
                    result['tests'].append({
                        'name': '签名篡改检测',
                        'status': 'PASS',
                        'message': '成功检测到签名篡改'
                    })
                else:
                    result['status'] = 'FAIL'
                    error_msg = '未能检测到签名篡改'
                    result['errors'].append(error_msg)
                    result['tests'].append({
                        'name': '签名篡改检测',
                        'status': 'FAIL',
                        'message': error_msg
                    })
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['errors'].append(f'错误处理测试异常: {str(e)}')
        
        return result
    
    def _compare_keys(self, key1: Any, key2: Any) -> bool:
        """比较两个密钥是否相等"""
        if isinstance(key1, list) and isinstance(key2, list):
            if len(key1) != len(key2):
                return False
            return all(k1 == k2 for k1, k2 in zip(key1, key2))
        return key1 == key2
    
    def _compare_signatures(self, sig1: Any, sig2: Any) -> bool:
        """比较两个签名是否相等"""
        return self._compare_keys(sig1, sig2)


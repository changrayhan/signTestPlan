"""
安全性测试模块

参考NISTTestPlan.md的安全测试要求，包括EUF-CMA测试、密钥重用测试等。
"""

from typing import Dict, Any, List
import random
import hashlib


class SecurityTests:
    """
    安全性测试类
    """
    
    def __init__(self, algorithm, max_forgery_attempts: int = 1000):
        """
        初始化安全性测试
        
        Args:
            algorithm: 实现了BaseAlgorithm接口的算法实例
            max_forgery_attempts: 最大伪造尝试次数（模拟2^64的简化版本）
        """
        self.algorithm = algorithm
        self.max_forgery_attempts = max_forgery_attempts
        self.results = {
            'euf_cma_test': {},
            'key_reuse_test': {},
            'tamper_detection': {},
            'randomness_test': {},
            'overall_status': 'PASS'
        }
    
    def run_all_tests(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        运行所有安全性测试
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        print("  运行安全性测试...")
        
        # EUF-CMA测试
        self.results['euf_cma_test'] = self.test_euf_cma(params)
        
        # 密钥重用测试
        self.results['key_reuse_test'] = self.test_key_reuse(params)
        
        # 篡改检测测试
        self.results['tamper_detection'] = self.test_tamper_detection(params)
        
        # 随机性测试
        self.results['randomness_test'] = self.test_randomness(params)
        
        # 确定总体状态
        all_passed = (
            self.results['euf_cma_test'].get('status') == 'PASS' and
            self.results['key_reuse_test'].get('status') == 'PASS' and
            self.results['tamper_detection'].get('status') == 'PASS' and
            self.results['randomness_test'].get('status') == 'PASS'
        )
        self.results['overall_status'] = 'PASS' if all_passed else 'FAIL'
        
        return self.results
    
    def test_euf_cma(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        EUF-CMA测试：尝试伪造签名（适应性选择消息攻击下的不可伪造性）
        
        模拟攻击者可以访问签名预言机，尝试伪造新消息的签名。
        在实际测试中，我们使用有限次数的尝试来验证算法的抗伪造能力。
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'attempts': 0,
            'forgeries_successful': 0,
            'message': ''
        }
        
        try:
            # 生成密钥对
            sk, pk = self.algorithm.keygen(params=params)
            
            # 模拟签名预言机：攻击者可以请求对任意消息签名
            oracle_messages = []
            oracle_signatures = []
            
            # 生成一些已知消息-签名对
            for i in range(10):
                msg = f"Oracle message {i}".encode()
                sig = self.algorithm.sign(msg, sk, params=params)
                oracle_messages.append(msg)
                oracle_signatures.append(sig)
            
            # 尝试伪造新消息的签名
            target_message = b"Forged message that was never signed"
            successful_forgeries = 0
            
            for attempt in range(self.max_forgery_attempts):
                result['attempts'] = attempt + 1
                
                # 尝试随机生成签名
                if isinstance(pk, list):
                    # 对于基于列表的签名（如SM3-OTS），尝试随机生成签名块
                    fake_sig = [random.randbytes(32) for _ in range(len(pk))]
                else:
                    # 对于其他格式，尝试随机生成
                    fake_sig = random.randbytes(256)
                
                # 验证伪造的签名
                is_valid = self.algorithm.verify(target_message, fake_sig, pk, params=params)
                
                if is_valid:
                    successful_forgeries += 1
                    result['forgeries_successful'] = successful_forgeries
                    result['status'] = 'FAIL'
                    result['message'] = f'在第{attempt+1}次尝试中成功伪造签名！'
                    break
            
            if successful_forgeries == 0:
                result['message'] = f'在{self.max_forgery_attempts}次尝试中未能伪造签名（符合预期）'
                result['status'] = 'PASS'
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['message'] = f'EUF-CMA测试异常: {str(e)}'
        
        return result
    
    def test_key_reuse(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        密钥重用测试：检测一次签名算法的密钥重用风险
        
        对于一次签名算法（如SM3-OTS），同一个密钥对只能使用一次。
        如果使用两次，攻击者可能能够伪造签名。
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'message': ''
        }
        
        try:
            # 生成密钥对
            sk, pk = self.algorithm.keygen(params=params)
            
            # 对第一个消息签名
            msg1 = b"First message"
            sig1 = self.algorithm.sign(msg1, sk, params=params)
            is_valid1 = self.algorithm.verify(msg1, sig1, pk, params=params)
            
            result['tests'].append({
                'name': '第一次签名验证',
                'status': 'PASS' if is_valid1 else 'FAIL',
                'message': '第一次签名应该有效'
            })
            
            # 对第二个消息签名（重用密钥）
            msg2 = b"Second message"
            try:
                sig2 = self.algorithm.sign(msg2, sk, params=params)
                is_valid2 = self.algorithm.verify(msg2, sig2, pk, params=params)
                
                # 检查是否能够从两次签名中提取信息
                # 对于一次签名算法，这可能导致安全问题
                result['tests'].append({
                    'name': '第二次签名验证',
                    'status': 'PASS' if is_valid2 else 'FAIL',
                    'message': '第二次签名验证结果'
                })
                
                # 尝试使用第一次签名验证第二次消息（应该失败）
                cross_verify = self.algorithm.verify(msg2, sig1, pk, params=params)
                if not cross_verify:
                    result['tests'].append({
                        'name': '交叉验证检测',
                        'status': 'PASS',
                        'message': '正确拒绝交叉验证'
                    })
                else:
                    result['status'] = 'FAIL'
                    result['tests'].append({
                        'name': '交叉验证检测',
                        'status': 'FAIL',
                        'message': '错误地接受了交叉验证'
                    })
                
                result['message'] = '密钥重用测试完成（注意：一次签名算法应避免密钥重用）'
            
            except Exception as e:
                result['tests'].append({
                    'name': '密钥重用异常',
                    'status': 'INFO',
                    'message': f'密钥重用导致异常（可能是预期的）: {str(e)}'
                })
                result['message'] = '算法可能检测到密钥重用并拒绝操作'
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['message'] = f'密钥重用测试异常: {str(e)}'
        
        return result
    
    def test_tamper_detection(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        篡改检测测试：验证算法能检测消息和签名的篡改
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'message': ''
        }
        
        try:
            sk, pk = self.algorithm.keygen(params=params)
            message = b"Original message"
            signature = self.algorithm.sign(message, sk, params=params)
            
            # 测试1: 篡改消息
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
                result['tests'].append({
                    'name': '消息篡改检测',
                    'status': 'FAIL',
                    'message': '未能检测到消息篡改'
                })
            
            # 测试2: 篡改签名
            if isinstance(signature, list) and len(signature) > 0:
                tampered_sig = signature.copy()
                # 修改第一个签名块的一个字节
                if isinstance(tampered_sig[0], bytes):
                    tampered_sig[0] = bytes([(b ^ 0xFF) for b in tampered_sig[0]])
                else:
                    tampered_sig[0] = b'\x00' * 32
                
                is_valid = self.algorithm.verify(message, tampered_sig, pk, params=params)
                if not is_valid:
                    result['tests'].append({
                        'name': '签名篡改检测',
                        'status': 'PASS',
                        'message': '成功检测到签名篡改'
                    })
                else:
                    result['status'] = 'FAIL'
                    result['tests'].append({
                        'name': '签名篡改检测',
                        'status': 'FAIL',
                        'message': '未能检测到签名篡改'
                    })
            
            # 测试3: 篡改公钥
            if isinstance(pk, list) and len(pk) > 0:
                tampered_pk = pk.copy()
                if isinstance(tampered_pk[0], bytes):
                    tampered_pk[0] = bytes([(b ^ 0xFF) for b in tampered_pk[0]])
                
                is_valid = self.algorithm.verify(message, signature, tampered_pk, params=params)
                if not is_valid:
                    result['tests'].append({
                        'name': '公钥篡改检测',
                        'status': 'PASS',
                        'message': '成功检测到公钥篡改'
                    })
                else:
                    result['status'] = 'FAIL'
                    result['tests'].append({
                        'name': '公钥篡改检测',
                        'status': 'FAIL',
                        'message': '未能检测到公钥篡改'
                    })
            
            result['message'] = '篡改检测测试完成'
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['message'] = f'篡改检测测试异常: {str(e)}'
        
        return result
    
    def test_randomness(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        随机性测试：验证密钥生成的随机性
        
        使用简单的统计测试验证密钥生成的随机性。
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        result = {
            'status': 'PASS',
            'tests': [],
            'message': ''
        }
        
        try:
            # 生成多个密钥对
            keys = []
            for _ in range(10):
                sk, pk = self.algorithm.keygen(params=params)
                keys.append((sk, pk))
            
            # 测试1: 验证不同密钥对不相等
            all_different = True
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    if self._compare_keys(keys[i][0], keys[j][0]):
                        all_different = False
                        break
                if not all_different:
                    break
            
            if all_different:
                result['tests'].append({
                    'name': '密钥唯一性',
                    'status': 'PASS',
                    'message': '所有生成的密钥对都是唯一的'
                })
            else:
                result['status'] = 'FAIL'
                result['tests'].append({
                    'name': '密钥唯一性',
                    'status': 'FAIL',
                    'message': '发现重复的密钥对'
                })
            
            # 测试2: 简单的熵测试（检查密钥字节分布）
            if isinstance(keys[0][0], list) and len(keys[0][0]) > 0:
                # 收集所有密钥字节
                all_bytes = []
                for sk, _ in keys:
                    for block in sk:
                        if isinstance(block, bytes):
                            all_bytes.extend(block)
                
                if len(all_bytes) > 0:
                    # 计算字节值分布
                    byte_counts = [0] * 256
                    for b in all_bytes:
                        byte_counts[b] += 1
                    
                    # 简单的均匀性检查：每个字节值应该出现大致相同的次数
                    expected_count = len(all_bytes) / 256
                    chi_square = sum((count - expected_count) ** 2 / expected_count for count in byte_counts if expected_count > 0)
                    
                    # 简化的判断：如果chi_square不太大，认为分布相对均匀
                    if chi_square < len(all_bytes) * 2:  # 简化的阈值
                        result['tests'].append({
                            'name': '字节分布均匀性',
                            'status': 'PASS',
                            'message': f'字节分布相对均匀（chi-square: {chi_square:.2f}）'
                        })
                    else:
                        result['tests'].append({
                            'name': '字节分布均匀性',
                            'status': 'WARN',
                            'message': f'字节分布可能不够均匀（chi-square: {chi_square:.2f}）'
                        })
            
            result['message'] = '随机性测试完成'
        
        except Exception as e:
            result['status'] = 'FAIL'
            result['message'] = f'随机性测试异常: {str(e)}'
        
        return result
    
    def _compare_keys(self, key1: Any, key2: Any) -> bool:
        """比较两个密钥是否相等"""
        if isinstance(key1, list) and isinstance(key2, list):
            if len(key1) != len(key2):
                return False
            return all(k1 == k2 for k1, k2 in zip(key1, key2))
        return key1 == key2


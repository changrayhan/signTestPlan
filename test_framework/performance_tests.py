"""
性能测试模块

记录算法的时间性能、空间性能和内存用量。
支持按参数集进行性能测试和对比分析。
"""

from typing import Dict, Any, List, Tuple
import time
import statistics
import sys
import os

# 尝试导入psutil用于内存监控
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class PerformanceTests:
    """
    性能测试类
    """
    
    def __init__(self, algorithm, iterations: int = 100):
        """
        初始化性能测试
        
        Args:
            algorithm: 实现了BaseAlgorithm接口的算法实例
            iterations: 性能测试迭代次数
        """
        self.algorithm = algorithm
        self.iterations = iterations
        self.results = {
            'time_performance': {},
            'space_performance': {},
            'memory_usage': {},
            'param_comparison': {}
        }
    
    def run_all_tests(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        运行所有性能测试
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            测试结果字典
        """
        param_name = params.get('name', 'default') if params else 'default'
        print(f"  运行性能测试（参数集: {param_name}，迭代次数: {self.iterations}）...")
        
        # 时间性能测试
        self.results['time_performance'] = self.test_time_performance(params)
        
        # 空间性能测试
        self.results['space_performance'] = self.test_space_performance(params)
        
        # 内存用量测试
        self.results['memory_usage'] = self.test_memory_usage(params)
        
        return self.results
    
    def test_time_performance(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        测试时间性能
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            时间性能测试结果
        """
        result = {
            'keygen': {},
            'sign': {},
            'verify': {},
            'hash_computation': {}
        }
        
        # 测试消息
        test_message = b"Performance test message"
        
        # 1. 密钥生成时间测试
        keygen_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            sk, pk = self.algorithm.keygen(params=params)
            end = time.perf_counter()
            keygen_times.append((end - start) * 1000)  # 转换为毫秒
        
        result['keygen'] = {
            'mean': statistics.mean(keygen_times),
            'median': statistics.median(keygen_times),
            'std': statistics.stdev(keygen_times) if len(keygen_times) > 1 else 0,
            'min': min(keygen_times),
            'max': max(keygen_times),
            'unit': 'ms'
        }
        
        # 2. 签名生成时间测试
        # 使用同一个密钥对进行多次签名测试
        sk, pk = self.algorithm.keygen(params=params)
        sign_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            signature = self.algorithm.sign(test_message, sk, params=params)
            end = time.perf_counter()
            sign_times.append((end - start) * 1000)  # 转换为毫秒
        
        result['sign'] = {
            'mean': statistics.mean(sign_times),
            'median': statistics.median(sign_times),
            'std': statistics.stdev(sign_times) if len(sign_times) > 1 else 0,
            'min': min(sign_times),
            'max': max(sign_times),
            'unit': 'ms'
        }
        
        # 3. 签名验证时间测试
        verify_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            is_valid = self.algorithm.verify(test_message, signature, pk, params=params)
            end = time.perf_counter()
            verify_times.append((end - start) * 1000)  # 转换为毫秒
        
        result['verify'] = {
            'mean': statistics.mean(verify_times),
            'median': statistics.median(verify_times),
            'std': statistics.stdev(verify_times) if len(verify_times) > 1 else 0,
            'min': min(verify_times),
            'max': max(verify_times),
            'unit': 'ms'
        }
        
        # 4. 哈希计算时间测试（如果算法有独立的哈希步骤）
        # 尝试通过算法接口获取哈希计算函数
        hash_times = []
        hash_available = False
        
        # 检查算法是否有compute_message_digest或类似方法
        if hasattr(self.algorithm, 'compute_message_digest'):
            hash_func = self.algorithm.compute_message_digest
            hash_available = True
        elif hasattr(self.algorithm, 'hash_message'):
            hash_func = self.algorithm.hash_message
            hash_available = True
        
        if hash_available:
            for _ in range(self.iterations):
                start = time.perf_counter()
                digest = hash_func(test_message)
                end = time.perf_counter()
                hash_times.append((end - start) * 1000)
            
            result['hash_computation'] = {
                'mean': statistics.mean(hash_times),
                'median': statistics.median(hash_times),
                'std': statistics.stdev(hash_times) if len(hash_times) > 1 else 0,
                'min': min(hash_times),
                'max': max(hash_times),
                'unit': 'ms'
            }
        else:
            # 如果算法没有独立的哈希步骤，跳过
            result['hash_computation'] = {
                'mean': 0,
                'median': 0,
                'std': 0,
                'min': 0,
                'max': 0,
                'unit': 'ms',
                'note': '哈希计算时间不可用或已包含在签名/验证过程中'
            }
        
        return result
    
    def test_space_performance(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        测试空间性能（密钥和签名大小）
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            空间性能测试结果
        """
        result = {}
        
        try:
            # 获取密钥和签名尺寸
            sizes = self.algorithm.get_key_sizes(params=params)
            
            result = {
                'private_key_size': sizes.get('private_key_size', 0),
                'public_key_size': sizes.get('public_key_size', 0),
                'signature_size': sizes.get('signature_size', 0),
                'unit': 'bytes'
            }
            
            # 计算总开销
            result['total_overhead'] = (
                result['public_key_size'] + result['signature_size']
            )
            
        except Exception as e:
            result = {
                'error': str(e),
                'private_key_size': 0,
                'public_key_size': 0,
                'signature_size': 0,
                'unit': 'bytes'
            }
        
        return result
    
    def test_memory_usage(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        测试内存用量
        
        Args:
            params: 可选的参数集字典
            
        Returns:
            内存用量测试结果
        """
        result = {
            'keygen_peak': 0,
            'sign_peak': 0,
            'verify_peak': 0,
            'unit': 'MB'
        }
        
        if not PSUTIL_AVAILABLE:
            result['note'] = 'psutil未安装，无法监控内存用量'
            return result
        
        try:
            process = psutil.Process(os.getpid())
            
            # 测试密钥生成的内存峰值
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            peak_memory = initial_memory
            
            for _ in range(10):  # 减少迭代次数以加快测试
                sk, pk = self.algorithm.keygen(params=params)
                current_memory = process.memory_info().rss / 1024 / 1024
                peak_memory = max(peak_memory, current_memory)
            
            result['keygen_peak'] = peak_memory - initial_memory
            
            # 测试签名的内存峰值
            sk, pk = self.algorithm.keygen(params=params)
            test_message = b"Memory test message"
            initial_memory = process.memory_info().rss / 1024 / 1024
            
            for _ in range(10):
                signature = self.algorithm.sign(test_message, sk, params=params)
                current_memory = process.memory_info().rss / 1024 / 1024
                peak_memory = max(peak_memory, current_memory)
            
            result['sign_peak'] = peak_memory - initial_memory
            
            # 测试验证的内存峰值
            initial_memory = process.memory_info().rss / 1024 / 1024
            peak_memory = initial_memory
            
            for _ in range(10):
                is_valid = self.algorithm.verify(test_message, signature, pk, params=params)
                current_memory = process.memory_info().rss / 1024 / 1024
                peak_memory = max(peak_memory, current_memory)
            
            result['verify_peak'] = peak_memory - initial_memory
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    @staticmethod
    def compare_params_results(all_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        对比不同参数集的性能结果
        
        Args:
            all_results: 字典，键为参数集名称，值为性能测试结果
            
        Returns:
            对比分析结果
        """
        comparison = {
            'time_comparison': {},
            'space_comparison': {},
            'summary': []
        }
        
        if len(all_results) < 2:
            comparison['note'] = '需要至少两个参数集才能进行对比'
            return comparison
        
        param_names = list(all_results.keys())
        
        # 时间性能对比
        for operation in ['keygen', 'sign', 'verify']:
            comparison['time_comparison'][operation] = {}
            for param_name in param_names:
                if operation in all_results[param_name].get('time_performance', {}):
                    mean_time = all_results[param_name]['time_performance'][operation].get('mean', 0)
                    comparison['time_comparison'][operation][param_name] = mean_time
        
        # 空间性能对比
        for param_name in param_names:
            space_perf = all_results[param_name].get('space_performance', {})
            comparison['space_comparison'][param_name] = {
                'signature_size': space_perf.get('signature_size', 0),
                'public_key_size': space_perf.get('public_key_size', 0),
                'total_overhead': space_perf.get('total_overhead', 0)
            }
        
        # 生成摘要
        for param_name in param_names:
            perf = all_results[param_name]
            summary = {
                'param_name': param_name,
                'keygen_time_ms': perf.get('time_performance', {}).get('keygen', {}).get('mean', 0),
                'sign_time_ms': perf.get('time_performance', {}).get('sign', {}).get('mean', 0),
                'verify_time_ms': perf.get('time_performance', {}).get('verify', {}).get('mean', 0),
                'signature_size_bytes': perf.get('space_performance', {}).get('signature_size', 0)
            }
            comparison['summary'].append(summary)
        
        return comparison


"""
测试运行器

统一调度所有测试模块，管理测试流程和异常处理。
支持按参数集循环测试。
"""

from typing import Dict, Any, List, Optional
import sys
import os
import importlib.util


class TestRunner:
    """
    测试运行器类
    """
    
    def __init__(self, algorithm_path: str, config: Dict[str, Any] = None):
        """
        初始化测试运行器
        
        Args:
            algorithm_path: 算法目录路径
            config: 测试配置字典
        """
        self.algorithm_path = os.path.abspath(algorithm_path)
        self.config = config or {}
        self.algorithm = None
        self.results = {}
    
    def load_algorithm(self) -> bool:
        """
        动态加载算法模块
        
        Returns:
            True如果加载成功，False否则
        """
        try:
            # 查找适配器文件
            adapter_path = os.path.join(self.algorithm_path, 'adapter.py')
            if not os.path.exists(adapter_path):
                print(f"错误: 在 {self.algorithm_path} 中未找到 adapter.py")
                return False
            
            # 添加算法目录到路径（必须在导入之前）
            algorithm_dir = os.path.dirname(self.algorithm_path)
            algorithms_dir = os.path.dirname(algorithm_dir)
            project_root = os.path.dirname(algorithms_dir)
            
            if algorithm_dir not in sys.path:
                sys.path.insert(0, algorithm_dir)
            if algorithms_dir not in sys.path:
                sys.path.insert(0, algorithms_dir)
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            
            # 动态导入适配器模块
            spec = importlib.util.spec_from_file_location("algorithm_adapter", adapter_path)
            if spec is None or spec.loader is None:
                print(f"错误: 无法加载适配器模块")
                return False
            
            adapter_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(adapter_module)
            
            # 查找适配器类（通常是AlgorithmNameAdapter格式）
            adapter_class = None
            
            # 首先尝试查找以Adapter结尾的类
            for name in dir(adapter_module):
                if name.endswith('Adapter'):
                    obj = getattr(adapter_module, name)
                    if isinstance(obj, type):
                        adapter_class = obj
                        break
            
            # 如果没找到，查找所有符合接口的类
            if adapter_class is None:
                for name in dir(adapter_module):
                    obj = getattr(adapter_module, name)
                    if (isinstance(obj, type) and 
                        issubclass(obj, BaseAlgorithm) and
                        obj is not BaseAlgorithm):
                        adapter_class = obj
                        break
            
            if adapter_class is None:
                print(f"错误: 在适配器中未找到符合BaseAlgorithm接口的类")
                print(f"可用类: {[name for name in dir(adapter_module) if isinstance(getattr(adapter_module, name, None), type)]}")
                return False
            
            # 实例化算法适配器
            self.algorithm = adapter_class(self.algorithm_path)
            print(f"成功加载算法: {self.algorithm.algorithm_name}")
            return True
        
        except Exception as e:
            print(f"错误: 加载算法时发生异常: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_tests(self, param_names: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        运行所有测试
        
        Args:
            param_names: 要测试的参数集名称列表，如果为None则测试所有参数集
            
        Returns:
            测试结果字典
        """
        if self.algorithm is None:
            if not self.load_algorithm():
                return {'error': '无法加载算法'}
        
        # 获取要测试的参数集
        if param_names is None:
            # 测试所有参数集
            param_sets = self.algorithm.get_available_params()
        else:
            # 测试指定的参数集
            param_sets = []
            for param_name in param_names:
                param_set = self.algorithm.get_params_by_name(param_name)
                if param_set:
                    param_sets.append(param_set)
                else:
                    print(f"警告: 未找到参数集 '{param_name}'，跳过")
        
        if not param_sets:
            return {'error': '没有可用的参数集进行测试'}
        
        # 初始化结果结构
        self.results = {
            'algorithm_info': self.algorithm.get_algorithm_info(),
            'test_config': self.config,
            'param_results': {},
            'overall_status': 'PASS'
        }
        
        # 对每个参数集运行测试
        for params in param_sets:
            param_name = params.get('name', 'default')
            print(f"\n开始测试参数集: {param_name}")
            print("=" * 60)
            
            param_result = self._run_tests_for_params(params)
            self.results['param_results'][param_name] = param_result
            
            # 更新总体状态
            if param_result.get('overall_status') == 'FAIL':
                self.results['overall_status'] = 'FAIL'
        
        # 如果有多个参数集，生成对比分析
        if len(param_sets) > 1:
            self.results['param_comparison'] = self._generate_param_comparison()
        
        return self.results
    
    def _run_tests_for_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        对指定参数集运行所有测试
        
        Args:
            params: 参数集字典
            
        Returns:
            该参数集的测试结果
        """
        from .functional_tests import FunctionalTests
        from .security_tests import SecurityTests
        from .performance_tests import PerformanceTests
        
        result = {
            'params': params,
            'functional_tests': {},
            'security_tests': {},
            'performance_tests': {},
            'overall_status': 'PASS'
        }
        
        try:
            # 功能完整性测试
            print("\n[1/3] 功能完整性测试")
            functional_tester = FunctionalTests(
                self.algorithm,
                test_messages=self.config.get('test_messages')
            )
            result['functional_tests'] = functional_tester.run_all_tests(params)
            if result['functional_tests'].get('overall_status') == 'FAIL':
                result['overall_status'] = 'FAIL'
            
            # 安全性测试
            print("\n[2/3] 安全性测试")
            security_tester = SecurityTests(
                self.algorithm,
                max_forgery_attempts=self.config.get('max_forgery_attempts', 1000)
            )
            result['security_tests'] = security_tester.run_all_tests(params)
            if result['security_tests'].get('overall_status') == 'FAIL':
                result['overall_status'] = 'FAIL'
            
            # 性能测试
            print("\n[3/3] 性能测试")
            performance_tester = PerformanceTests(
                self.algorithm,
                iterations=self.config.get('performance_iterations', 100)
            )
            result['performance_tests'] = performance_tester.run_all_tests(params)
            
        except Exception as e:
            result['error'] = str(e)
            result['overall_status'] = 'FAIL'
            import traceback
            traceback.print_exc()
        
        return result
    
    def _generate_param_comparison(self) -> Dict[str, Any]:
        """
        生成参数集对比分析
        
        Returns:
            对比分析结果
        """
        from .performance_tests import PerformanceTests
        
        # 提取所有参数集的性能测试结果
        perf_results = {}
        for param_name, param_result in self.results['param_results'].items():
            perf_results[param_name] = param_result.get('performance_tests', {})
        
        # 使用PerformanceTests的对比方法
        return PerformanceTests.compare_params_results(perf_results)


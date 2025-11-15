#!/usr/bin/env python3
"""
签名算法测试系统主程序

支持通过命令行参数或交互式输入指定算法路径进行测试。
"""

import argparse
import sys
import os
import yaml
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_framework.test_runner import TestRunner
from test_framework.result_manager import ResultManager


def load_config(config_path: str = "config/test_config.yaml") -> dict:
    """
    加载测试配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置字典
    """
    default_config = {
        'performance_iterations': 100,
        'max_forgery_attempts': 1000,
        'test_messages': None
    }
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                if config:
                    default_config.update(config)
        except Exception as e:
            print(f"警告: 无法加载配置文件 {config_path}: {e}")
            print("使用默认配置")
    
    return default_config


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='签名算法测试系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py --algorithm algorithms/sm3_ots
  python main.py --algorithm algorithms/sm3_ots --params default
  python main.py --algorithm algorithms/sm3_ots --params all
  python main.py  # 交互式模式
        """
    )
    
    parser.add_argument(
        '--algorithm', '-a',
        type=str,
        help='算法目录路径'
    )
    
    parser.add_argument(
        '--params', '-p',
        type=str,
        default='all',
        help='要测试的参数集名称，使用"all"测试所有参数集（默认: all）'
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config/test_config.yaml',
        help='测试配置文件路径（默认: config/test_config.yaml）'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='testResults',
        help='测试结果输出目录（默认: testResults）'
    )
    
    args = parser.parse_args()
    
    # 获取算法路径
    algorithm_path = args.algorithm
    if not algorithm_path:
        # 交互式输入
        algorithm_path = input("请输入算法路径: ").strip()
        if not algorithm_path:
            print("错误: 未提供算法路径")
            return 1
    
    # 验证算法路径
    algorithm_path = os.path.abspath(algorithm_path)
    if not os.path.isdir(algorithm_path):
        print(f"错误: 算法路径不存在: {algorithm_path}")
        return 1
    
    adapter_path = os.path.join(algorithm_path, 'adapter.py')
    if not os.path.exists(adapter_path):
        print(f"错误: 在 {algorithm_path} 中未找到 adapter.py")
        print("请确保算法目录包含适配器文件")
        return 1
    
    # 获取参数集选择
    param_selection = args.params
    if param_selection == 'all':
        param_names = None
    else:
        param_names = [p.strip() for p in param_selection.split(',')]
    
    # 如果没有通过命令行指定参数集，且是交互式模式，询问用户
    if args.algorithm is None and param_selection == 'all':
        user_input = input("请选择参数集（输入'all'测试所有，或输入参数名，多个用逗号分隔）[默认: all]: ").strip()
        if user_input:
            if user_input.lower() == 'all':
                param_names = None
            else:
                param_names = [p.strip() for p in user_input.split(',')]
    
    # 加载配置
    config = load_config(args.config)
    
    # 创建测试运行器
    print("=" * 60)
    print("签名算法测试系统")
    print("=" * 60)
    print(f"算法路径: {algorithm_path}")
    print(f"参数集: {param_names if param_names else '所有参数集'}")
    print(f"性能测试迭代次数: {config.get('performance_iterations', 100)}")
    print("=" * 60)
    print()
    
    runner = TestRunner(algorithm_path, config)
    
    # 运行测试
    try:
        results = runner.run_tests(param_names)
        
        if 'error' in results:
            print(f"\n错误: {results['error']}")
            return 1
        
        # 保存结果
        result_manager = ResultManager(args.output)
        algorithm_name = results.get('algorithm_info', {}).get('name', 'unknown')
        param_names_list = param_names if param_names else list(results.get('param_results', {}).keys())
        
        saved_files = result_manager.save_results(results, algorithm_name, param_names_list)
        
        # 显示结果摘要
        print("\n" + "=" * 60)
        print("测试完成")
        print("=" * 60)
        print(f"总体状态: {results.get('overall_status', 'UNKNOWN')}")
        print(f"测试参数集数量: {len(results.get('param_results', {}))}")
        
        passed = sum(1 for pr in results.get('param_results', {}).values() 
                    if pr.get('overall_status') == 'PASS')
        print(f"通过测试的参数集: {passed}/{len(results.get('param_results', {}))}")
        print()
        print("测试结果已保存:")
        print(f"  JSON: {saved_files.get('json', 'N/A')}")
        print(f"  Markdown: {saved_files.get('markdown', 'N/A')}")
        print()
        
        return 0 if results.get('overall_status') == 'PASS' else 1
    
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        return 130
    except Exception as e:
        print(f"\n错误: 测试过程中发生异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())


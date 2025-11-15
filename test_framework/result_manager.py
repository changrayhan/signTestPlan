"""
结果管理器

将测试结果保存为JSON和Markdown格式，生成详细的测试报告。
支持按参数集组织测试结果和对比分析。
"""

from typing import Dict, Any, List
import json
import os
from datetime import datetime


class ResultManager:
    """
    结果管理器类
    """
    
    def __init__(self, output_dir: str = "testResults"):
        """
        初始化结果管理器
        
        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def save_results(self, results: Dict[str, Any], algorithm_name: str, param_names: List[str] = None) -> Dict[str, str]:
        """
        保存测试结果
        
        Args:
            results: 测试结果字典
            algorithm_name: 算法名称
            param_names: 参数集名称列表
            
        Returns:
            包含保存的文件路径的字典
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 确定文件名
        if param_names and len(param_names) == 1:
            # 单参数集
            filename_base = f"{algorithm_name}_{param_names[0]}_{timestamp}"
        elif param_names and len(param_names) > 1:
            # 多参数集
            filename_base = f"{algorithm_name}_multi_params_{timestamp}"
        else:
            # 所有参数集
            filename_base = f"{algorithm_name}_all_params_{timestamp}"
        
        saved_files = {}
        
        # 保存JSON格式
        json_path = os.path.join(self.output_dir, f"{filename_base}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        saved_files['json'] = json_path
        
        # 保存Markdown格式
        md_path = os.path.join(self.output_dir, f"{filename_base}.md")
        markdown_content = self._generate_markdown_report(results, algorithm_name)
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        saved_files['markdown'] = md_path
        
        return saved_files
    
    def _generate_markdown_report(self, results: Dict[str, Any], algorithm_name: str) -> str:
        """
        生成Markdown格式的测试报告
        
        Args:
            results: 测试结果字典
            algorithm_name: 算法名称
            
        Returns:
            Markdown格式的报告内容
        """
        lines = []
        lines.append(f"# {algorithm_name} 测试报告")
        lines.append("")
        lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**总体状态**: {results.get('overall_status', 'UNKNOWN')}")
        lines.append("")
        
        # 算法基本信息
        lines.append("## 算法基本信息")
        lines.append("")
        algo_info = results.get('algorithm_info', {})
        lines.append(f"- **算法名称**: {algo_info.get('name', 'N/A')}")
        lines.append(f"- **版本**: {algo_info.get('version', 'N/A')}")
        lines.append(f"- **描述**: {algo_info.get('description', 'N/A')}")
        lines.append(f"- **作者**: {algo_info.get('author', 'N/A')}")
        if algo_info.get('security_levels'):
            lines.append(f"- **支持的安全级别**: {', '.join(map(str, algo_info['security_levels']))}")
        lines.append("")
        
        # 测试配置
        lines.append("## 测试配置")
        lines.append("")
        test_config = results.get('test_config', {})
        lines.append(f"- **性能测试迭代次数**: {test_config.get('performance_iterations', 'N/A')}")
        lines.append(f"- **最大伪造尝试次数**: {test_config.get('max_forgery_attempts', 'N/A')}")
        lines.append("")
        
        # 参数集测试结果
        param_results = results.get('param_results', {})
        if param_results:
            lines.append("## 参数集测试结果")
            lines.append("")
            
            for param_name, param_result in param_results.items():
                lines.append(f"### 参数集: {param_name}")
                lines.append("")
                
                # 参数集信息
                params = param_result.get('params', {})
                if params:
                    lines.append("**参数配置**:")
                    for key, value in params.items():
                        if key != 'name':
                            lines.append(f"- {key}: {value}")
                    lines.append("")
                
                # 功能测试结果
                lines.append("#### 功能完整性测试")
                func_results = param_result.get('functional_tests', {})
                lines.append(f"- **状态**: {func_results.get('overall_status', 'UNKNOWN')}")
                
                for test_category in ['basic_functionality', 'boundary_tests', 'consistency_tests', 'error_handling']:
                    category_result = func_results.get(test_category, {})
                    if category_result:
                        status = category_result.get('status', 'UNKNOWN')
                        lines.append(f"- **{test_category}**: {status}")
                        if category_result.get('errors'):
                            for error in category_result['errors']:
                                lines.append(f"  - ❌ {error}")
                lines.append("")
                
                # 安全性测试结果
                lines.append("#### 安全性测试")
                sec_results = param_result.get('security_tests', {})
                lines.append(f"- **状态**: {sec_results.get('overall_status', 'UNKNOWN')}")
                
                euf_cma = sec_results.get('euf_cma_test', {})
                if euf_cma:
                    lines.append(f"- **EUF-CMA测试**: {euf_cma.get('status', 'UNKNOWN')}")
                    lines.append(f"  - 尝试次数: {euf_cma.get('attempts', 0)}")
                    lines.append(f"  - 成功伪造次数: {euf_cma.get('forgeries_successful', 0)}")
                    lines.append(f"  - {euf_cma.get('message', '')}")
                
                key_reuse = sec_results.get('key_reuse_test', {})
                if key_reuse:
                    lines.append(f"- **密钥重用测试**: {key_reuse.get('status', 'UNKNOWN')}")
                    lines.append(f"  - {key_reuse.get('message', '')}")
                
                tamper = sec_results.get('tamper_detection', {})
                if tamper:
                    lines.append(f"- **篡改检测**: {tamper.get('status', 'UNKNOWN')}")
                    lines.append(f"  - {tamper.get('message', '')}")
                lines.append("")
                
                # 性能测试结果
                lines.append("#### 性能测试结果")
                perf_results = param_result.get('performance_tests', {})
                
                # 时间性能
                time_perf = perf_results.get('time_performance', {})
                if time_perf:
                    lines.append("**时间性能**:")
                    for operation in ['keygen', 'sign', 'verify', 'hash_computation']:
                        if operation in time_perf:
                            op_data = time_perf[operation]
                            if op_data.get('mean', 0) > 0:
                                lines.append(f"- **{operation}**:")
                                lines.append(f"  - 平均时间: {op_data.get('mean', 0):.4f} ms")
                                lines.append(f"  - 中位数: {op_data.get('median', 0):.4f} ms")
                                lines.append(f"  - 标准差: {op_data.get('std', 0):.4f} ms")
                                lines.append(f"  - 最小值: {op_data.get('min', 0):.4f} ms")
                                lines.append(f"  - 最大值: {op_data.get('max', 0):.4f} ms")
                    lines.append("")
                
                # 空间性能
                space_perf = perf_results.get('space_performance', {})
                if space_perf:
                    lines.append("**空间性能**:")
                    lines.append(f"- 私钥大小: {space_perf.get('private_key_size', 0)} 字节")
                    lines.append(f"- 公钥大小: {space_perf.get('public_key_size', 0)} 字节")
                    lines.append(f"- 签名大小: {space_perf.get('signature_size', 0)} 字节")
                    lines.append(f"- 总开销: {space_perf.get('total_overhead', 0)} 字节")
                    lines.append("")
                
                # 内存用量
                memory = perf_results.get('memory_usage', {})
                if memory:
                    lines.append("**内存用量**:")
                    if 'note' in memory:
                        lines.append(f"- {memory['note']}")
                    else:
                        lines.append(f"- 密钥生成峰值: {memory.get('keygen_peak', 0):.2f} MB")
                        lines.append(f"- 签名生成峰值: {memory.get('sign_peak', 0):.2f} MB")
                        lines.append(f"- 签名验证峰值: {memory.get('verify_peak', 0):.2f} MB")
                    lines.append("")
        
        # 参数集对比分析
        param_comparison = results.get('param_comparison', {})
        if param_comparison and len(param_results) > 1:
            lines.append("## 参数集对比分析")
            lines.append("")
            
            # 时间性能对比
            time_comp = param_comparison.get('time_comparison', {})
            if time_comp:
                lines.append("### 时间性能对比")
                lines.append("")
                lines.append("| 操作 | " + " | ".join(time_comp.get('keygen', {}).keys()) + " |")
                lines.append("|" + "---|" * (len(time_comp.get('keygen', {})) + 1))
                
                for operation in ['keygen', 'sign', 'verify']:
                    if operation in time_comp:
                        row = [operation]
                        for param_name in time_comp[operation].keys():
                            time_ms = time_comp[operation][param_name]
                            row.append(f"{time_ms:.4f} ms")
                        lines.append("| " + " | ".join(row) + " |")
                lines.append("")
            
            # 空间性能对比
            space_comp = param_comparison.get('space_comparison', {})
            if space_comp:
                lines.append("### 空间性能对比")
                lines.append("")
                lines.append("| 参数集 | 签名大小 | 公钥大小 | 总开销 |")
                lines.append("| --- | --- | --- | --- |")
                for param_name, space_data in space_comp.items():
                    lines.append(f"| {param_name} | {space_data.get('signature_size', 0)} 字节 | "
                               f"{space_data.get('public_key_size', 0)} 字节 | "
                               f"{space_data.get('total_overhead', 0)} 字节 |")
                lines.append("")
        
        # 总结
        lines.append("## 测试总结")
        lines.append("")
        lines.append(f"- **总体状态**: {results.get('overall_status', 'UNKNOWN')}")
        lines.append(f"- **测试参数集数量**: {len(param_results)}")
        
        passed_params = sum(1 for pr in param_results.values() 
                          if pr.get('overall_status') == 'PASS')
        lines.append(f"- **通过测试的参数集**: {passed_params}/{len(param_results)}")
        lines.append("")
        
        return "\n".join(lines)


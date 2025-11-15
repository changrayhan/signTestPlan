# 签名算法测试系统

一个通用的后量子签名算法测试框架，支持对多种签名算法进行功能完整性、安全性和性能的全面测试。本系统参考NIST后量子密码标准化测试方法，提供标准化的测试流程和详细的测试报告。

## 目录

- [项目概述](#项目概述)
- [系统架构](#系统架构)
- [安装与配置](#安装与配置)
- [快速开始](#快速开始)
- [使用指南](#使用指南)
- [算法接口规范](#算法接口规范)
- [测试框架详解](#测试框架详解)
- [测试结果解读](#测试结果解读)
- [配置说明](#配置说明)
- [开发指南](#开发指南)
- [故障排除](#故障排除)
- [参考文档](#参考文档)

## 项目概述

### 功能特性

- **功能完整性测试**：验证算法的基本功能、边界情况和一致性
- **安全性测试**：EUF-CMA测试、密钥重用检测、篡改检测、随机性验证
- **性能测试**：记录时间性能、空间性能和内存用量
- **参数集支持**：支持测试不同参数组合下的算法性能，支持参数集对比分析
- **结果管理**：生成详细的JSON和Markdown格式测试报告
- **可扩展性**：统一的算法接口，易于添加新算法

### 设计原则

1. **标准化**：参考NIST后量子密码标准化测试方法
2. **通用性**：支持多种签名算法，统一的接口规范
3. **全面性**：覆盖功能、安全、性能三个维度
4. **可配置**：支持自定义测试参数和配置
5. **可扩展**：易于添加新算法和测试模块

## 系统架构

### 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    测试系统主程序 (main.py)               │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌───────────────────────────────────────────────────┐  │
│  │              测试运行器 (TestRunner)                │  │
│  │  • 算法加载与验证                                    │  │
│  │  • 测试流程管理                                      │  │
│  │  • 参数集循环测试                                    │  │
│  └───────────────────────────────────────────────────┘  │
│                            │                              │
│  ┌────────────────────────┴──────────────────────────┐  │
│  │              测试模块                                │  │
│  ├───────────────────────────────────────────────────┤  │
│  │  • 功能完整性测试 (FunctionalTests)                  │  │
│  │  • 安全性测试 (SecurityTests)                        │  │
│  │  • 性能测试 (PerformanceTests)                      │  │
│  └───────────────────────────────────────────────────┘  │
│                            │                              │
│  ┌────────────────────────┴──────────────────────────┐  │
│  │              算法接口层 (BaseAlgorithm)              │  │
│  │  • 统一接口定义                                      │  │
│  │  • 参数集管理                                        │  │
│  └───────────────────────────────────────────────────┘  │
│                            │                              │
│  ┌────────────────────────┴──────────────────────────┐  │
│  │              算法实现层 (algorithms/)                │  │
│  │  • SM3-OTS算法                                      │  │
│  │  • 其他算法...                                       │  │
│  └───────────────────────────────────────────────────┘  │
│                            │                              │
│  ┌────────────────────────┴──────────────────────────┐  │
│  │              结果管理器 (ResultManager)              │  │
│  │  • JSON格式报告                                     │  │
│  │  • Markdown格式报告                                 │  │
│  │  • 参数集对比分析                                   │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 项目结构

```
pqkTests/
├── algorithms/              # 算法实现目录
│   └── sm3_ots/            # SM3-OTS算法
│       ├── __init__.py
│       ├── adapter.py      # 算法适配器（实现BaseAlgorithm接口）
│       ├── params.json     # 参数集配置文件
│       ├── keygen.py       # 密钥生成
│       ├── sign.py         # 签名生成
│       ├── verify.py       # 签名验证
│       ├── prnf.py         # 伪随机数生成
│       └── utils.py        # 工具函数
│
├── test_framework/          # 测试框架
│   ├── __init__.py
│   ├── base_algorithm.py   # 算法基类接口定义
│   ├── test_runner.py      # 测试运行器
│   ├── functional_tests.py # 功能完整性测试
│   ├── security_tests.py   # 安全性测试
│   ├── performance_tests.py # 性能测试
│   └── result_manager.py   # 结果管理器
│
├── testResults/            # 测试结果目录（自动生成）
│   └── .gitkeep
│
├── config/                 # 配置文件
│   └── test_config.yaml    # 测试配置
│
├── GUIDE/                  # 实现指南
│   └── GUIDE.md
│
├── main.py                 # 主程序入口
├── example.py              # 使用示例
├── requirements.txt        # 依赖管理
├── .gitignore             # Git忽略文件
├── README.md              # 项目文档（本文件）
├── PROJECT_STRUCTURE.md     # 项目结构说明
└── NISTTestPlan.md         # NIST测试方法参考
```

## 安装与配置

### 系统要求

- **Python**: 3.7 或更高版本
- **操作系统**: Linux, macOS, Windows
- **内存**: 建议 2GB 以上
- **磁盘空间**: 至少 100MB 可用空间

### 安装步骤

#### 方法1：使用虚拟环境（推荐）

```bash
# 1. 克隆或下载项目
cd pqkTests

# 2. 创建虚拟环境
python3 -m venv venv

# 3. 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 4. 安装依赖
pip install -r requirements.txt
```

#### 方法2：系统级安装

```bash
# 直接安装（可能需要管理员权限）
pip install -r requirements.txt
```

### 依赖库

| 库名 | 版本要求 | 说明 |
|------|---------|------|
| gmssl | >=3.2.1 | 国密SM3算法实现（SM3-OTS算法需要） |
| pyyaml | >=5.4.1 | YAML配置文件解析 |
| psutil | >=5.8.0 | 内存监控（可选，用于内存用量测试） |

### 验证安装

```bash
# 检查Python版本
python3 --version

# 验证依赖安装
python3 -c "import gmssl; import yaml; import psutil; print('所有依赖已安装')"

# 测试系统运行
python3 main.py --help
```

## 快速开始

### 基本使用

```bash
# 测试SM3-OTS算法（测试所有参数集）
python3 main.py --algorithm algorithms/sm3_ots

# 测试指定参数集
python3 main.py --algorithm algorithms/sm3_ots --params default

# 查看帮助信息
python3 main.py --help
```

### 交互式使用

```bash
python3 main.py
# 系统会提示：
# 请输入算法路径: algorithms/sm3_ots
# 请选择参数集（输入'all'测试所有，或输入参数名）: all
```

### 查看测试结果

测试完成后，结果保存在 `testResults/` 目录：

```bash
ls testResults/
# 输出示例：
# sm3_ots_all_params_20241115_123456.json
# sm3_ots_all_params_20241115_123456.md
```

## 使用指南

### 命令行参数

#### 基本参数

| 参数 | 简写 | 说明 | 示例 |
|------|------|------|------|
| `--algorithm` | `-a` | 算法目录路径（必需） | `--algorithm algorithms/sm3_ots` |
| `--params` | `-p` | 参数集名称，`all`表示所有参数集（默认：`all`） | `--params default` 或 `--params default,param2` |
| `--config` | `-c` | 测试配置文件路径（默认：`config/test_config.yaml`） | `--config my_config.yaml` |
| `--output` | `-o` | 测试结果输出目录（默认：`testResults`） | `--output my_results` |

#### 使用示例

```bash
# 示例1：测试所有参数集
python3 main.py --algorithm algorithms/sm3_ots

# 示例2：测试指定参数集
python3 main.py --algorithm algorithms/sm3_ots --params default

# 示例3：测试多个参数集
python3 main.py --algorithm algorithms/sm3_ots --params default,high_security

# 示例4：使用自定义配置
python3 main.py --algorithm algorithms/sm3_ots --config my_config.yaml

# 示例5：指定输出目录
python3 main.py --algorithm algorithms/sm3_ots --output results/2024
```

### 测试流程

1. **算法加载**：系统自动加载算法适配器
2. **参数集识别**：读取并验证参数集配置
3. **功能测试**：验证算法的基本功能
4. **安全测试**：进行安全性评估
5. **性能测试**：测量时间和空间性能
6. **结果生成**：生成JSON和Markdown报告

### 测试输出说明

测试过程中会显示实时进度：

```
============================================================
签名算法测试系统
============================================================
算法路径: /path/to/algorithms/sm3_ots
参数集: 所有参数集
性能测试迭代次数: 100
============================================================

成功加载算法: sm3_ots

开始测试参数集: default
============================================================

[1/3] 功能完整性测试
  运行功能完整性测试...
  
[2/3] 安全性测试
  运行安全性测试...
  
[3/3] 性能测试
  运行性能测试（参数集: default，迭代次数: 100）...

============================================================
测试完成
============================================================
总体状态: PASS
测试参数集数量: 1
通过测试的参数集: 1/1

测试结果已保存:
  JSON: testResults/sm3_ots_default_20241115_123456.json
  Markdown: testResults/sm3_ots_default_20241115_123456.md
```

## 算法接口规范

### BaseAlgorithm接口

所有参与测试的算法必须实现 `BaseAlgorithm` 接口。该接口定义在 `test_framework/base_algorithm.py`。

#### 必需方法

##### 1. `keygen(seed=None, params=None) -> Tuple[Any, Any]`

密钥生成算法。

**参数：**
- `seed` (Optional[bytes]): 可选的随机种子，用于可重现的密钥生成
- `params` (Optional[Dict[str, Any]]): 可选的参数集字典

**返回：**
- `Tuple[Any, Any]`: (private_key, public_key) 元组

**示例：**
```python
sk, pk = algorithm.keygen()
sk, pk = algorithm.keygen(seed=b'\x00' * 32, params={'name': 'default'})
```

##### 2. `sign(message, private_key, params=None) -> Any`

签名生成算法。

**参数：**
- `message` (bytes): 待签名的消息
- `private_key` (Any): 私钥
- `params` (Optional[Dict[str, Any]]): 可选的参数集字典

**返回：**
- `Any`: 签名值（格式由算法决定）

**示例：**
```python
signature = algorithm.sign(b"Hello World!", sk)
```

##### 3. `verify(message, signature, public_key, params=None) -> bool`

签名验证算法。

**参数：**
- `message` (bytes): 原始消息
- `signature` (Any): 签名值
- `public_key` (Any): 公钥
- `params` (Optional[Dict[str, Any]]): 可选的参数集字典

**返回：**
- `bool`: `True` 如果签名有效，`False` 否则

**示例：**
```python
is_valid = algorithm.verify(b"Hello World!", signature, pk)
```

#### 可选方法

##### `get_key_sizes(params=None) -> Dict[str, int]`

获取密钥和签名尺寸信息。如果未实现，基类会通过实际生成密钥来计算。

**返回：**
```python
{
    'private_key_size': 1536,  # 字节
    'public_key_size': 1536,   # 字节
    'signature_size': 1536     # 字节
}
```

##### `compute_message_digest(message) -> bytes`

计算消息摘要（可选，用于性能测试中的哈希计算时间测试）。

### 参数集配置

每个算法需要创建 `params.json` 文件，定义支持的参数集。

#### 文件格式

```json
{
  "description": "算法描述",
  "version": "1.0.0",
  "author": "作者信息",
  "default": "default",
  "params": [
    {
      "name": "default",
      "description": "默认参数集描述",
      "security_level": "128",
      "param1": "value1",
      "param2": "value2"
    },
    {
      "name": "high_security",
      "description": "高安全级别参数集",
      "security_level": "256",
      "param1": "value3",
      "param2": "value4"
    }
  ]
}
```

#### 字段说明

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `description` | string | 是 | 算法描述 |
| `version` | string | 否 | 算法版本 |
| `author` | string | 否 | 作者信息 |
| `default` | string | 是 | 默认参数集名称 |
| `params` | array | 是 | 参数集列表 |
| `params[].name` | string | 是 | 参数集名称（唯一标识） |
| `params[].description` | string | 否 | 参数集描述 |
| `params[].security_level` | string | 否 | 安全级别（如"128", "192", "256"） |

### 实现适配器

#### 步骤1：创建适配器类

在算法目录中创建 `adapter.py`：

```python
import sys
import os
from typing import Tuple, List, Dict, Any, Optional

# 添加项目根目录到路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from test_framework.base_algorithm import BaseAlgorithm
# 导入算法实现
from .keygen import keygen as my_keygen
from .sign import sign as my_sign
from .verify import verify as my_verify


class MyAlgorithmAdapter(BaseAlgorithm):
    """算法适配器类"""
    
    def __init__(self, algorithm_path: str):
        super().__init__(algorithm_path)
    
    def keygen(self, seed: Optional[bytes] = None, params: Optional[Dict[str, Any]] = None) -> Tuple[Any, Any]:
        """密钥生成"""
        return my_keygen(seed=seed)
    
    def sign(self, message: bytes, private_key: Any, params: Optional[Dict[str, Any]] = None) -> Any:
        """签名生成"""
        return my_sign(message, private_key)
    
    def verify(self, message: bytes, signature: Any, public_key: Any, params: Optional[Dict[str, Any]] = None) -> bool:
        """签名验证"""
        return my_verify(message, signature, public_key)
    
    def get_key_sizes(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, int]:
        """获取密钥和签名尺寸"""
        return {
            'private_key_size': 1024,
            'public_key_size': 512,
            'signature_size': 512
        }
```

#### 步骤2：创建参数配置文件

创建 `params.json`：

```json
{
  "description": "我的签名算法",
  "version": "1.0.0",
  "author": "Your Name",
  "default": "default",
  "params": [
    {
      "name": "default",
      "description": "默认参数集",
      "security_level": "128"
    }
  ]
}
```

#### 步骤3：测试算法

```bash
python3 main.py --algorithm algorithms/my_algorithm
```

## 测试框架详解

### 功能完整性测试

参考NIST的KAT（Known Answer Test）和FMT（Functional Mode Test）。

#### 测试内容

1. **基本功能测试**
   - 密钥生成正确性
   - 签名生成正确性
   - 签名验证正确性

2. **边界测试**
   - 空消息处理
   - 长消息处理（100字节以上）
   - 特殊字符处理
   - 二进制数据处理

3. **一致性测试**
   - 相同种子生成相同密钥
   - 相同消息和密钥生成相同签名

4. **错误处理测试**
   - 消息篡改检测
   - 签名篡改检测
   - 公钥篡改检测

### 安全性测试

参考NISTTestPlan.md的安全测试要求。

#### 测试内容

1. **EUF-CMA测试**
   - 模拟适应性选择消息攻击
   - 尝试伪造签名（默认1000次尝试）
   - 验证算法的抗伪造能力

2. **密钥重用测试**
   - 检测一次签名算法的密钥重用风险
   - 验证密钥重用检测机制

3. **篡改检测测试**
   - 消息篡改检测
   - 签名篡改检测
   - 公钥篡改检测

4. **随机性测试**
   - 密钥唯一性验证
   - 字节分布均匀性检查（简化版）

### 性能测试

#### 时间性能

测量以下操作的时间（单位：毫秒）：

- **密钥生成时间**
  - 平均值、中位数、标准差
  - 最小值、最大值
  - 测试迭代次数可配置（默认100次）

- **签名生成时间**
  - 统计指标同上

- **签名验证时间**
  - 统计指标同上

- **哈希计算时间**（如果算法有独立哈希步骤）
  - 统计指标同上

#### 空间性能

记录以下尺寸（单位：字节）：

- 私钥大小
- 公钥大小
- 签名大小
- 总开销（公钥 + 签名）

#### 内存用量

使用 `psutil` 监控峰值内存（单位：MB）：

- 密钥生成峰值内存
- 签名生成峰值内存
- 签名验证峰值内存

**注意**：如果未安装 `psutil`，内存测试会跳过。

### 参数集对比分析

当测试多个参数集时，系统会自动生成对比分析：

- 时间性能对比表
- 空间性能对比表
- 综合性能摘要

## 测试结果解读

### 结果文件格式

测试结果保存在 `testResults/` 目录，包含两种格式：

1. **JSON格式** (`*.json`)：机器可读的详细数据
2. **Markdown格式** (`*.md`)：人类可读的测试报告

### Markdown报告结构

```markdown
# 算法名称 测试报告

## 算法基本信息
- 算法名称、版本、描述
- 支持的安全级别

## 测试配置
- 性能测试迭代次数
- 安全性测试参数

## 参数集测试结果
### 参数集: default
#### 功能完整性测试
- 基本功能测试结果
- 边界测试结果
- 一致性测试结果
- 错误处理测试结果

#### 安全性测试
- EUF-CMA测试结果
- 密钥重用测试结果
- 篡改检测结果
- 随机性测试结果

#### 性能测试结果
**时间性能**
- 密钥生成时间统计
- 签名生成时间统计
- 签名验证时间统计

**空间性能**
- 密钥和签名尺寸

**内存用量**
- 峰值内存使用情况

## 参数集对比分析（如果测试了多个参数集）
- 时间性能对比表
- 空间性能对比表

## 测试总结
- 总体状态
- 通过测试的参数集数量
```

### 结果状态说明

- **PASS**: 所有测试通过
- **FAIL**: 至少一个测试失败
- **WARN**: 警告（不影响总体状态）

### 性能指标解读

#### 时间性能

- **平均值 (mean)**: 多次运行的平均时间，反映典型性能
- **中位数 (median)**: 中间值，不受极端值影响
- **标准差 (std)**: 反映性能稳定性，值越小越稳定
- **最小值/最大值**: 性能范围

#### 空间性能

- **总开销**: 公钥大小 + 签名大小，反映通信开销

## 配置说明

### 配置文件位置

默认配置文件：`config/test_config.yaml`

### 配置项说明

```yaml
# 性能测试配置
performance_iterations: 100  # 性能测试迭代次数（建议50-200）

# 安全性测试配置
max_forgery_attempts: 1000  # EUF-CMA测试最大尝试次数

# 测试消息集合（可选）
test_messages: null
# 自定义消息示例：
# test_messages:
#   - ""  # 空消息
#   - "Hello World!"  # ASCII消息
#   - "测试消息"  # UTF-8消息（会自动编码为bytes）

# 输出配置
output_format:
  - json
  - markdown

# 参数集测试配置
param_testing:
  test_all_params: true  # 是否测试所有参数集
  param_filter: null  # 参数集过滤规则（正则表达式）
```

### 自定义配置

创建自定义配置文件：

```yaml
# my_config.yaml
performance_iterations: 200
max_forgery_attempts: 5000
```

使用自定义配置：

```bash
python3 main.py --algorithm algorithms/sm3_ots --config my_config.yaml
```

## 开发指南

### 添加新算法

1. **创建算法目录**
   ```bash
   mkdir -p algorithms/my_algorithm
   ```

2. **实现算法核心代码**
   - `keygen.py`: 密钥生成
   - `sign.py`: 签名生成
   - `verify.py`: 签名验证
   - 其他辅助模块

3. **创建适配器**
   - 创建 `adapter.py`，实现 `BaseAlgorithm` 接口
   - 参考 `algorithms/sm3_ots/adapter.py`

4. **创建参数配置**
   - 创建 `params.json`，定义参数集
   - 参考 `algorithms/sm3_ots/params.json`

5. **测试算法**
   ```bash
   python3 main.py --algorithm algorithms/my_algorithm
   ```

### 扩展测试模块

可以扩展测试框架，添加新的测试模块：

1. 在 `test_framework/` 中创建新测试类
2. 在 `test_runner.py` 中集成新测试
3. 在 `result_manager.py` 中添加结果处理

### 代码规范

- 使用类型提示（Type Hints）
- 遵循PEP 8代码风格
- 添加文档字符串（Docstrings）
- 使用有意义的变量名

## 故障排除

### 常见问题

#### 1. 算法加载失败

**错误信息：**
```
错误: 在 algorithms/xxx 中未找到 adapter.py
```

**解决方法：**
- 确保算法目录中存在 `adapter.py` 文件
- 检查适配器类是否正确实现 `BaseAlgorithm` 接口

#### 2. 导入错误

**错误信息：**
```
ImportError: attempted relative import with no known parent package
```

**解决方法：**
- 检查适配器中的导入路径
- 参考 `algorithms/sm3_ots/adapter.py` 的导入方式

#### 3. 参数集未找到

**错误信息：**
```
警告: 未找到参数集 'xxx'，跳过
```

**解决方法：**
- 检查 `params.json` 文件格式
- 确认参数集名称拼写正确
- 使用 `--params all` 查看所有可用参数集

#### 4. 内存测试不可用

**信息：**
```
note: psutil未安装，无法监控内存用量
```

**解决方法：**
```bash
pip install psutil
```

#### 5. 配置文件加载失败

**错误信息：**
```
警告: 无法加载配置文件 config/test_config.yaml
```

**解决方法：**
- 检查YAML文件格式
- 确认文件路径正确
- 系统会使用默认配置继续运行

### 调试技巧

1. **启用详细输出**
   - 检查测试过程中的输出信息
   - 查看错误堆栈跟踪

2. **检查算法实现**
   ```python
   # 直接测试算法
   from algorithms.sm3_ots.adapter import SM3OTSAdapter
   algo = SM3OTSAdapter('algorithms/sm3_ots')
   sk, pk = algo.keygen()
   ```

3. **查看测试结果**
   - 检查JSON格式的详细数据
   - 查看Markdown报告中的错误信息

## 参考文档

### 项目文档

- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md): 项目结构详细说明
- [NISTTestPlan.md](NISTTestPlan.md): NIST测试方法参考
- [GUIDE/GUIDE.md](GUIDE/GUIDE.md): SM3-OTS实现指南

### 外部资源

- [NIST后量子密码标准化项目](https://csrc.nist.gov/projects/post-quantum-cryptography)
- [Python类型提示文档](https://docs.python.org/3/library/typing.html)
- [YAML格式规范](https://yaml.org/spec/)

### 示例代码

- `example.py`: SM3-OTS使用示例
- `algorithms/sm3_ots/adapter.py`: 适配器实现示例

## 许可证

本项目仅供学习和研究使用。

## 贡献

欢迎提交Issue和Pull Request。

### 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 联系方式

如有问题或建议，请通过Issue联系。

---

**最后更新**: 2024年11月

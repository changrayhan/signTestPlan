# 项目目录结构说明

## 目录结构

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
│   └── .gitkeep           # 保持目录存在
│
├── config/                 # 配置文件
│   └── test_config.yaml    # 测试配置
│
├── tests/                  # 旧测试文件（保留作为参考）
│   ├── test_keygen.py
│   ├── test_sign.py
│   ├── test_verify.py
│   ├── test_integration.py
│   └── test_benchmark.py
│
├── docs/                   # 文档目录
├── GUIDE/                  # 实现指南
│
├── main.py                 # 主程序入口
├── example.py              # 使用示例（已更新导入路径）
├── requirements.txt        # 依赖管理
├── .gitignore             # Git忽略文件
├── README.md              # 项目文档
├── NISTTestPlan.md        # NIST测试方法参考
└── TEST_REPORT.md         # 测试报告
```

## 目录说明

### algorithms/
存放所有参与测试的签名算法实现。每个算法需要：
- `adapter.py`: 实现`BaseAlgorithm`接口的适配器类
- `params.json`: 参数集配置文件
- 算法核心实现文件

### test_framework/
测试框架核心代码，包括：
- 算法接口定义
- 测试模块（功能、安全、性能）
- 测试运行器和结果管理器

### testResults/
测试结果输出目录，自动生成JSON和Markdown格式的报告。

### config/
测试配置文件，可自定义测试参数。

### tests/
旧的测试文件，保留作为参考。新的测试应通过`main.py`使用测试框架。

## 添加新算法

1. 在`algorithms/`目录下创建算法目录
2. 实现算法核心代码
3. 创建`adapter.py`实现`BaseAlgorithm`接口
4. 创建`params.json`定义参数集
5. 使用`python main.py --algorithm algorithms/your_algorithm`进行测试

## 文件说明

- `main.py`: 主程序，提供命令行界面
- `example.py`: SM3-OTS使用示例
- `README.md`: 项目文档和使用说明
- `NISTTestPlan.md`: NIST测试方法参考文档


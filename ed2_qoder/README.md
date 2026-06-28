# CDC券报销系统 - 运行和测试指南

## 1. 项目概述

这是一个CDC券报销系统，包含两个主要功能：
- **Task (i)**: 生成银行报销文件
- **Task (ii)**: 商户审计查询系统

## 2. 环境准备

### 2.1 Python环境要求
- Python 3.8+
- 安装依赖：`pip install pandas`

### 2.2 文件结构
```
项目根目录/
├── BankCode.csv           # 银行代码表（已提供）
├── complete.py           # 报销文件生成程序
├── query.py              # 审计查询程序
├── loadData.py           # 数据加载模块
├── generate_merchants.py # 商户数据生成器
├── generate_redemptions.py # 兑换数据生成器
├── process_all.py        # 批量处理脚本
└── README.md            # 本说明文件
```

## 3. 完整运行流程

### 3.1 步骤1：生成测试数据

**目的**：创建模拟的商户和兑换交易数据用于测试

**命令**：
```bash
python generate_merchants.py
python generate_redemptions.py
```

**验证方法**：
- 检查是否生成了 `Merchant.csv` 文件
- 检查是否生成了 24 个 `Redeem20251102??.csv` 文件
- 验证命令输出中显示生成了 50 个商户和 24 个兑换文件

**预期输出**：
```
✅ 生成 50 个商户 -> Merchant.csv
✅ 生成 Redeem2025110200.csv (34 笔交易)
✅ 生成 Redeem2025110201.csv (42 笔交易)
...
✅ 生成 Redeem2025110223.csv (28 笔交易)
```

### 3.2 步骤2：生成报销文件

**目的**：处理所有兑换交易数据，按银行分组生成报销文件

**方法1：逐个处理（推荐用于验证）**
```bash
# 处理单个文件
python complete.py Redeem2025110200.csv 20251103

# 批量处理所有24个文件
python process_all.py --reimburse-date 20251103
```

**方法2：直接运行（如果complete.py支持）**
```bash
# 一次性处理所有数据（如果代码支持）
python complete.py --reimburse-date 2025-11-03
```

**验证方法**：
- 检查生成的报销文件数量（应为8-10个银行文件）
- 验证文件命名格式：`[SWIFT_Code]_YYYYMMDD_01.csv`
- 检查文件内容包含正确字段：Merchant_ID, Merchant_Name, Reimburse_ID等
- 验证Reimburse_ID包含UUID后缀确保唯一性

**预期输出**：
```
Generated reimbursement file: DBSSSGSG_20251103_01.csv
Generated reimbursement file: OCBCSGSG_20251103_01.csv
Generated reimbursement file: UOVBSGSG_20251103_01.csv
...
```

### 3.3 步骤3：执行审计查询

**目的**：验证商户的报销记录与兑换记录是否一致

**命令**：
```bash
python query.py --merchant M001 --date 2025-11-02
```

**验证方法**：
- 检查终端输出的审计报告
- 验证是否生成了 `audit_report_M001_20251102.csv` 文件
- 确认兑换总额与报销总额一致
- 检查是否有详细交易信息（Transaction_ID级别）

**预期输出**：
```
===============================================
        商户报销审计报告
===============================================
商户ID        : M001
交易日期      : 2025-11-02

--- Redemption（兑换记录）---
记录数量      : 8 笔
总金额        : $42.00

--- Reimbursement（报销记录）---
记录数量      : 1 笔
总金额        : $42.00

--- 对账结果 ---
差额          : $0.00
状态          : ✅ 金额一致
===============================================

📄 详细报告已保存: audit_report_M001_20251102.csv
```

## 4. 详细验证步骤

### 4.1 验证数据生成
```bash
# 检查商户文件
head -n 5 Merchant.csv

# 检查兑换文件
head -n 5 Redeem2025110200.csv

# 检查银行文件
head -n 5 BankCode.csv
```

### 4.2 验证报销文件生成
```bash
# 列出所有生成的报销文件
ls *_????????_??.csv

# 检查其中一个文件的内容
head -n 5 DBSSSGSG_20251103_01.csv
```

### 4.3 验证审计查询性能
```bash
# 测试查询速度（应为毫秒级，有O(1)哈希索引优化）
time python query.py --merchant M001 --date 2025-11-02
```

## 5. 功能特性验证

### 5.1 自动序号递增验证
```bash
# 运行多次生成报销文件，检查序号自动递增
python process_all.py --reimburse-date 20251103  # 第1次：生成_01.csv
python process_all.py --reimburse-date 20251103  # 第2次：生成_02.csv
python process_all.py --reimburse-date 20251103  # 第3次：生成_03.csv

# 验证文件
ls *_20251103_*.csv  # 应显示_01.csv, _02.csv, _03.csv
```

### 5.2 Reimburse_ID唯一性验证
```bash
# 检查生成的ID是否包含UUID后缀
python -c "
import pandas as pd
df = pd.read_csv('DBSSSGSG_20251103_01.csv')
print('Reimburse_ID格式示例:')
for id in df['Reimburse_ID'].head(3):
    print(f'  {id}')
print(f'ID长度: {len(df[\"Reimburse_ID\"].iloc[0])} 字符')
"
```

### 5.3 O(1)查询优化验证
```bash
# 对比有无哈希索引的查询时间
echo '性能优化验证：'
echo '1. 哈希索引查询：应<0.01秒'
time python query.py --merchant M001 --date 2025-11-02
```

## 6. 常见问题排查

### 6.1 文件不存在错误
**问题**：`FileNotFoundError: BankCode.csv`
**解决**：确保在正确的项目目录下运行命令

### 6.2 模块导入错误
**问题**：`ModuleNotFoundError: No module named 'pandas'`
**解决**：运行 `pip install pandas`

### 6.3 权限错误
**问题**：无法写入CSV文件
**解决**：检查当前目录写入权限

## 7. 完整测试流程示例

```bash
# 1. 清理旧数据
rm -f Merchant.csv Redeem*.csv *_????????_??.csv audit_report_*.csv

# 2. 生成测试数据
python generate_merchants.py
python generate_redemptions.py

# 3. 生成报销文件
python process_all.py --reimburse-date 20251103

# 4. 验证生成的文件
ls -la *_????????_??.csv | wc -l  # 应显示8-10个文件

# 5. 执行审计查询
python query.py --merchant M001 --date 2025-11-02

# 6. 验证查询结果
cat audit_report_M001_20251102.csv | head -n 10
```

## 8. 预期结果总结

运行完整流程后，你应该看到：

1. **数据生成**：50个商户 + 24个兑换文件
2. **报销文件**：8-10个银行的报销CSV文件，格式正确
3. **审计功能**：快速查询，详细报告，金额匹配
4. **性能优化**：查询速度<0.01秒，自动序号递增
5. **唯一性保证**：Reimburse_ID包含UUID后缀
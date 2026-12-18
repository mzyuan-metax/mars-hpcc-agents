# hcDF 使用手册

> 源文档：`X系列_通用计算GPU_hcDF使用手册_CN_V06.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档主要用于指导用户在使用 X 系列通用计算 GPU 时，如何安装部署和应用 hcDF。
## hcDF 介绍
hcDF 是一个基于 X 系列 GPU，处理 DataFrame 数据对象的 Python 计算库。hcDF 提供包括加载、连接、聚合、筛选以及其他数据操作接口，提供的API 接口类似pandas 对应功能的API 接口，熟悉pandas库的数据工程师可以轻松地将基于 pandas 的Python 应用迁移到 hcDF 上。
hcDF-c 是 hcDF 的C++版本，包含一系列动态链接库，覆盖 hcDF 大部分的功能和操作接口。 Dask-hcDF 允许在分布式 GPU 环境中进行高性能的数据处理。
## 软件包
### 软件包信息
hcDF 提供了 htx201-hcdf-<VERSION>-linux-x86_64.tar.xz，可以使用命令 tar -xJf 进行解压，解压后可获得依赖的 hcpy 二进制软件包和 hcdf 二进制软件包。
hcpy 二进制软件包的说明，参见《X 系列通用计算 GPU hcPy 使用手册》。hcdf 二进制软件包的信息说明，参见表 1-1。
表 1-1 hcDF 发布的软件包
| 软件包类型 | 文件名示例 | 说明 |
|---|---|---|
| Python wheel 包 | hcdf-x.y.z.n+bu.v.w.m.wb-cp38-cp38- linux_86_64.whl | 适用于 Python 3.8 的 hcDF Python 二进制扩展包 |
| Python wheel 包 | hcdf-x.y.z.n+bu.v.w.m.wb-cp310-cp310- linux_86_64.whl | 适用于 Python 3.10 的 hcDF Python 二进制扩展包 |
| Python wheel 包 | hcpy-x.y.z.n+bu.v.w.m.wb-cp38-cp38- linux_86_64.whl | 适用于 Python 3.8 的 hcPy Python 二进制扩展包 |
| Python wheel 包 | hcpy-x.y.z.n+bu.v.w.m.wb-cp310-cp310- linux_86_64.whl | 适用于 Python 3.10 的 hcPy Python 二进制扩展包 |
| Python wheel 包 | numbax-x.y.z.n+bu.v.w.m.wb-cp38-cp38- linux_86_64.whl | 适用于 Python 3.8 的 numbax Python 二进制扩展包 |
| 软件包类型 | 文件名示例 | 说明 |
|---|---|---|
| Python wheel 包 | numbax-x.y.z.n+bu.v.w.m.wb-cp310-cp310- linux_86_64.whl | 适用于 Python 3.10 的 numbax Python 二进制扩展包 |
| Python wheel 包 | rmmx-x.y.z.n+bu.v.w.m.wb-cp38-cp38- linux_86_64.whl | 适用于 Python 3.8 的 rmmx Python 二进制扩展包 |
| Python wheel 包 | rmmx-x.y.z.n+bu.v.w.m.wb-cp310-cp310- linux_86_64.whl | 适用于 Python 3.10 的 rmmx Python 二进制扩展包 |
| Python wheel 包 | dask_hcdf-x.y.z.n+bu.v.w.m.wb-py3-none- any.whl | 适用于 Python 3.8 或 3.10 的 Dask_hcDF Python 二进制扩展包 |

## 文档大纲

- 图目录
- 表目录
- 概述
- hcDF 介绍
- 软件包
- 软件包信息
- 软件包内容
- 安装部署
- 依赖关系
- hcDF 安装与卸载
- 安装 hcDF
- 安装 Dask-hcDF
- 安装 hcDF（C++）
- 卸载
- 环境变量设置
- 常见问题
- case1：numbax 报错
- case2：关于 pyarrow 版本依赖关系
- case3：关于 glibc 版本配套
- hcDF 用户指南
- hcDF 和 Dask-hcDF
- hcDF 和 Dask-hcDF 使用场景
- 创建对象
- 查看数据
- 选择数据
- 选择列
- 根据标签选择
- 根据位置索引选择
- 布尔索引
- 多重索引（MultiIndex）
- 缺失数据处理
- 数据操作方法
- 统计
- 应用转换函数（Applymap）
- 计算直方图（Histogramming）
- 字符串方法
- 连接（Concat）
- 合并（Join）
- 分组（Grouping）
- 数据转置（Transpose）
- 时间序列（Time Series）
- 分类（Categoricals）
- 数据转换
- pandas
- NumPy
- I/O 操作
- CSV
- Parquet
- ORC
- hcDF 与 pandas 的比较
- 支持的操作方法
- 数据类型
- Null 或缺失数据
- 迭代
- 输出结果排序
- 浮点运算
- 列名称
- "object"数据类型
- .apply()函数限制
- 支持的数据类型
- NumPy 数据类型
- 关于 object 数据类型
- 小数（Decimal）数据类型
- 嵌套数据类型（List 和 Struct）
- JSON 数据操作
- 读取 JSON 数据
- 处理大型和小型 JSON 行文件
- 展开列表和结构类型的数据
- 处理 JSON 数据
- 缺失数据处理
- 检测缺失数据
- 浮点数据类型和缺失数据
- 日期数据类型
- 计算缺失数据
- 对 Null/NaNs 进行点积和求和运算
- GroupBy 操作中的 NA 数据
- 插入缺失数据
- 使用 fillna 填充缺失数据
- 使用 hcDF 对象填充缺失数据
- 丢弃缺失数据
- 替换任意值
- 字符串/正则表达式替换
- 数值替换
- GroupBy 操作
- 支持的 GroupBy 操作列表
- 分组
- 基于索引层分组
- Grouper 对象
- 聚合
- 应用函数
- 限制说明
- 转换
- 滑窗计算
- hcDF 和 hcPy 互操作
- 将 hcDF 数据帧转换为 hcPy 数组
- 将 hcDF 序列转换为 hcPy 数组
- 将 hcPy 数组转换为 hcDF 数据帧
- 将 hcPy 数组转换为 hcDF 序列
- 混合使用 hcDF 和 hcPy 构建平滑 PyData 工作流
- 将 hcDF 数据帧转换为 hcPy 稀疏矩阵
- pandas 兼容性说明
- DataFrame.quantile
- DataFrame.reindex, Series.reindex
- DataFrame.truncate, Series.truncate
- Where
- MultiIndex.get_loc
- groupby.apply
- 写时复制
- 启用写时复制
- 禁用写时复制
- 执行复制
- 深度复制和浅复制比较
- Dask-hcDF 扩展功能
- 使用 Dask
- 从磁盘格式创建 DataFrame
- 从内存格式创建 DataFrame
- 分布式扩展 Dask-hcDF
- hcDF 编程接口
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（1）

`hcdf`

### 环境变量 / 大写常量（6）

`F3_V06`, `HTHPCC`, `HTMAP`, `HPCC_PATH`, `HPCC_VISIBLE_DEVICES`, `CUDF_COPY_ON_WRITE`

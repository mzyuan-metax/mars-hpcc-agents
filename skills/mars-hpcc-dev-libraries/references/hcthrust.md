# hcThrust API 参考

> 源文档：`X系列_通用计算GPU_hcThrust API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

X 系列通用计算GPU
hcThrust API 参考
CSRD‑23032‑020‑F3_V03	2024‑12‑30
三级保密信息	本文档受NDA 管控
更新记录
目录
### 简介	1
安装	1
Hello thrust	1
| 2 使用Thrust API | 2 使用Thrust API | 2 使用Thrust API | 3 |
|---|---|---|---|
| 2.1 | 算法 | . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 3 |
|  | 2.1.1 | 复制（Copying） . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 3 |
|  |  | 2.1.1.1 复制 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 3 |
|  |  | 2.1.1.2 聚集（Gathering） . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 16 |
|  |  | 2.1.1.3 分散（Scattering） . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 25 |
|  | 2.1.2 | 合并（Merging） . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 34 |
|  |  | 2.1.2.1 thrust::merge . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 36 |
|  |  | 2.1.2.2 thrust::merge . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 38 |
|  |  | 2.1.2.3 thrust::merge . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 39 |
|  |  | 2.1.2.4 thrust::merge . . . . . . . . . . . . . . . . . . . . . . . . . . .

## 文档大纲

- 简介 1
- thrust::make_zip_function
- 占位符对象（Placeholder Object）
- 预定义函数对象（Predefined Function Object）
- define THRUST_UNARY_FUNCTOR_VOID_SPECIALIZATION = see below;
- 迭代器（Iterator）
- thrust::advance
- thrust::distance
- 高级迭代器（Fancy Iterator）
- thrust::make_constant_iterator
- thrust::make_counting_iterator
- thrust::make_discard_iterator
- thrust::make_permutation_iterator
- thrust::make_reverse_iterator
- thrust::make_transform_input_output_iterator
- thrust::make_transform_iterator
- thrust::make_transform_output_iterator
- thrust::make_zip_iterator
- 迭代器标签（Iterator Tag）
- 迭代器标签类（Iterator Tag Class）
- thrust::input_host_iterator_tag
- thrust::output_host_iterator_tag
- thrust::forward_host_iterator_tag
- thrust::bidirectional_host_iterator_tag
- thrust::random_access_host_iterator_tag
- 内存管理（Memory Management）
- 内存管理
- thrust::device_reference
- thrust::device_ptr
- thrust::device_delete
- thrust::device_free
- thrust::device_malloc
- thrust::device_new
- thrust::operator<<
- thrust::device_pointer_cast
- thrust::swap
- thrust::operator<<
- thrust::malloc
- thrust::get_temporary_buffer
- thrust::free
- thrust::return_temporary_buffer
- thrust::raw_pointer_cast
- thrust::raw_reference_cast
- 分配器（Allocator）
- thrust::mr::polymorphic_allocator
- thrust::mr::operator==
- thrust::mr::operator!=
- thrust::operator‑
- thrust::operator*
- thrust::operator/
- thrust::operator+
- thrust::operator‑
- thrust::exp
- thrust::log
- thrust::log10
- thrust::pow
- thrust::sqrt
- thrust::cos
- thrust::sin
- thrust::tan
- thrust::cosh
- thrust::sinh
- thrust::tanh
- thrust::acos
- thrust::asin
- thrust::atan
- thrust::acosh
- thrust::asinh
- thrust::atanh
- thrust::operator<<
- thrust::operator>>
- thrust::operator==
- thrust::operator!=
- 并行执行策略（Parallel Execution Policy）
- thrust::host
- thrust::device
- 随机数生成（Random Number Generation）
- 带预定义参数的随机数引擎（Random Number Engines with Predefined Parameter）
- thrust::random::ranlux24
- thrust::random::ranlux48
- thrust::random::taus88
- thrust::random::default_random_engine
- thrust::random::minstd_rand0
- thrust::random::minstd_rand
- thrust::random::ranlux24_base
- thrust::random::ranlux48_base
- 随机数分布类模板（Random Number Distributions Class Template）
- thrust::random::normal_distribution
- thrust::random::uniform_int_distribution
- thrust::random::uniform_real_distribution
- thrust::random::discard_block_engine
- thrust::random::xor_combine_engine
- thrust::random::operator==
- thrust::random::operator!=
- thrust::random::operator<<
- thrust::random::operator>>
- thrust::random::operator==
- thrust::random::operator!=
- thrust::random::operator<<
- thrust::random::operator>>
- 随机数引擎类模板（Random Number Engine Adaptor Class Template）
- thrust::random::linear_congruential_engine
- thrust::random::linear_feedback_shift_engine
- thrust::random::subtract_with_carry_engine
- thrust::random::operator==
- thrust::random::operator!=
- thrust::random::operator<<
- thrust::random::operator>>
- thrust::random::operator==
- thrust::random::operator!=
- thrust::random::operator<<
- thrust::random::operator>>
- thrust::random::operator==
- thrust::random::operator!=
- thrust::random::operator<<
- thrust::random::operator>>
- 系统（System）
- 系统
- thrust::system::cpp::pointer
- thrust::system::cpp::universal_pointer
- thrust::system::cpp::reference
- thrust::system::omp::pointer
- thrust::system::omp::universal_pointer
- thrust::system::omp::reference
- thrust::system::tbb::pointer
- thrust::system::tbb::universal_pointer
- thrust::system::tbb::reference
- 系统诊断（System Diagnostics）
- thrust::system::error_category
- thrust::system::error_code
- thrust::system::error_condition
- thrust::system::system_error
- thrust::system::generic_category
- thrust::system::system_category
- thrust::system::make_error_code
- thrust::system::operator<
- thrust::system::operator<<
- thrust::system::make_error_condition
- thrust::system::operator<
- thrust::system::operator==
- thrust::system::operator!=
- thrust::system::system_error::system_error
- thrust::system::system_error::~system_error
- thrust::system::system_error::code
- thrust::system::system_error::what
- 工具库（Utility）
- Pair
- thrust::pair
- thrust::tuple_element
- thrust::operator==
- thrust::operator<
- thrust::operator!=
- thrust::operator>
- thrust::operator<=
- thrust::operator>=
- thrust::swap
- thrust::make_pair
- 交换（Swap）
- thrust::swap
- 元组（Tuple）
- …（共 203 个标题，此处截取前 160 个）

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（269）

`thrust::merge`, `thrust::merge_by_key`, `thrust::set_difference`, `thrust::set_intersection`, `thrust::set_symmetric_difference`, `thrust::set_union`, `thrust::set_difference_by_key`, `thrust::set_intersection_by_key`, `thrust::set_symmetric_difference_by_key`, `thrust::set_union_by_key`, `thrust::sort`, `thrust::stable_sort`, `thrust::sort_by_key`, `thrust::stable_sort_by_key`, `thrust::host_vector`, `thrust::swap`, `thrust::device_vector`, `thrust::not1`, `thrust::not2`, `thrust::make_zip_function`, `thrust::advance`, `thrust::distance`, `thrust::make_constant_iterator`, `thrust::make_counting_iterator`, `thrust::make_discard_iterator`, `thrust::make_permutation_iterator`, `thrust::make_reverse_iterator`, `thrust::make_transform_input_output_iterator`, `thrust::make_transform_iterator`, `thrust::make_transform_output_iterator`, `thrust::make_zip_iterator`, `thrust::input_host_iterator_tag`, `thrust::output_host_iterator_tag`, `thrust::forward_host_iterator_tag`, `thrust::bidirectional_host_iterator_tag`, `thrust::random_access_host_iterator_tag`, `thrust::device_reference`, `thrust::device_ptr`, `thrust::device_delete`, `thrust::device_free`, `thrust::device_malloc`, `thrust::device_new`, `thrust::operator`, `thrust::device_pointer_cast`, `thrust::malloc`, `thrust::get_temporary_buffer`, `thrust::free`, `thrust::return_temporary_buffer`, `thrust::raw_pointer_cast`, `thrust::raw_reference_cast`, `thrust::mr`, `thrust::system`, `thrust::universal_ptr`, `thrust::complex`, `thrust::abs`, `thrust::arg`, `thrust::norm`, `thrust::conj`, `thrust::polar`, `thrust::proj`, `thrust::exp`, `thrust::log`, `thrust::log10`, `thrust::pow`, `thrust::sqrt`, `thrust::cos`, `thrust::sin`, `thrust::tan`, `thrust::cosh`, `thrust::sinh`, `thrust::tanh`, `thrust::acos`, `thrust::asin`, `thrust::atan`, `thrust::acosh`, `thrust::asinh`, `thrust::atanh`, `thrust::host`, `thrust::device`, `thrust::random`, `thrust::swap_ranges`, `thrust::detail`, `thrust::uninitialized_copy`, `thrust::uninitialized_copy_n`, `thrust::copy`, `thrust::copy_n`, `thrust::device_vectors`, `thrust::gather`, `thrust::gather_if`, `thrust::scatter`, `thrust::scatter_if`, `thrust::pair`, `thrust::inclusive_scan`, `thrust::exclusive_scan`, `thrust::inclusive_scan_by_key`, `thrust::exclusive_scan_by_key`, `thrust::transform_inclusive_scan`, `thrust::transform_exclusive_scan`, `thrust::iterator_traits`, `thrust::reduce`, `thrust::reduce_by_key`, `thrust::equal`, `thrust::count`, `thrust::count_if`, `thrust::min_element`, `thrust::max_element`, `thrust::minmax_element`, `thrust::all_of`, `thrust::any_of`, `thrust::none_of`, `thrust::is_sorted`, `thrust::is_sorted_until`, `thrust::is_partitioned`, `thrust::inner_product`, `thrust::transform_reduce`, `thrust::partition`, `thrust::partition_copy`, `thrust::stable_partition`, `thrust::stable_partition_copy`, `thrust::shuffle`, `thrust::shuffle_copy`, `thrust::remove`, `thrust::remove_copy`, `thrust::remove_if`, `thrust::remove_copy_if`, `thrust::unique`, `thrust::unique_copy`, `thrust::unique_by_key`, `thrust::unique_by_key_copy`, `thrust::unique_count`, `thrust::copy_if`, `thrust::find_if`, `thrust::find_if_not`, `thrust::mismatch`, `thrust::find`, `thrust::partition_point`, `thrust::upper_bound`, `thrust::binary_search`, `thrust::equal_range`, `thrust::lower_bound`, `thrust::less`, `thrust::greater`, `thrust::adjacent_difference`, `thrust::generate`, `thrust::generate_n`, `thrust::sequence`, `thrust::tabulate`, `thrust::transform`, `thrust::transform_if`, `thrust::fill`, `thrust::fill_n`, `thrust::uninitialized_fill`, `thrust::uninitialized_fill_n`, `thrust::for_each`, `thrust::for_each_n`, `thrust::replace`, `thrust::replace_if`, `thrust::replace_copy`, `thrust::replace_copy_if`, `thrust::host_vector继承自`, `thrust::device_vector继承自`, `thrust::unary_function`, `thrust::binary_function`, `thrust::unary_negate`, `thrust::binary_negate`, `thrust::zip_function函数`, `thrust::placeholders`, `thrust::plus`, `thrust::minus`, `thrust::multiplies`, `thrust::divides`, `thrust::modulus`, `thrust::negate`, `thrust::square`, `thrust::bit_and`, `thrust::bit_or`, `thrust::bit_xor`, `thrust::equal_to`, `thrust::not_equal_to`, `thrust::greater_equal`, `thrust::less_equal`, `thrust::identity`, `thrust::maximum`, `thrust::minimum`, `thrust::project1st`, `thrust::project2nd`, `thrust::logical_and`, `thrust::logical_or`, `thrust::logical_not`, `thrust::iterator_facade`, `thrust::iterator_core_access`, `thrust::permutation_iterator`, `thrust::reverse_iterator`, `thrust::transform_input_output_iterator`, `thrust::transform_iterator`, `thrust::transform_output_iterator`, `thrust::zip_iterator`, `thrust::tuple`, `thrust::constant_iterator`, `thrust::counting_iterator`, `thrust::discard_iterator`, `thrust::iterator_adaptor`, `thrust::input_device_iterator_tag`, `thrust::device_system_tag`, `thrust::single_pass_traversal_tag`, `thrust::output_device_iterator_tag`, `thrust::forward_device_iterator_tag`, `thrust::forward_traversal_tag`, `thrust::bidirectional_device_iterator_tag`, `thrust::bidirectional_traversal_tag`, `thrust::random_access_device_iterator_tag`, `thrust::random_access_traversal_tag`, `thrust::pointer`, `thrust::reference`, `thrust::execution_policy`, `thrust::device_ptr_memory_resource`, `thrust::device_allocator`, `thrust::device_malloc_allocator`, `thrust::device_new_allocator`, `thrust::host_execution_policy`, `thrust::device_execution_policy`, `thrust::device算法调用混合`, `thrust::cpp`, `thrust::hc`, `thrust::omp`, `thrust::tbb`, `thrust::tuple_element`, `thrust::tuple_size函数`, `thrust::make_pair`, `thrust::tuple_size`, `thrust::get`, `thrust::make_tuple`, `thrust::tie`, `thrust::proclaim_contiguous_iterator`, `thrust::conjunction_value`, `thrust::disjunction_value`, `thrust::negation_value`, `thrust::remove_cvref`, `thrust::voider类型`, `thrust::integer_sequence`, `thrust::index_sequence`, `thrust::make_integer_sequence`, `thrust::make_index_sequence`, `thrust::make_reversed_integer_sequence`, `thrust::make_reversed_index_sequence`, `thrust::integer_sequence_push_front`, `thrust::integer_sequence_push_back`, `thrust::is_contiguous_iterator`, `thrust::is_execution_policy`, `thrust::is_operator_less_function_object`, `thrust::is_operator_greater_function_object`, `thrust::is_operator_less_or_greater_function_object`, `thrust::is_operator_plus_function_object`, `thrust::conjunction`, `thrust::disjunction`, `thrust::negation`, `thrust::remove_cvref_t`, `thrust::is_contiguous_iterator_v`, `thrust::is_execution_policy_v`, `thrust::is_operator_less_function_object_v`, `thrust::is_operator_greater_function_object_v`, `thrust::is_operator_less_or_greater_function_object_v`, `thrust::is_operator_plus_function_object_v`, `thrust::conjunction_v`, `thrust::disjunction_v`, `thrust::negation_v`, `thrust::conjunction_value_v`, `thrust::disjunction_value_v`, `thrust::negation_value_v`

### 环境变量 / 大写常量（10）

`F3_V03`, `HTHPCC`, `THRUST_UNARY_FUNCTOR_VOID_SPECIALIZATION`, `THRUST_BINARY_FUNCTOR_VOID_SPECIALIZATION`, `THRUST_BINARY_FUNCTOR_VOID_SPECIALIZATION_OP`, `THRUST_HOST_SYSTEM_NAMESPACE`, `THRUST_DEVICE_SYSTEM_NAMESPACE`, `THRUST_INLINE_CONSTANT`, `THRUST_DEVICE_SYSTEM`, `THRUST_PROCLAIM_CONTIGUOUS_ITERATOR`

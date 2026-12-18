# 12 · 模块管理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「模块管理」
> 本模块函数数：15

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcFuncGetAttribute`](#hcfuncgetattribute) | 找出给定函数的特定属性。 |
| [`hcFuncGetModule`](#hcfuncgetmodule) | 返回模块句柄。 |
| [`hcGetFuncBySymbol`](#hcgetfuncbysymbol) | 获取指向与入口函数 symbolPtr 匹配的设备入口函数的指针。 |
| [`hcLinkAddData`](#hclinkadddata) | 向挂起的链接器调用添加输入。 |
| [`hcLinkAddFile`](#hclinkaddfile) | 向挂起的链接器调用添加文件输入。 |
| [`hcLinkComplete`](#hclinkcomplete) | 完成挂起的链接器调用。 |
| [`hcLinkCreate`](#hclinkcreate) | 创建挂起的 JIT 链接器调用。 |
| [`hcLinkDestroy`](#hclinkdestroy) | 销毁JIT 链接器调用的状态。 |
| [`hcModuleGetFunction`](#hcmodulegetfunction) | 如果模块中存在 kname 函数，将提取该函数。 |
| [`hcModuleGetGlobal`](#hcmodulegetglobal) | 从模块返回全局指针。 |
| [`hcModuleLoad`](#hcmoduleload) | 将代码对象从文件加载到模块中。 |
| [`hcModuleLoadData`](#hcmoduleloaddata) | 从驻留在主机内存中的代码对象构建模块。镜像（image）是指向该位置的指针。 |
| [`hcModuleLoadDataEx`](#hcmoduleloaddataex) | 从驻留在主机内存中的代码对象构建模块。 图像是指向该位置的指针。未使用选项。 调用 hcDrvModuleLoadData。 |
| [`hcModuleLoadFatBinary`](#hcmoduleloadfatbinary) | 从驻留在主机内存中的 fatbin 构建模块。fatbin 是指向那个位置的指针。 |
| [`hcModuleUnload`](#hcmoduleunload) | 释放模块。 |

## 函数详情

### hcFuncGetAttribute

```c
hcError_t hcFuncGetAttribute (int * value, hcFunction_attribute attrib, hcFunction_t hfunc)
```

找出给定函数的特定属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `value` | 给定函数的特定属性值 |
| in | `attrib` | 待查询的函数特定属性 |
| in | `hfunc` | 待查询的函数 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidDeviceFunction`

**说明 / 约束**

在*pi 中返回 hfunc 给定的内核属性 attrib 的整数值。支持的属性如下： HC_FUNC_ATTRIBUTE_MAX_THREADS_PER_BLOCK: 每个块的最大线程数，超过该线程数，函数的启 动将失败。这个数字取决于函数和当前加载函数的设备。 HC_FUNC_ATTRIBUTE_SHARED_SIZE_BYTES: 此函数所需的每个块静态分配的共享内存的大小，以字节为单位。不包括用户在运行时请求的动态分配的共享内存。 HC_FUNC_ATTRIBUTE_CONST_SIZE_BYTES: 此函数所需的用户分配的常量内存的大小，以字节为单位。 HC_FUNC_ATTRIBUTE_LOCAL_SIZE_BYTES: 此函数每个线程使用的本地内存的大小，以字节为单位）。 HC_FUNC_ATTRIBUTE_NUM_REGS: 此函数每个线程使用的寄存器数。 HC_FUNC_ATTRIBUTE_BINARY_VERSION: 为其编译函数的二进制架构版本。此值为：二进制主版本 *10+二进制次版本，因此二进制 1.3 函数将返回值 13。请注意，对于没有正确编码的二进制架构版本的遗留输出，将返回值 10。 HC_FUNC_CACHE_MODE_CA: 用于指示是否已使用用户指定的选项“-Xptxas --dlcm=ca”集编译函数的属性。 HC_FUNC_ATTRIBUTE_MAX_DYNAMIC_SHARED_SIZE_BYTES: 动态分配的共享内存的最大大小，以字节为单位。 HC_FUNC_ATTRIBUTE_PREFERRED_SHARED_MEMORY_CARVEOUT: 首选共享内存，L1 缓存拆分率， 占总共享内存的百分比。

---

### hcFuncGetModule

```c
hcError_t hcFuncGetModule (hcModule_t * module, hcFunction_t f)
```

返回模块句柄。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `module` | 返回的模块句柄 |
| in | `f` | 用于检索模块的函数 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle, hcErrorSymbolNotFound`

**说明 / 约束**

在*module 中返回函数 hfunc 所在的模块的句柄。模块的生命周期与加载它的上下文的生命周期相对应，或者直到显式卸载模块为止。HC 运行时管理加载到主*context 中的自己的模块。如果此 API 返回的句柄 引用 HC 运行时加载的模块，则对该模块调用 hcModuleUnload()将导致未定义的行为。

---

### hcGetFuncBySymbol

```c
hcError_t hcGetFuncBySymbol (hcFunction_t * functionPtr, const void * symbolPtr)
```

获取指向与入口函数 symbolPtr 匹配的设备入口函数的指针。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `functionPtr` |  |
|  | `symbolPtr` |  |

**返回值**

`#hcSuccess，hcErrorInvalidValue`

**说明 / 约束**

在 functionPtr 中返回符号 symbolPtr 对应的设备入口函数。

---

### hcLinkAddData

```c
hcError_t hcLinkAddData (hcLinkState_t state, hcJitInputType type, void * data, size_t size, const char * name, unsigned int numOptions, hcJitOption * options, void ** optionValues)
```

向挂起的链接器调用添加输入。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `state` | 挂起的链接器操作 |
| in | `type` | 输入数据的类型 |
| in | `data` | 挂起的链接器操作 |
| in | `size` | 输入数据的类型 |
| in | `name` | 挂起的链接器操作 |
| in | `numOptions` | 选项的大小 |
| in | `options` | 要创建的选项仅适用于此输入 |
| in | `optionValues` | 选项值数组，每个值强制转换为 void* |

**返回值**

`hcSuccess, hcErrorInvalidHandle, hcErrorInvalidValue, #hcErrorInvalidImage, #hcErrorOutOfMemory, #hcErrorNoBinaryForGpu`

**说明 / 约束**

数据的所有权由调用者保留。此调用返回后，不会保留对任何输入的引用。

---

### hcLinkAddFile

```c
hcError_t hcLinkAddFile (hcLinkState_t state, hcJitInputType type, const char * path, unsigned int numOptions, hcJitOption * options, void ** optionValues)
```

向挂起的链接器调用添加文件输入。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `state` | 挂起的链接器操作 |
| in | `type` | 输入数据的类型 |
| in | `path` | 输入文件的路径 |
| in | `numOptions` | 选项的大小 |
| in | `options` | 要创建的选项仅适用于此输入 |
| in | `optionValues` | 选项值数组，每个值强制转换为 void* |

**返回值**

`hcSuccess, hcErrorInvalidHandle, hcErrorInvalidValue, #hcErrorInvalidImage, #hcErrorOutOfMemory, #hcErrorNoBinaryForGpu`

**说明 / 约束**

数据的所有权由调用者保留。此调用返回后，不会保留对任何输入的引用。此方法相当于对文件的内容调用 hcLinkAddData。

---

### hcLinkComplete

```c
hcError_t hcLinkComplete (hcLinkState_t state, void ** dataOut, size_t * sizeOut)
```

完成挂起的链接器调用。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `state` | 挂起的链接器调用 |
| out | `dataOut` | 输入数据的类型 |
| out | `sizeOut` | 输入文件的路径 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorOutOfMemory`

**说明 / 约束**

完成挂起的链接器操作，并返回链接设备代码的数据镜像，可与 hcModuleLoadData 一起使用。数据由 state 所有，因此应在通过 hcLinkDestroy 销毁状态之前加载数据。此调用不销毁状态。

---

### hcLinkCreate

```c
hcError_t hcLinkCreate (unsigned int numOptions, hcJitOption * options, void ** optionValues, hcLinkState_t * stateOut)
```

创建挂起的 JIT 链接器调用。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `numOptions` | 选项数组的大小 |
| in | `options` | 链接器和编译器选项的数组 |
| in | `optionValues` | 选项值数组，每个值强制转换为 void* |
| out | `stateOut` | 成功后，它将包含一个 hcLinkState_t 来指定并完成此操作 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorOutOfMemory, hcErrorJitCompilerNotFound`

**说明 / 约束**

如果调用成功，则调用者拥有返回的 hcLinkState_t，该 hcLinkState_t 最终应使用 hcLinkDestroy 销毁。设备代码机器规格（32 或 64 位）将与调用应用相匹配。 如果使用输出选项，optionValues 必须在hcLinkState_t 的生命周期内保持有效。此调用返回后，将不保留对输入的其他引用。

---

### hcLinkDestroy

```c
hcError_t hcLinkDestroy (hcLinkState_t state)
```

销毁JIT 链接器调用的状态。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `state` | 链接器调用的状态对象 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcModuleGetFunction

```c
hcError_t hcModuleGetFunction (hcFunction_t * function, hcModule_t module, const char * kname)
```

如果模块中存在 kname 函数，将提取该函数。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `function` | 返回的函数句柄 |
| in | `module` | 从中检索函数的模块 |
| in | `kname` | 要检索的函数的名称 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotFound, hcErrorInvalidDevice`

**说明 / 约束**

在 *function 中返回 模块 中名称 为 name 的函 数的句柄 。如果不存 在该名称 的函数 ， hcModuleGetFunction()返回 hcErrorNotFound。

---

### hcModuleGetGlobal

```c
hcError_t hcModuleGetGlobal (hcDeviceptr_t * dptr, size_t * bytes, hcModule_t hmod, const char * name)
```

从模块返回全局指针。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dptr` | 返回的全局设备指针 |
| in | `bytes` | 返回的全局大小，以字节为单位 |
| in | `hmod` | 从中检索全局的模块 |
| in | `name` | 要检索的全局的名称 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotFound, hcErrorInvalidDevice`

**说明 / 约束**

在*iadptr 和*字 bytes 中返回位于模块 hmod 中、名称为 name 的全局的基址指针和大小。如果不存在该名称的变量，hcModuleGetFunction()返回 hcErrorNotFound。参数 dptr 和bytes 都是可选的。如果其中一个为 NULL，则会忽略它。

---

### hcModuleLoad

```c
hcError_t hcModuleLoad (hcModule_t * module, const char * fname)
```

将代码对象从文件加载到模块中。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `fname` | 要加载的模块的文件名 |
| out | `module` | 返回的模块 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorDuplicateLoadModule, hcErrorFileNotFound, hcErrorInvalidKernelFile, #hcErrorNoBinaryForGpu`

**说明 / 约束**

获取文件名 fname 并将相应的模块模 module 加载到当前上下文中。HC 驱动 API 不试图延迟分配模块所需的资源；如果无法分配模块所需的函数和数据（常量和全局）的内存，则 hcModuleLoad 将失败。该文件应该是 htcc 输出的 out 文件或 hcfb 文件。

---

### hcModuleLoadData

```c
hcError_t hcModuleLoadData (hcModule_t * module, const void * image)
```

从驻留在主机内存中的代码对象构建模块。镜像（image）是指向该位置的指针。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `module` | 返回的模块 |
| in | `image` | 要加载的模块数据 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorAlreadyMapped, hcErrorDuplicateLoadModule, hcErrorFileNotFound, hcErrorInvalidKernelFile, #hcErrorNoBinaryForGpu`

**说明 / 约束**

获取指针image 并将相应的模块模module 加载到当前上下文中。指针可以通过映射out 或 hcfb 文件、将 out 或 hcfb 文件作为以'\0'结尾的文本字符串传递、或者将 out 或 hcfb 对象合并到可执行资源中并使用诸如 Windows FindResource()之类的操作系统调用来获得指针。

---

### hcModuleLoadDataEx

```c
hcError_t hcModuleLoadDataEx (hcModule_t * module, const void * image, unsigned int numOptions, hcJitOption * options, void ** optionValues)
```

从驻留在主机内存中的代码对象构建模块。 图像是指向该位置的指针。未使用选项。 调用 hcDrvModuleLoadData。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `module` | 返回的模块 |
| in | `image` | 要加载的模块数据 |
| in | `numOptions` | 选项的尺寸 |
| in | `options` | JIT |
| in | `option` | JIT 的值 |
|  | `optionValues` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorAlreadyMapped, hcErrorDuplicateLoadModule, hcErrorFileNotFound, hcErrorInvalidKernelFile, #hcErrorNoBinaryForGpu`

**说明 / 约束**

获取指针image 并将相应的模块模module 加载到当前上下文中。指针可以通过映射out 或 hcfb 文件、将 out 或 hcfb 文件作为以'\0'结尾的文本字符串传递、或者将 out 或 hcfb 对象合并到可执行资源中并使用诸如 Windows FindResource()之类的操作系统调用来获得指针。选项作为数组通过 options 传递，任何相应的参数都以 optionValues 形式传递。使用 numOptions 提供选项总数。使用 optionValues 返回输出。

---

### hcModuleLoadFatBinary

```c
hcError_t hcModuleLoadFatBinary (hcModule_t * module, const void * fatbin)
```

从驻留在主机内存中的 fatbin 构建模块。fatbin 是指向那个位置的指针。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `module` | 返回的模块 |
| in | `fatbin` | 要加载的胖二进制（fat binary） |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorAlreadyMapped, hcErrorDuplicateLoadModule, hcErrorFileNotFound, hcErrorInvalidKernelFile, #hcErrorNoBinaryForGpu`

**说明 / 约束**

获取指针 fatbin 并将相应的模块模 module 加载到当前上下文中。指针表示一个胖二进制对象，它是不同输出文件的集合，所有文件都表示相同的设备代码，但针对不同的架构进行了编译和优化。

---

### hcModuleUnload

```c
hcError_t hcModuleUnload (hcModule_t module)
```

释放模块。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `module` | 要卸载的模块 |

**返回值**

`hcSuccess, hcErrorNotFound从当前上下文中卸载模块。`

---

# hcDNN API 参考

> 源文档：`X系列_通用计算GPU_hcDNN API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

# X 系列通用计算GPU
hcDNN API 参考
CSRD‑23027‑020‑F3_V03	2024‑12‑30
三级保密信息	本文档受NDA 管控
更新记录
目录
| 1 简介 | 1 简介 | 1 简介 | 1 |
|---|---|---|---|
| 2 hcdnn_ops_infer | 2 hcdnn_ops_infer | 2 hcdnn_ops_infer | 2 |
| 2.1 数据类型参考 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1 数据类型参考 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1 数据类型参考 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
| 2.1.1 不透明结构类型的指针 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1.1 不透明结构类型的指针 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1.1 不透明结构类型的指针 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
| 2.1.1.1 hcdnnActivationDescriptor_t . . . . . . . . . . . . . . . . . . . . . . . . | 2.1.1.1 hcdnnActivationDescriptor_t . . . . . . . . . . . . . . . . . . . . . . . . | 2.1.1.1 hcdnnActivationDescriptor_t . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
| 2.1.1.2 hcdnnCTCLossDescriptor_t . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1.1.2 hcdnnCTCLossDescriptor_t . . . . . . . . . . . . . . . . . . . . . . . . . |

## 文档大纲

- X 系列通用计算GPU
- hcdnn_ops_infer
- hcdnn_ops_train
- hcdnn_cnn_infer
- hcdnn_cnn_train
- hcdnn_adv_infer
- hcdnn_adv_train
- hcdnnBackend
- hcdnn
- hcdnn_ops_infer
- 数据类型参考
- 不透明结构类型的指针
- hcdnnActivationDescriptor_t
- hcdnnCTCLossDescriptor_t
- hcdnnDropoutDescriptor_t
- hcdnnFilterDescriptor_t
- hcdnnLRNDescriptor_t
- hcdnnOpTensorDescriptor_t
- hcdnnPoolingDescriptor_t
- hcdnnReduceTensorDescriptor_t
- hcdnnSpatialTransformerDescriptor_t
- hcdnnTensorDescriptor_t
- hcdnnTensorTransformDescriptor_t
- 枚举类型
- hcdnnActivationMode_t
- HCDNN_ACTIVATION_SIGMOID
- HCDNN_ACTIVATION_RELU
- HCDNN_ACTIVATION_TANH
- HCDNN_ACTIVATION_CLIPPED_RELU
- HCDNN_ACTIVATION_ELU
- HCDNN_ACTIVATION_IDENTITY
- HCDNN_ACTIVATION_SWISH
- hcdnnBatchNormMode_t
- HCDNN_BATCHNORM_PER_ACTIVATION
- HCDNN_BATCHNORM_SPATIAL
- HCDNN_BATCHNORM_SPATIAL_PERSISTENT
- hcdnnBatchNormOps_t
- HCDNN_BATCHNORM_OPS_BN
- HCDNN_BATCHNORM_OPS_BN_ACTIVATION
- HCDNN_BATCHNORM_OPS_BN_ADD_ACTIVATION
- hcdnnCTCLossAlgo_t
- HCDNN_CTC_LOSS_ALGO_DETERMINISTIC
- HCDNN_CTC_LOSS_ALGO_NON_DETERMINISTIC
- hcdnnDataType_t
- HCDNN_DATA_FLOAT
- HCDNN_DATA_DOUBLE
- HCDNN_DATA_HALF
- HCDNN_DATA_INT8
- HCDNN_DATA_INT32
- HCDNN_DATA_INT8x4
- HCDNN_DATA_UINT8
- HCDNN_DATA_UINT8x4
- HCDNN_DATA_INT8x32
- HCDNN_DATA_BFLOAT16
- HCDNN_DATA_INT64
- HCDNN_DATA_BOOLEAN
- hcdnnDeterminism_t
- HCDNN_NON_DETERMINISTIC
- HCDNN_DETERMINISTIC
- hcdnnDivNormMode_t
- HCDNN_DIVNORM_PRECOMPUTED_MEANS
- hcdnnErrQueryMode_t
- HCDNN_ERRQUERY_RAWCODE
- HCDNN_ERRQUERY_NONBLOCKING
- HCDNN_ERRQUERY_BLOCKING
- hcdnnFoldingDirection_t
- HCDNN_TRANSFORM_FOLD
- HCDNN_TRANSFORM_UNFOLD
- hcdnnIndicesType_t
- HCDNN_32BIT_INDICES
- HCDNN_64BIT_INDICES
- HCDNN_16BIT_INDICES
- HCDNN_8BIT_INDICES
- hcdnnLRNMode_t
- 值
- hcdnnMathType_t
- HCDNN_DEFAULT_MATH
- HCDNN_TENSOR_OP_MATH
- HCDNN_TENSOR_OP_MATH_ALLOW_CONVERSION
- HCDNN_FMA_MATH
- hcdnnNanPropagation_t
- HCDNN_NOT_PROPAGATE_NAN
- HCDNN_PROPAGATE_NAN
- hcdnnNormAlgo_t
- HCDNN_NORM_ALGO_STANDARD
- HCDNN_NORM_ALGO_PERSIST
- hcdnnNormMode_t
- HCDNN_NORM_PER_ACTIVATION
- HCDNN_NORM_PER_CHANNEL
- hcdnnNormOps_t
- HCDNN_NORM_OPS_NORM
- HCDNN_NORM_OPS_NORM_ACTIVATION
- HCDNN_NORM_OPS_NORM_ADD_ACTIVATION
- hcdnnOpTensorOp_t
- HCDNN_OP_TENSOR_ADD
- HCDNN_OP_TENSOR_MUL
- HCDNN_OP_TENSOR_MIN
- HCDNN_OP_TENSOR_MAX
- HCDNN_OP_TENSOR_SQRT
- HCDNN_OP_TENSOR_NOT
- hcdnnPoolingMode_t
- HCDNN_POOLING_MAX
- HCDNN_POOLING_AVERAGE_COUNT_INCLUDE_PADDING
- HCDNN_POOLING_AVERAGE_COUNT_EXCLUDE_PADDING
- HCDNN_POOLING_MAX_DETERMINISTIC
- hcdnnReduceTensorIndices_t
- HCDNN_REDUCE_TENSOR_NO_INDICES
- HCDNN_REDUCE_TENSOR_FLATTENED_INDICES
- hcdnnReduceTensorOp_t
- HCDNN_REDUCE_TENSOR_ADD
- HCDNN_REDUCE_TENSOR_MUL
- HCDNN_REDUCE_TENSOR_MIN
- HCDNN_REDUCE_TENSOR_MAX
- HCDNN_REDUCE_TENSOR_AMAX
- HCDNN_REDUCE_TENSOR_AVG
- HCDNN_REDUCE_TENSOR_NORM1
- HCDNN_REDUCE_TENSOR_NORM2
- HCDNN_REDUCE_TENSOR_MUL_NO_ZEROS
- hcdnnRNNAlgo_t
- HCDNN_RNN_ALGO_STANDARD
- HCDNN_RNN_ALGO_PERSIST_STATIC
- HCDNN_RNN_ALGO_PERSIST_DYNAMIC
- hcdnnSamplerType_t
- HCDNN_SAMPLER_BILINEAR
- hcdnnSeverity_t
- 值
- hcdnnSoftmaxAlgorithm_t
- HCDNN_SOFTMAX_FAST
- HCDNN_SOFTMAX_ACCURATE
- HCDNN_SOFTMAX_LOG
- hcdnnSoftmaxMode_t
- HCDNN_SOFTMAX_MODE_INSTANCE
- HCDNN_SOFTMAX_MODE_CHANNEL
- hcdnnStatus_t
- HCDNN_STATUS_SUCCESS
- HCDNN_STATUS_NOT_INITIALIZED
- HCDNN_STATUS_ALLOC_FAILED
- HCDNN_STATUS_BAD_PARAM
- HCDNN_STATUS_ARCH_MISMATCH
- HCDNN_STATUS_MAPPING_ERROR
- HCDNN_STATUS_EXECUTION_FAILED
- HCDNN_STATUS_INTERNAL_ERROR
- HCDNN_STATUS_NOT_SUPPORTED
- HCDNN_STATUS_LICENSE_ERROR
- HCDNN_STATUS_RUNTIME_PREREQUISITE_MISSING
- HCDNN_STATUS_RUNTIME_IN_PROGRESS
- HCDNN_STATUS_RUNTIME_FP_OVERFLOW
- hcdnnTensorFormat_t
- HCDNN_TENSOR_NCHW
- HCDNN_TENSOR_NHWC
- HCDNN_TENSOR_NCHW_VECT_C
- API 参考
- API 函数
- hcdnnActivationForward()
- activationDesc
- alpha, beta
- xDesc
- x
- yDesc
- y
- …（共 3242 个标题，此处截取前 160 个）

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（499）

`hcdnnAdvInferVersionCheck`, `hcdnnBuildRNNDynamic`, `hcdnnCreateAttnDescriptor`, `hcdnnCreatePersistentRNNPlan`, `hcdnnCreateRNNDataDescriptor`, `hcdnnCreateRNNDescriptor`, `hcdnnCreateSeqDataDescriptor`, `hcdnnDestroyAttnDescriptor`, `hcdnnDestroyPersistentRNNPlan`, `hcdnnDestroyRNNDataDescriptor`, `hcdnnDestroyRNNDescriptor`, `hcdnnDestroySeqDataDescriptor`, `hcdnnFindRNNForwardInferenceAlgorithmEx`, `hcdnnGetAttnDescriptor`, `hcdnnGetMultiHeadAttnBuffers`, `hcdnnGetMultiHeadAttnWeights`, `hcdnnGetRNNBackwardWeightsAlgorithmMaxCount`, `hcdnnGetRNNBiasMode`, `hcdnnGetRNNDataDescriptor`, `hcdnnGetRNNDescriptor_v6`, `hcdnnGetRNNDescriptor_v8`, `hcdnnGetRNNForwardInferenceAlgorithmMaxCount`, `hcdnnGetRNNLinLayerBiasParams`, `hcdnnGetRNNLinLayerMatrixParams`, `hcdnnGetRNNMatrixMathType`, `hcdnnGetRNNPaddingMode`, `hcdnnGetRNNParamsSize`, `hcdnnGetRNNProjectionLayers`, `hcdnnGetRNNTempSpaceSizes`, `hcdnnGetRNNTrainingReserveSize`, `hcdnnGetRNNWeightParams`, `hcdnnGetRNNWeightSpaceSize`, `hcdnnGetRNNWorkspaceSize`, `hcdnnGetSeqDataDescriptor`, `hcdnnMultiHeadAttnForward`, `hcdnnRNNForward`, `hcdnnRNNForwardInference`, `hcdnnRNNForwardInferenceEx`, `hcdnnRNNGetClip`, `hcdnnRNNGetClip_v8`, `hcdnnRNNSetClip`, `hcdnnRNNSetClip_v8`, `hcdnnSetAttnDescriptor`, `hcdnnSetPersistentRNNPlan`, `hcdnnSetRNNAlgorithmDescriptor`, `hcdnnSetRNNBiasMode`, `hcdnnSetRNNDataDescriptor`, `hcdnnSetRNNDescriptor_v6`, `hcdnnSetRNNDescriptor_v8`, `hcdnnSetRNNMatrixMathType`, `hcdnnSetRNNPaddingMode`, `hcdnnSetRNNProjectionLayers`, `hcdnnSetSeqDataDescriptor`, `hcdnnAdvTrainVersionCheck`, `hcdnnCreateCTCLossDescriptor`, `hcdnnCTCLoss`, `hcdnnCTCLoss_v8`, `hcdnnDestroyCTCLossDescriptor`, `hcdnnFindRNNBackwardDataAlgorithmEx`, `hcdnnFindRNNBackwardWeightsAlgorithmEx`, `hcdnnFindRNNForwardTrainingAlgorithmEx`, `hcdnnGetCTCLossDescriptor`, `hcdnnGetCTCLossDescriptorEx`, `hcdnnGetCTCLossDescriptor_v8`, `hcdnnGetCTCLossWorkspaceSize`, `hcdnnGetCTCLossWorkspaceSize_v8`, `hcdnnMultiHeadAttnBackwardData`, `hcdnnMultiHeadAttnBackwardWeights`, `hcdnnRNNBackwardData`, `hcdnnRNNBackwardData_v8`, `hcdnnRNNBackwardDataEx`, `hcdnnRNNBackwardWeights`, `hcdnnRNNBackwardWeights_v8`, `hcdnnRNNBackwardWeightsEx`, `hcdnnRNNForwardTraining`, `hcdnnRNNForwardTrainingEx`, `hcdnnSetCTCLossDescriptor`, `hcdnnSetCTCLossDescriptorEx`, `hcdnnSetCTCLossDescriptor_v8`, `hcdnnBackendCreateDescriptor`, `hcdnnBackendDestroyDescriptor`, `hcdnnBackendExecute`, `hcdnnBackendFinalize`, `hcdnnBackendGetAttribute`, `hcdnnBackendInitialize`, `hcdnnBackendSetAttribute`, `hcdnnSetDropoutDescriptor`, `hcdnnGetDropoutDescriptor`, `hcdnnRestoreDropoutDescriptor`, `hcdnnSetFilter4dDescriptor`, `hcdnnCreate`, `hcdnnCreateLRNDescriptor`, `hcdnnOpTensor`, `hcdnnCreateOpTensorDescriptor`, `hcdnnCreatePoolingDescriptor`, `hcdnnSetPoolingNdDescriptor`, `hcdnnSetPooling2dDescriptor`, `hcdnnCreateReduceTensorDescriptor`, `hcdnnCreateSpatialTransformerDescriptor`, `hcdnnDestroySpatialTransformerDescriptor`, `hcdnnSetTensorNdDescriptor`, `hcdnnCreateTensorTransformDescriptor`, `hcdnnActivationForward`, `hcdnnConvolutionBiasActivationForward`, `hcdnnBatchNormalizationForwardTraining`, `hcdnnBatchNormalizationBackward`, `hcdnnDeriveBNTensorDescriptor`, `hcdnnQueryRuntimeError`, `hcdnnBatchNormalizationForwardTrainingEx`, `hcdnnBatchNormalizationBackwardEx`, `hcdnnDivisiveNormalizationForward`, `hcdnnDivisiveNormalizationBackward`, `hcdnnNormalizationForwardTraining`, `hcdnnNormalizationBackward`, `hcdnnNormalizationForwardInference`, `hcdnnGetNormalizationBackwardWorkspaceSize`, `hcdnnGetNormalizationTrainingReserveSpaceSize`, `hcdnnReduceTensor`, `hcdnnSetSpatialTransformerNdDescriptor`, `hcdnnSpatialTfSamplerForward`, `hcMalloc`, `hcdnnAddTensor`, `hcdnnBatchNormalizationForwardInference`, `hcdnnCopyAlgorithmDescriptor`, `hcdnnCreateActivationDescriptor`, `hcdnnCreateAlgorithmDescriptor`, `hcdnnCreateAlgorithmPerformance`, `hcdnnCreateDropoutDescriptor`, `hcdnnCreateFilterDescriptor`, `hcdnnCreateTensorDescriptor`, `hcdnnDeriveNormTensorDescriptor`, `hcdnnDestroy`, `hcdnnDestroyActivationDescriptor`, `hcdnnDestroyAlgorithmDescriptor`, `hcdnnDestroyAlgorithmPerformance`, `hcdnnDestroyDropoutDescriptor`, `hcdnnDestroyFilterDescriptor`, `hcdnnDestroyLRNDescriptor`, `hcdnnDestroyOpTensorDescriptor`, `hcdnnDestroyPoolingDescriptor`, `hcdnnDestroyReduceTensorDescriptor`, `hcdnnDestroyTensorDescriptor`, `hcdnnDestroyTensorTransformDescriptor`, `hcdnnDropoutForward`, `hcdnnDropoutGetReserveSpaceSize`, `hcdnnDropoutBackward`, `hcdnnDropoutGetStatesSize`, `hcdnnGetActivationDescriptor`, `hcdnnGetActivationDescriptorSwishBeta`, `hcdnnGetAlgorithmDescriptor`, `hcdnnGetAlgorithmPerformance`, `hcdnnGetAlgorithmSpaceSize`, `hcdnnGetCallback`, `hcdnnGetHpccrtVersion`, `hcdnnGetErrorString`, `hcdnnGetFilter4dDescriptor`, `hcdnnGetFilterNdDescriptor`, `hcdnnGetFilterSizeInBytes`, `hcdnnGetLRNDescriptor`, `hcdnnGetOpTensorDescriptor`, `hcdnnGetPooling2dDescriptor`, `hcdnnGetPooling2dForwardOutputDim`, `hcdnnGetPoolingNdDescriptor`, `hcdnnGetPoolingNdForwardOutputDim`, `hcdnnGetProperty`, `hcdnnGetReduceTensorDescriptor`, `hcdnnGetReductionIndicesSize`, `hcdnnGetReductionWorkspaceSize`, `hcdnnGetStream`, `hcdnnGetTensor4dDescriptor`, `hcdnnGetTensorNdDescriptor`, `hcdnnGetTensorSizeInBytes`, `hcdnnGetTensorTransformDescriptor`, `hcdnnGetVersion`, `hcdnnInitTransformDest`, `hcdnnLRNCrossChannelForward`, `hcdnnOpsInferVersionCheck`, `hcdnnPoolingForward`, `hcdnnRestoreAlgorithm`, `hcdnnSaveAlgorithm`, `hcdnnScaleTensor`, `hcdnnSetActivationDescriptor`, `hcdnnSetActivationDescriptorSwishBeta`, `hcdnnSetAlgorithmDescriptor`, `hcdnnSetAlgorithmPerformance`, `hcdnnSetCallback`, `hcdnnConvolutionBackwardData`, `hcdnnSetFilterNdDescriptor`, `hcdnnConvolutionBackwardFilter`, `hcdnnSetLRNDescriptor`, `hcdnnSetOpTensorDescriptor`, `hcdnnSetReduceTensorDescriptor`, `hcdnnSetStream`, `hcdnnSetTensor`, `hcdnnSetTensor4dDescriptor`, `hcdnnSetTensor4dDescriptorEx`, `hcdnnTransformTensor`, `hcdnnSetTensorNdDescriptorEx`, `hcdnnSetTensorTransformDescriptor`, `hcdnnSoftmaxForward`, `hcdnnSpatialTfGridGeneratorForward`, `hcdnnTransformFilter`, `hcdnnTransformTensorEx`, `hcdnnActivationBackward`, `hcdnnGetBatchNormalizationBackwardExWorkspaceSize`, `hcdnnGetBatchNormalizationForwardTrainingExWorkspaceSize`, `hcdnnGetBatchNormalizationTrainingExReserveSpaceSize`, `hcdnnGetNormalizationForwardTrainingWorkspaceSize`, `hcdnnLRNCrossChannelBackward`, `hcdnnOpsTrainVersionCheck`, `hcdnnPoolingBackward`, `hcdnnSoftmaxBackward`, `hcdnnSpatialTfGridGeneratorBackward`, `hcdnnSpatialTfSamplerBackward`, `hcdnnGetConvolutionBackwardDataAlgorithm_v7`, `hcdnnFindConvolutionForwardAlgorithm`, `hcdnnConvolutionForward`, `hcdnnSetConvolution2dDescriptor`, `hcdnnCnnInferVersionCheck`, `hcdnnGetConvolution2dForwardOutputDim`, `hcdnnCreateConvolutionDescriptor`, `hcdnnDestroyConvolutionDescriptor`, `hcdnnFindConvolutionBackwardDataAlgorithm`, `hcdnnGetConvolutionBackwardDataAlgorithmMaxCount`, `hcdnnFindConvolutionBackwardDataAlgorithmEx`, `hcdnnFindConvolutionForwardAlgorithmEx`, `hcdnnGetConvolution2dDescriptor`, `hcdnnGetConvolutionBackwardDataWorkspaceSize`, `hcdnnGetConvolutionForwardAlgorithmMaxCount`, `hcdnnGetConvolutionForwardWorkspaceSize`, `hcdnnGetConvolutionGroupCount`, `hcdnnGetConvolutionMathType`, `hcdnnGetConvolutionNdDescriptor`, `hcdnnGetConvolutionNdForwardOutputDim`, `hcdnnGetConvolutionReorderType`, `hcdnnGetFoldedConvBackwardDataDescriptors`, `hcdnnIm2Col`, `hcdnnReorderFilterAndBias`, `hcdnnSetConvolutionGroupCount`, `hcdnnSetConvolutionNdDescriptor`, `hcdnnSetConvolutionReorderType`, `hcdnnDestroyFusedOptionsPlan`, `hcdnnCreateFusedOpsVariantParamPack`, `hcdnnDestroyFusedOpsVariantParamPack`, `hcdnnSetFusedOpsConstParamPackAttribute`, `hcdnnGetFusedOpsConstParamPackAttribute`, `hcdnnCnnTrainVersionCheck`, `hcdnnConvolutionBackwardBias`, `hcdnnCreateFusedOpsConstParamPack`, `hcdnnCreateFusedOpsPlan`, `hcdnnDestroyFusedOpsConstParamPack`, `hcdnnDestroyFusedOpsPlan`, `hcdnnFindConvolutionBackwardFilterAlgorithm`, `hcdnnGetConvolutionBackwardFilterAlgorithmMaxCount`, `hcdnnFindConvolutionBackwardFilterAlgorithmEx`, `hcdnnFusedOpsExecute`, `hcdnnGetConvolutionBackwardFilterAlgorithm_v7`, `hcdnnGetConvolutionBackwardFilterWorkspaceSize`, `hcdnnGetFusedOpsVariantParamPackAttribute`, `hcdnnMakeFusedOpsPlan`, `hcdnnSetFusedOpsVariantParamPackAttribute`, `hcdnnGetMultiHeadAttnWeight`, `hcdnnRNGetClim`, `hcdnn_ops_infer`, `hcdnnActivationDescriptor_t`, `hcdnnCTCLossDescriptor_t`, `hcdnnDropoutDescriptor_t`, `hcdnnFilterDescriptor_t`, `hcdnnHandle_t`, `hcdnnLRNDescriptor_t`, `hcdnnOpTensorDescriptor_t`, `hcdnnPoolingDescriptor_t`, `hcdnnReduceTensorDescriptor_t`, `hcdnnSpatialTransformerDescriptor_t`, `hcdnnTensorDescriptor_t`, `hcdnnTensorTransformDescriptor_t`, `hcdnnActivationMode_t`, `hcdnnBatchNormMode_t`, `hcdnnBatchNormOps_t`, `hcdnnCTCLossAlgo_t`, `hcdnnDataType_t`, `hcdnnDeterminism_t`, `hcdnnDivNormMode_t`, `hcdnnErrQueryMode_t`, `hcdnnFoldingDirection_t`, `hcdnnIndicesType_t`, `hcdnnLRNMode_t`, `hcdnnMathType_t`, `hcdnnNanPropagation_t`, `hcdnnNormAlgo_t`, `hcdnnNormMode_t`, `hcdnnNormOps_t`, `hcdnnOpTensorOp_t`, `hcdnnPoolingMode_t`, `hcdnnReduceTensorIndices_t`, `hcdnnReduceTensorOp_t`, `hcdnnRNNAlgo_t`, `hcdnnSamplerType_t`, `hcdnnSeverity_t`, `hcdnnSoftmaxAlgorithm_t`, `hcdnnSoftmaxMode_t`, `hcdnnStatus_t`, `hcdnnTensorFormat_t`, `hcdnn_adv_train`, `hcdnnLossNormalizationMode_t`, `hcdnnWgradMode_t`, `hcdnn_backend`, `hcdnnBackendAttributeName_t`, `hcdnnBackendAttributeType_t`, `hcdnnBackendBehaviorNote_t`, `hcdnnBackendDescriptorType_t`, `hcdnnBackendHeurMode_t`, `hcdnnBackendKnobType_t`, `hcdnnBackendLayoutType_t`, `hcdnnBackendNormFwdPhase_t`, `hcdnnBackendNormMode_t`, `hcdnnBackendNumericalNote_t`, `hcdnnBackendTensorReordering_t`, `hcdnnBnFinalizeStatsMode_t`, `hcdnnFraction_t`, `hcdnnGenStatsMode_t`, `hcdnnPaddingMode_t`, `hcdnnPointwiseMode_t`, `hcdnnResampleMode_t`, `hcdnnRngDistribution_t`, `hcdnnSignalMode_t`, `hcdnnBackendDescriptor_t`, `hcdnn_ops_train`, `hcdnn_cnn_infer`, `hcdnn_cnn_train`, `hcdnn_adv_infer`, `hcdnnBackend`, `hcdnn`, `hcdnnCrea`, `hcdnnDe`, `hcdnnCreat`, `hcdnnCre`, `hcdnnSetFilterNdDe`, `hcdnnSetLRN`, `hcdnnSe`, `hcdnnSetSpatialTransformerNd`, `hcdnnSetTen`, `hcdnnDestroyTensorTransformDescrip`, `hcdnnActivation`, `hcdnnConvolutionBiasActivationFor`, `hcdnnActi`, `hcdnnBatchNormalizationForwardInfer`, `hcdnnBatchNormalization`, `hcdnnBatchNormalizationBack`, `hcdnnGetBatchNormalizationForwardTrain`, `hcdnnGetBatchNormaliza`, `hcdnnGetBatchNor`, `hcdnnConvolutionFwdAlgo_t`, `hcdnndivisionNormalizationBackward`, `hcdnnTensorTransfor`, `hcdnnLRNCross`, `hcdnnNormalAlgo_t`, `hcdnnNor`, `hcdnnGetNormalizationFor`, `hcdnnGet`, `hcdnnNormalization`, `hcdnnGetNormalizationForwardTrainingWorkspace`, `hcdnnPooling`, `hcdnnSoftmaxAlgorithm`, `hcdnnBatchNormaliza`, `hcdnnOpTensorDe`, `hcdnnBatch`, `hcdnnBatchNor`, `hcdnnNormaliza`, `hcdnnSetLRNDe`, `hcdnnNormal`, `hcdnnTensorDescrip`, `hcdnnQueryRuntimeEr`, `hcdnnQueryRun`, `hcdnnBatchNormalMode_t`, `hcdnnRe`, `hcdnnDebug_t`, `hcdnnTen`, `hcdnnTensorTransformDe`, `hcdnnDeriveBNTensorDe`, `hcdnnGetBatchNormalizationTrain`, `hcdnnGetBatchNormalizationForwardTrainingExWorkspace`, `hcdnnGetBatchNormalizationTrainingExReserveSpace`, `hcdnnGetBatchNormalizationTrainingExRe`, `hcdnnDeriveB`, `hcdnnNormalizationBack`, `hcdnnGetNormalizationTrainingReserveS`, `hcdnnConvolutionDescriptor_t`, `hcdnnSet`, `hcdnnConvolutionBwdDataAlgoPerf_t`, `hcdnnConvolutionBwdDataAlgorithm_t`, `hcdnnFindConvolutionBackward`, `hcdnnConvolutionBwdDataAlgo_t`, `hcdnnConvolutionFwdAlgoPerf_t`, `hcdnnGetConvolutionForwardAlgorithm_v7`, `hcdnnConvolutionBwdFilterAlgo_t`, `hcdnnConvolutionMode_t`, `hcdnnReorderType_t`, `hcdnnSetCon`, `hcdnnConvo`, `hcdnnGetConvolutionNdForwardOutput`, `hcdnnConvolutionBias`, `hcdnnConvolutionFw`, `hcdnnGetConvolutionFor`, `hcdnnConvolution`, `hcdnnGetConvolutionForwardAlgo`, `hcdnnConvolutionFor`, `hcdnnCon`, `hcdnnSetConvolutionMathType`, `hcdnnFusedOpsConstParamPack_t`, `hcdnnFusedOps`, `hcdnnFusedOpsPlan_t`, `hcdnnFusedOpsPlan`, `hcdnnCreateFuse`, `hcdnnFusedOpsVariantParamPack_t`, `hcdnnConvolutionBwdFilterAlgoPerf_t`, `hcdnnFindConvolutionBackwardFilter`, `hcdnnFusedOps_t`, `hcdnnFusedOpsConstParamLabel_t`, `hcdnnFusedOpsPointerPlaceHolder_t`, `hcdnnFilter`, `hcdnnTensor`, `hcdnnFusedOp_t`, `hcdnnFusedOpsVariantParamLabel_t`, `hcdnnSetFusedOpsVariantParamPack`, `hcdnnGetFusedOpsVariantParamPack`, `hcdnnConvolutionB`, `hcdnnFuse`, `hcdnnFusedOp`, `hcdnnFusedOpsExecut`, `hcdnnFusedOpsVariantParamLa`, `hcdnnAttnDescriptor_t`, `hcdnnDestroyAttnDe`, `hcdnnPersistentRNNPlan_t`, `hcdnnRNNDataDescriptor_t`, `hcdnnCreateR`, `hcdnnRNNDescriptor_t`, `hcdnnCreateRN`, `hcdnnSeqDataDescriptor_t`, `hcdnnDestroySe`, `hcdnnDirectionMode_t`, `hcdnnRNNFor`, `hcdnnForwardMode_t`, `hcdnnMultiHeadAttnWeightKind_t`, `hcdnnRNNBiasMode_t`, `hcdnnRNNMode_t`, `hcdnnRNNClipMode_t`, `hcdnnRNNSet`, `hcdnnRNNDataLayout_t`, `hcdnnGetRNNDataDescrip`, `hcdnnRNNInputMode_t`, `hcdnnRNNPaddingMode_t`, `hcdnnSeqDataAxis_t`, `hcdnnSeqDataAxis_t常量也用于hcdnnSetSeqDataDescriptor`, `hcdnnCreatePersistentRNN`, `hcdnnDestroySeqDataDescrip`, `hcdnnDestroyRNNDataDescrip`, `hcdnnAlgorithmPerformance_t数组`, `hcdnnMul`, `hcdnnMultiHeadAttnBack`, `hcdnnMultiHeadAttnBackward`, `hcdnnCreateRNNDescrip`, `hcdnnGetRNNDescrip`, `hcdnnGetRNNLinLayer`, `hcdnnGetRNNLinLay`, `hcdnnRNNBiasMode_tbiasMode`, `hcdnnGetRNNLinLayerMa`, `hcdnnGetRNNMatrix`, `hcdnnGetRNNPadding`, `hcdnnGetRNNParams`, `hcdnnGetRNNProjection`, `hcdnnGetRNNTrainingRe`, `hcdnnGetRNNWorkspace`, `hcdnnMultiHea`, `hcdnnGetRN`, `hcdnnSetRNNDescriptor_V8`, `hcdnnSetRNNDescrip`, `hcdnnSetRN`, `hcdnnSetRNNProjectionLay`, `hcdnnMultiHeadAt`, `hcdnnSetRNNMatrix`, `hcdnnSetRNNPadding`, `hcdnnSetRNNProjection`, `hcdnnRNNBack`, `hcdnnSetCTCLossDescrip`, `hcdnnSetCTCLoss`, `hcdnnAlgorithmPerformance_t`, `hcdnnLossNor`, `hcdnnFilterDe`, `hcdnnRN`, `hcdnnSetRNN`, `hcdnnRNN`, `hcdnnRNNBackwardWeightsEX`, `hcdnnBnFinalizeStats`, `hcdnnReduc`, `hcdnnBackendTenso`, `hcdnnBackendNumericalNot_t`, `hcdnnBackendGetAt`, `hcdnnBack`

### 环境变量 / 大写常量（80）

`F3_V03`, `HCDNN_BACKEND_CONVOLUTION_DESCRIPTOR`, `HCDNN_BACKEND_ENGINE_DESCRIPTOR`, `HCDNN_BACKEND_ENGINECFG_DESCRIPTOR`, `HCDNN_BACKEND_ENGINEHEUR_DESCRIPTOR`, `HCDNN_BACKEND_EXECUTION_PLAN_DESCRIPTOR`, `HCDNN_BACKEND_INTERMEDIATE_INFO_DESCRIPTOR`, `HCDNN_BACKEND_KNOB_CHOICE_DESCRIPTOR`, `HCDNN_BACKEND_KNOB_INFO_DESCRIPTOR`, `HCDNN_BACKEND_LAYOUT_INFO_DESCRIPTOR`, `HCDNN_BACKEND_MATMUL_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_CONCAT_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_CONVOLUTION_BACKWARD`, `HCDNN_BACKEND_OPERATION_CONVOLUTION_BACKWARD_FILTER`, `HCDNN_BACKEND_OPERATION_CONVOLUTION_FORWARD_`, `HCDNN_BACKEND_OPERATION_GEN_STATS_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_MATMUL_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_NORM_BACKWARD_DESCRI`, `HCDNN_BACKEND_OPERATION_NORM_FORWARD_DESCRI`, `HCDNN_BACKEND_OPERATION_POINTWISE_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_REDUCTION_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_RESAMPLE_BWD_DESCRI`, `HCDNN_BACKEND_OPERATION_RESAMPLE_FWD_DESCRI`, `HCDNN_BACKEND_OPERATION_RNG_DESCRIPTOR`, `HCDNN_BACKEND_OPERATION_SIGNAL_DESCRIPTOR`, `HCDNN_BACKEND_OPERATIONGRAPH_DESCRIPTOR`, `HCDNN_BACKEND_POINTWISE_DESCRIPTOR`, `HCDNN_BACKEND_REDUCTION_DESCRIPTOR`, `HCDNN_BACKEND_RESAMPLE_DESCRIPTOR`, `HCDNN_BACKEND_RNG_DESCRIPTOR`, `HCDNN_BACKEND_TENSOR_DESCRIPTOR`, `HCDNN_BACKEND_VARIANT_PACK_DESCRIPTOR`, `HCDNN_ACTIVATION_SIGMOID`, `HCDNN_ACTIVATION_RELU`, `HCDNN_ACTIVATION_TANH`, `HCDNN_ACTIVATION_CLIPPED_RELU`, `HCDNN_ACTIVATION_ELU`, `HCDNN_ACTIVATION_IDENTITY`, `HCDNN_CONVOLUTION_FWD_ALGO_IMPLICIT_PRECOMP_GEMM`, `HCDNN_ACTIVATION_SWISH`, `HCDNN_BATCHNORM_PER_ACTIVATION`, `HCDNN_BATCHNORM_SPATIAL`, `HCDNN_BATCHNORM_SPATIAL_PERSISTENT`, `HCDNN_DATA_FLOAT`, `HCDNN_DATA_HALF`, `HCDNN_BATCHNORM_OPS_BN`, `HCDNN_BATCHNORM_OPS_BN_ACTIVATION`, `HCDNN_BATCHNORM_OPS_BN_ADD_ACTIVATION`, `HCDNN_CTC_LOSS_ALGO_DETERMINISTIC`, `HCDNN_CTC_LOSS_ALGO_NON_DETERMINISTIC`, `HCDNN_DATA_DOUBLE`, `HCDNN_DATA_INT8`, `HCDNN_DATA_INT32`, `HCDNN_TENSOR_NCHW_VECT_C`, `HCDNN_DATA_UINT8`, `HCDNN_DATA_BFLOAT16`, `HCDNN_DATA_INT64`, `HCDNN_DATA_BOOLEAN`, `HCDNN_TYPE_BOOLEAN`, `HTHPCC`, `HCDNN_NON_DETERMINISTIC`, `HCDNN_DETERMINISTIC`, `HCDNN_DIVNORM_PRECOMPUTED_MEANS`, `HCDNN_ERRQUERY_RAWCODE`, `HCDNN_ERRQUERY_NONBLOCKING`, `HCDNN_ERRQUERY_BLOCKING`, `HCDNN_TRANSFORM_FOLD`, `HCDNN_TRANSFORM_UNFOLD`, `HCDNN_32BIT_INDICES`, `HCDNN_64BIT_INDICES`, `HCDNN_16BIT_INDICES`, `HCDNN_8BIT_INDICES`, `HCDNN_LRN_CROSS_CHANNEL_DIM1`, `HCDNN_DEFAULT_MATH`, `HCDNN_TENSOR_OP_MATH`, `HCDNN_TENSOR_OP_MATH_ALLOW_CONVERSION`, `HCDNN_FMA_MATH`, `HCDNN_NOT_PROPAGATE_NAN`, `HCDNN_PROPAGATE_NAN`, `HCDNN_NORM_ALGO_STANDARD`

#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <hc_runtime.h>
#include <hc_common.h>

__global__ void waveProbe(int *out) {
    if (threadIdx.x == 0) out[blockIdx.x] = warpSize;
}

int main() {
    int rt = 0, drv = 0;
    hcError_t e = hcRuntimeGetVersion(&rt);
    printf("hcRuntimeGetVersion: err=%d version=%d\n", (int)e, rt);
    e = hcDriverGetVersion(&drv);
    printf("hcDriverGetVersion: err=%d version=%d\n", (int)e, drv);
    int full = 0, branch = 0, build = 0;
    e = hcRuntimeGetFullVersion(&full, &branch, &build);
    printf("hcRuntimeGetFullVersion: err=%d version=%d branch=%d build=%d\n", (int)e, full, branch, build);

    int n = 0;
    e = hcGetDeviceCount(&n);
    printf("hcGetDeviceCount: err=%d count=%d\n", (int)e, n);

    hcDeviceProp_t prop;
    memset(&prop, 0, sizeof(prop));
    e = hcGetDeviceProperties(&prop, 0);
    printf("hcGetDeviceProperties(0): err=%d\n", (int)e);
    printf("  name=%s\n", prop.name);
    printf("  totalGlobalMem=%zu (%.1f GiB) multiProcessorCount=%d\n",
           prop.totalGlobalMem, prop.totalGlobalMem / 1073741824.0, prop.multiProcessorCount);
    printf("  warpSize=%d waveSize=%d major=%d minor=%d\n", prop.warpSize, prop.waveSize, prop.major, prop.minor);
    printf("  sharedMemPerBlock=%zu maxThreadsPerBlock=%d regsPerBlock=%d\n",
           prop.sharedMemPerBlock, prop.maxThreadsPerBlock, prop.regsPerBlock);
    printf("  memBusWidth=%d l2CacheSize=%d maxThreadsPerMultiProcessor=%d\n",
           prop.memoryBusWidth, prop.l2CacheSize, prop.maxThreadsPerMultiProcessor);
    printf("  cooperativeLaunch=%d managedMemory=%d canMapHostMemory=%d unifiedAddressing=%d\n",
           prop.cooperativeLaunch, prop.managedMemory, prop.canMapHostMemory, prop.unifiedAddressing);
    printf("  has3dGrid=%d hasDynamicParallelism=%d\n", prop.arch.has3dGrid, prop.arch.hasDynamicParallelism);

    int val = 0;
    struct { int attr; const char *name; } attrs[] = {
        {hcDeviceAttributeMaxThreadsPerBlock, "MaxThreadsPerBlock"},
        {hcDeviceAttributeWarpSize, "WarpSize"},
        {hcDeviceAttributeMultiProcessorCount, "MultiProcessorCount"},
        {hcDeviceAttributeMaxThreadsPerMultiProcessor, "MaxThreadsPerMultiProcessor"},
        {hcDeviceAttributeComputeCapabilityMajor, "ComputeCapabilityMajor"},
        {hcDeviceAttributeComputeCapabilityMinor, "ComputeCapabilityMinor"},
    };
    for (auto &a : attrs) {
        val = -1;
        e = hcDeviceGetAttribute(&val, (enum hcDeviceAttribute_t)a.attr, 0);
        printf("attr %-30s = %d (err=%d)\n", a.name, val, (int)e);
    }

    printf("hcGetErrorString(hcErrorInvalidValue)='%s'\n", hcGetErrorString(hcErrorInvalidValue));

    // kernel + warpSize value
    int *d = nullptr;
    e = hcMalloc((void **)&d, sizeof(int) * 4);
    printf("hcMalloc err=%d\n", (int)e);
    waveProbe<<<4, 64>>>(d);
    e = hcGetLastError();
    printf("waveProbe launch err=%d (%s)\n", (int)e, hcGetErrorString(e));
    int h[4] = {0, 0, 0, 0};
    e = hcMemcpy(h, d, sizeof(h), hcMemcpyDeviceToHost);
    printf("kernel-observed warpSize: %d %d %d %d (memcpy err=%d)\n", h[0], h[1], h[2], h[3], (int)e);
    e = hcFree(d);
    printf("hcFree err=%d\n", (int)e);

    // compile-check corrected 3D peer params type
    hcMemcpy3DPeerParms pp;
    memset(&pp, 0, sizeof(pp));
    pp.srcDevice = 0;
    pp.dstDevice = 1;
    printf("hcMemcpy3DPeerParms sizeof=%zu (compile check ok)\n", sizeof(pp));
    return 0;
}

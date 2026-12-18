#include <hc_runtime.h>
#include <cstdio>

__global__ void vecAdd(const float* a, const float* b, float* c, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) c[i] = a[i] + b[i];
}

int main() {
    int n = 1024;
    size_t bytes = n * sizeof(float);
    float *hA = new float[n], *hB = new float[n], *hC = new float[n];
    for (int i = 0; i < n; ++i) { hA[i] = 1.0f; hB[i] = 2.0f; hC[i] = 0.0f; }
    float *dA, *dB, *dC;
    hcMalloc((void **)&dA, bytes);
    hcMalloc((void **)&dB, bytes);
    hcMalloc((void **)&dC, bytes);
    hcMemcpy(dA, hA, bytes, hcMemcpyHostToDevice);
    hcMemcpy(dB, hB, bytes, hcMemcpyHostToDevice);

    hcStream_t s;
    hcStreamCreate(&s);
    vecAdd<<<(n + 255) / 256, 256, 0, s>>>(dA, dB, dC, n);
    hcStreamSynchronize(s);
    hcMemcpy(hC, dC, bytes, hcMemcpyDeviceToHost);

    bool ok = true;
    for (int i = 0; i < n; ++i) if (hC[i] != 3.0f) { ok = false; break; }
    printf("vecadd_verified: %s (hC[0]=%.1f)\n", ok ? "PASS" : "FAIL", hC[0]);

    hcStreamDestroy(s);
    hcFree(dA); hcFree(dB); hcFree(dC);
    delete[] hA; delete[] hB; delete[] hC;
    return ok ? 0 : 1;
}

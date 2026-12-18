#include <hc_runtime.h>
int main() {
    char luid[8] = {0};
    unsigned int mask = 0;
    return (int)hcDeviceGetLuid(luid, &mask, 0);
}

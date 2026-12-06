// query_device.cu
// Query CUDA devices and print detailed properties.
// Compile: nvcc query_device.cu -o query_device
// Run: ./query_device

#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define cudaCheck(ans) { gpuAssert((ans), __FILE__, __LINE__); }
inline void gpuAssert(cudaError_t code, const char *file, int line, bool abort=true) {
    if (code != cudaSuccess) {
        fprintf(stderr, "CUDA Error: %s %s %d\n", cudaGetErrorString(code), file, line);
        if (abort) exit(code);
    }
}

static const char* boolStr(bool v) { return v ? "Yes" : "No"; }
static double bytesToGB(size_t b) { return (double)b / (1024.0*1024.0*1024.0); }

int main() {
    int deviceCount = 0;
    cudaError_t err = cudaGetDeviceCount(&deviceCount);
    if (err == cudaErrorNoDevice || deviceCount == 0) {
        printf("No CUDA-capable devices detected.\n");
        return 0;
    }
    cudaCheck(err);

    printf("Detected %d CUDA device(s)\n\n", deviceCount);

    for (int dev = 0; dev < deviceCount; ++dev) {
        cudaDeviceProp prop;
        cudaCheck(cudaGetDeviceProperties(&prop, dev));

        printf("-------------------------------------------------\n");
        printf("Device %d: %s\n", dev, prop.name);
        printf("  Compute capability: %d.%d\n", prop.major, prop.minor);
        printf("  Total global memory: %.2f GB (%zu bytes)\n", bytesToGB(prop.totalGlobalMem), prop.totalGlobalMem);
        printf("  Shared memory per block: %zu bytes\n", prop.sharedMemPerBlock);
        printf("  Registers per block: %d\n", prop.regsPerBlock);
        printf("  Warp size: %d\n", prop.warpSize);
        printf("  Max threads per block: %d\n", prop.maxThreadsPerBlock);
        printf("  Max threads dimensions: [%d, %d, %d]\n", prop.maxThreadsDim[0], prop.maxThreadsDim[1], prop.maxThreadsDim[2]);
        printf("  Max grid dimensions:    [%d, %d, %d]\n", prop.maxGridSize[0], prop.maxGridSize[1], prop.maxGridSize[2]);
        printf("  Multiprocessors (SMs): %d\n", prop.multiProcessorCount);
        printf("  Clock rate: %.2f MHz\n", prop.clockRate / 1000.0f);
        printf("  Memory clock rate: %.2f MHz\n", prop.memoryClockRate / 1000.0f);
        printf("  Memory bus width: %d-bit\n", prop.memoryBusWidth);
        printf("  L2 cache size: %d bytes\n", prop.l2CacheSize);
        printf("  Max threads per multiprocessor: %d\n", prop.maxThreadsPerMultiProcessor);

        // A few boolean / capability flags
        printf("  Concurrent kernels: %s\n", boolStr(prop.concurrentKernels));
        printf("  ECC enabled: %s\n", boolStr(prop.ECCEnabled));
        printf("  Unified addressing: %s\n", boolStr(prop.unifiedAddressing));
        printf("  PCI Bus ID: %d, PCI Device ID: %d\n", prop.pciBusID, prop.pciDeviceID);

        // Query some attributes not in cudaDeviceProp using cudaDeviceGetAttribute
        int asyncEngineCount = 0;
        cudaCheck(cudaDeviceGetAttribute(&asyncEngineCount, cudaDevAttrAsyncEngineCount, dev));
        int canMapHostMemory = 0;
        cudaCheck(cudaDeviceGetAttribute(&canMapHostMemory, cudaDevAttrCanMapHostMemory, dev));
        int hostNativeAtomic = 0;
        cudaCheck(cudaDeviceGetAttribute(&hostNativeAtomic, cudaDevAttrHostNativeAtomicSupported, dev));

        printf("  Async engine count: %d\n", asyncEngineCount);
        printf("  Can map host memory: %s\n", boolStr(canMapHostMemory));
        printf("  Host native atomic supported: %s\n", boolStr(hostNativeAtomic));
        printf("-------------------------------------------------\n\n");
    }

    // Optionally select device 0 (or any) for the process
    int deviceToUse = 0;
    if (deviceCount > 0) {
        printf("Setting current device to %d\n", deviceToUse);
        cudaCheck(cudaSetDevice(deviceToUse));
    }

    return 0;
}
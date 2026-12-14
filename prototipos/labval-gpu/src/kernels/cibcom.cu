// The cibcom computations (Algoritmos.md §1 and §2) in Jacobi. Matrix A (R × R) comes in column
// chunks (CSC, for H = l + H A) or row chunks (CSR, for x = A x + y); one warp per chunk.

// part[p] = Σ a[q] · z[idx[q]] over the entries of chunk p. One warp per chunk (coalesced reads),
// sum reduced in the warp in a fixed order. Launch with blocks of 128 threads (4 chunks per block).
extern "C" __global__ void cib_partial(const unsigned long long* __restrict__ pstart,
                                       const unsigned long long* __restrict__ pend,
                                       const unsigned int* __restrict__ idx, const double* __restrict__ a,
                                       const double* __restrict__ z, double* __restrict__ part,
                                       int nchunks) {
    int p = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
    int lane = threadIdx.x % 32;
    if (p >= nchunks) return;
    double s = 0.0;
    for (unsigned long long q = pstart[p] + lane; q < pend[p]; q += 32) s += z[idx[q]] * a[q];
    for (int off = 16; off > 0; off >>= 1) s += __shfl_down_sync(0xffffffffu, s, off);
    if (lane == 0) part[p] = s;
}

// fresh[i] = base[i] + Σ of the chunks of i, in order
extern "C" __global__ void cib_sum(const unsigned int* __restrict__ cstart, const double* __restrict__ part,
                                   const double* __restrict__ base, double* __restrict__ fresh, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    double s = base[i];
    for (unsigned int p = cstart[i]; p < cstart[i + 1]; p++) s += part[p];
    fresh[i] = s;
}

// bmax[b] = max over block b of the stopping criterion of Algoritmos.md:
//   mode 0 (H, §2): |fresh − old| / max(eps, old);  mode 1 (x, §1): |fresh − old| / max(1, fresh)
extern "C" __global__ void cib_variation(const double* __restrict__ fresh, const double* __restrict__ old,
                                         double* __restrict__ bmax, int n, double eps, int mode) {
    __shared__ double sh[256];
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    double m = 0.0;
    if (i < n) {
        double d = fabs(fresh[i] - old[i]);
        m = mode == 0 ? d / fmax(eps, old[i]) : d / fmax(1.0, fresh[i]);
        // NaN or Inf never count as convergence (fmax would ignore a NaN)
        if (!(m < 1e308) || !(fresh[i] == fresh[i]) || !(fabs(fresh[i]) < 1e308)) m = 1e308;
    }
    sh[threadIdx.x] = m;
    __syncthreads();
    for (int k = blockDim.x / 2; k > 0; k >>= 1) {
        if (threadIdx.x < k) sh[threadIdx.x] = fmax(sh[threadIdx.x], sh[threadIdx.x + k]);
        __syncthreads();
    }
    if (threadIdx.x == 0) bmax[blockIdx.x] = sh[0];
}

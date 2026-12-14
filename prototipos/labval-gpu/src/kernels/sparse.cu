// Kernels of the sparse version (CSC). Each column is split into chunks of at most L entries
// (the final-demand ones are almost full); one warp per chunk, and the chunks of each column are
// reduced in a fixed order.

// jgs: sum of chunk p, with vs[r] on rows r < column and v[r] on the others. One warp per chunk:
// the 32 threads read consecutive entries (coalesced access) and the sum is reduced in the warp, in
// a fixed order (deterministic). Launch with blocks of 128 threads (4 chunks per block).
extern "C" __global__ void csc_partial_jgs(const unsigned int* __restrict__ pcol,
                                           const unsigned long long* __restrict__ pstart,
                                           const unsigned long long* __restrict__ pend,
                                           const unsigned int* __restrict__ rowidx,
                                           const double* __restrict__ F, const double* __restrict__ K,
                                           const double* __restrict__ v, const double* __restrict__ vs,
                                           double* __restrict__ pa, double* __restrict__ pb,
                                           int nchunks, double profitrate) {
    int p = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
    int lane = threadIdx.x % 32;
    if (p >= nchunks) return;
    unsigned int col = pcol[p];
    double a = 0.0, b = 0.0;
    for (unsigned long long q = pstart[p] + lane; q < pend[p]; q += 32) {
        unsigned int r = rowidx[q];
        double f = F[q];
        double vr = r < col ? vs[r] : v[r];
        a += vr * f;
        b += vr * (f + profitrate * K[q]);
    }
    for (int off = 16; off > 0; off >>= 1) {
        a += __shfl_down_sync(0xffffffffu, a, off);
        b += __shfl_down_sync(0xffffffffu, b, off);
    }
    if (lane == 0) {
        pa[p] = a;
        pb[p] = b;
    }
}

// coltotal = lab + imp * v[exports] + sum of the column's chunks (in order); blocksum for totval
extern "C" __global__ void csc_coltotal(const unsigned int* __restrict__ cstart,
                                        const double* __restrict__ pa, const double* __restrict__ pb,
                                        const double* __restrict__ lab, const double* __restrict__ imp,
                                        const double* __restrict__ v, const double* __restrict__ vpp,
                                        double* __restrict__ ct, double* __restrict__ cpp,
                                        double* __restrict__ blocksum, int C, int exports) {
    __shared__ double sh[256];
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    double x = 0.0;
    if (c < C) {
        double a = lab[c] + imp[c] * v[exports];
        double b = lab[c] + imp[c] * vpp[exports];
        for (unsigned int p = cstart[c]; p < cstart[c + 1]; p++) {
            a += pa[p];
            b += pb[p];
        }
        ct[c] = a;
        cpp[c] = b;
        x = a;
    }
    sh[threadIdx.x] = x;
    __syncthreads();
    for (int k = blockDim.x / 2; k > 0; k >>= 1) {
        if (threadIdx.x < k) sh[threadIdx.x] += sh[threadIdx.x + k];
        __syncthreads();
    }
    if (threadIdx.x == 0) blocksum[blockIdx.x] = sh[0];
}

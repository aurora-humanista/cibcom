// Kernels of the dense version. F and K are R × C, row-major (F[r * C + c]); v has length C and
// only positions r < R enter the sums; exports = C - 1.

// For row slice s:
//   pa[s][c] = sum of v[r] * F[r][c]
//   pb[s][c] = sum of v[r] * (F[r][c] + profitrate * K[r][c])
extern "C" __global__ void colsum_partial(const double* __restrict__ F, const double* __restrict__ K,
                                          const double* __restrict__ v, double* __restrict__ pa,
                                          double* __restrict__ pb, int R, int C, int rows_per_slice,
                                          double profitrate) {
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    int s = blockIdx.y;
    if (c >= C) return;
    int r0 = s * rows_per_slice;
    int r1 = min(R, r0 + rows_per_slice);
    double a = 0.0, b = 0.0;
    for (int r = r0; r < r1; r++) {
        size_t i = (size_t)r * C + c;
        double f = F[i];
        double vr = v[r];
        a += vr * f;
        b += vr * (f + profitrate * K[i]);
    }
    pa[(size_t)s * C + c] = a;
    pb[(size_t)s * C + c] = b;
}

// jgs (same end point as his loop): like colsum_partial, but rows r < c (the ones his loop has
// already updated in the same pass, without the scale) use vs[r] = v[r] / scale of the previous pass
extern "C" __global__ void colsum_partial_jgs(const double* __restrict__ F, const double* __restrict__ K,
                                              const double* __restrict__ v, const double* __restrict__ vs,
                                              double* __restrict__ pa, double* __restrict__ pb,
                                              int R, int C, int rows_per_slice, double profitrate) {
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    int s = blockIdx.y;
    if (c >= C) return;
    int r0 = s * rows_per_slice;
    int r1 = min(R, r0 + rows_per_slice);
    double a = 0.0, b = 0.0;
    for (int r = r0; r < r1; r++) {
        size_t i = (size_t)r * C + c;
        double f = F[i];
        double vr = r < c ? vs[r] : v[r];
        a += vr * f;
        b += vr * (f + profitrate * K[i]);
    }
    pa[(size_t)s * C + c] = a;
    pb[(size_t)s * C + c] = b;
}

// tot[0] = totval = sum of blocksum, in a single thread and in block order (computed once per pass;
// before, every thread of rescale summed all the blocks, which cost C × C/256 reads)
extern "C" __global__ void total_sum(const double* __restrict__ blocksum, int nblocks, double* __restrict__ tot) {
    if (blockIdx.x != 0 || threadIdx.x != 0) return;
    double s = 0.0;
    for (int b = 0; b < nblocks; b++) s += blocksum[b];
    tot[0] = s;
}

// vs = v / s, with s = totprice / totval of the previous pass (tot still holds it); 1 on the first
extern "C" __global__ void scale_vs(const double* __restrict__ v, double* __restrict__ vs,
                                    const double* __restrict__ tot, double totprice, int C, int first) {
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    if (c >= C) return;
    double s = first ? 1.0 : totprice / tot[0];
    vs[c] = v[c] / s;
}

// bmax[b] = max, in block b, of |ct − prev| / |ct|; and prev ← ct
extern "C" __global__ void variation(const double* __restrict__ ct, double* __restrict__ prev,
                                     double* __restrict__ bmax, int C) {
    __shared__ double sh[256];
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    double m = 0.0;
    if (c < C) {
        double x = ct[c];
        m = fabs(x - prev[c]) / fabs(x);
        // NaN or Inf never count as convergence (fmax would ignore a NaN)
        if (!(m < 1e308)) m = 1e308;
        prev[c] = x;
    }
    sh[threadIdx.x] = m;
    __syncthreads();
    for (int k = blockDim.x / 2; k > 0; k >>= 1) {
        if (threadIdx.x < k) sh[threadIdx.x] = fmax(sh[threadIdx.x], sh[threadIdx.x + k]);
        __syncthreads();
    }
    if (threadIdx.x == 0) bmax[blockIdx.x] = sh[0];
}

// coltotal = lab + imp * v[exports] + sum of the partials (likewise colppt with vpp[exports]);
// blocksum[b] = sum of the coltotal of block b (for totval)
extern "C" __global__ void coltotal(const double* __restrict__ pa, const double* __restrict__ pb,
                                    const double* __restrict__ lab, const double* __restrict__ imp,
                                    const double* __restrict__ v, const double* __restrict__ vpp,
                                    double* __restrict__ ct, double* __restrict__ cpp,
                                    double* __restrict__ blocksum, int C, int slices, int exports) {
    __shared__ double sh[256];
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    double x = 0.0;
    if (c < C) {
        double a = lab[c] + imp[c] * v[exports];
        double b = lab[c] + imp[c] * vpp[exports];
        for (int s = 0; s < slices; s++) {
            a += pa[(size_t)s * C + c];
            b += pb[(size_t)s * C + c];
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

// pricetoval[c] = coltotal[c] / (out[c] + epsilon), times totprice / totval when normalizing;
// pricetopriceofproduction[c] = colppt[c] / (out[c] + epsilon), never normalized
extern "C" __global__ void rescale(const double* __restrict__ ct, const double* __restrict__ cpp,
                                   const double* __restrict__ out, const double* __restrict__ tot,
                                   double* __restrict__ v, double* __restrict__ vpp, int C,
                                   double totprice, double epsilon, int normalise) {
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    if (c >= C) return;
    double d = out[c] + epsilon;
    double pv = ct[c] / d;
    if (normalise) pv *= (totprice / tot[0]);
    v[c] = pv;
    vpp[c] = cpp[c] / d;
}

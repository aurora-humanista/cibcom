// Block Gauss–Seidel: the same steps as the LabVal loop, pass by pass.
// In a pass, with v (the pricetoval of the previous pass, already normalized):
//   acc_j starts as lab_j + imp_j * v[exports] + Σ_{i<R} v_i F_ij (kernels in dense.cu);
//   the row blocks B = [kb, kend) are solved in order: inside the block, column by column,
//   ct_j = acc_j, new_j = ct_j / (out_j + ε), δ_j = new_j − v_j, and δ_j F_jj' goes to the columns
//   j' > j of the block; then the block's δ goes, in parallel, to every column j' ≥ kend.
// At the end acc = ct of every column, exactly the sum of his loop with rows i < j new and rows
// i ≥ j from the previous pass, only summed in a different order.

#define B_GS 64

// A single block of B_GS threads: thread t handles column kb + t.
extern "C" __global__ void gs_block_solve(const double* __restrict__ F, const double* __restrict__ K,
                                          const double* __restrict__ out, double* __restrict__ acc,
                                          double* __restrict__ accpp, const double* __restrict__ v,
                                          double* __restrict__ delta, int kb, int kend, int C,
                                          double profitrate, double epsilon) {
    __shared__ double sd;
    int jp = kb + threadIdx.x;
    bool active = jp < kend;
    double a = active ? acc[jp] : 0.0;
    double b = active ? accpp[jp] : 0.0;
    for (int j = kb; j < kend; j++) {
        if (jp == j) {
            double fresh = a / (out[j] + epsilon);
            double d = fresh - v[j];
            sd = d;
            delta[j] = d;
            acc[j] = a;
            accpp[j] = b;
        }
        __syncthreads();
        if (active && jp > j) {
            double d = sd;
            size_t i = (size_t)j * C + jp;
            double f = F[i];
            a += d * f;
            b += d * (f + profitrate * K[i]);
        }
        __syncthreads();
    }
}

// Contribution of the δ of block [kb, kend) to every column j' ≥ kend (up to C − 1).
extern "C" __global__ void gs_block_update(const double* __restrict__ F, const double* __restrict__ K,
                                           const double* __restrict__ delta, double* __restrict__ acc,
                                           double* __restrict__ accpp, int kb, int kend, int C,
                                           double profitrate) {
    int jp = kend + blockIdx.x * blockDim.x + threadIdx.x;
    if (jp >= C) return;
    double a = 0.0, b = 0.0;
    for (int i = kb; i < kend; i++) {
        double d = delta[i];
        size_t q = (size_t)i * C + jp;
        double f = F[q];
        a += d * f;
        b += d * (f + profitrate * K[q]);
    }
    acc[jp] += a;
    accpp[jp] += b;
}

// blocksum[b] = sum of ct over block b of 256 columns (for the totval at the end of the pass)
extern "C" __global__ void sum_per_block(const double* __restrict__ ct, double* __restrict__ blocksum, int C) {
    __shared__ double sh[256];
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    sh[threadIdx.x] = c < C ? ct[c] : 0.0;
    __syncthreads();
    for (int k = blockDim.x / 2; k > 0; k >>= 1) {
        if (threadIdx.x < k) sh[threadIdx.x] += sh[threadIdx.x + k];
        __syncthreads();
    }
    if (threadIdx.x == 0) blocksum[blockIdx.x] = sh[0];
}

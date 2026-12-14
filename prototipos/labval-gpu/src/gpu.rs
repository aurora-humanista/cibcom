//! CUDA context, kernel compilation with NVRTC and memory check.

use cudarc::driver::{CudaContext, CudaModule, CudaStream};
use cudarc::nvrtc::{compile_ptx_with_opts, CompileOptions};
use std::sync::Arc;
use std::time::Instant;

pub type Res<T> = Result<T, Box<dyn std::error::Error>>;

/// The economy does not fit in the free GPU memory.
#[derive(Debug)]
pub struct DoesNotFit {
    pub needs: usize,
    pub free: usize,
}

impl std::fmt::Display for DoesNotFit {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(
            f,
            "does_not_fit_gpu needs_gb={:.2} free_gb={:.2}",
            self.needs as f64 / 1e9,
            self.free as f64 / 1e9
        )
    }
}

impl std::error::Error for DoesNotFit {}

pub struct Gpu {
    pub ctx: Arc<CudaContext>,
    pub stream: Arc<CudaStream>,
    pub context_ms: f64,
}

pub fn ms(t: Instant) -> f64 {
    t.elapsed().as_secs_f64() * 1e3
}

impl Gpu {
    pub fn new() -> Res<Gpu> {
        let t = Instant::now();
        let ctx = CudaContext::new(0)?;
        let stream = ctx.default_stream();
        Ok(Gpu { ctx, stream, context_ms: ms(t) })
    }

    /// Compiles CUDA C for the RTX 3080 (sm_86), without FMA, as in the throwaway test.
    pub fn compile(&self, source: &str) -> Res<(Arc<CudaModule>, f64)> {
        let t = Instant::now();
        let opts = CompileOptions { arch: Some("sm_86"), fmad: Some(false), ..Default::default() };
        let ptx = compile_ptx_with_opts(source, opts)?;
        let m = self.ctx.load_module(ptx)?;
        Ok((m, ms(t)))
    }

    pub fn free_bytes(&self) -> Res<usize> {
        self.ctx.bind_to_thread()?;
        let (free, _total) = cudarc::driver::result::mem_get_info()?;
        Ok(free)
    }

    /// DoesNotFit error if `bytes` (plus 5% headroom) do not fit in the free memory.
    pub fn check_memory(&self, bytes: usize) -> Res<()> {
        let free = self.free_bytes()?;
        if bytes + bytes / 20 > free {
            return Err(Box::new(DoesNotFit { needs: bytes, free }));
        }
        Ok(())
    }
}

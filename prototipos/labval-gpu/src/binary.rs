//! `economy.bin`: the format read by the Java side and the Rust side (see README.md, Formats).

use crate::economy::Economy;
use std::fs::File;
use std::io::{self, BufReader, BufWriter, Read, Write};
use std::path::Path;

#[cfg(not(target_endian = "little"))]
compile_error!("economy.bin is little-endian and this code copies memory directly");

const MAGIC: &[u8; 4] = b"LVB1";
const VERSION: u32 = 1;

/// Byte view of a slice of numbers (little-endian machine, no padding).
fn bytes<T: Copy>(v: &[T]) -> &[u8] {
    unsafe { std::slice::from_raw_parts(v.as_ptr() as *const u8, std::mem::size_of_val(v)) }
}

fn read_vec<T: Copy + Default, R: Read>(r: &mut R, n: usize) -> io::Result<Vec<T>> {
    let mut v = vec![T::default(); n];
    let b = unsafe {
        std::slice::from_raw_parts_mut(v.as_mut_ptr() as *mut u8, n * std::mem::size_of::<T>())
    };
    r.read_exact(b)?;
    Ok(v)
}

fn read_u32<R: Read>(r: &mut R) -> io::Result<u32> {
    Ok(read_vec::<u32, R>(r, 1)?[0])
}
fn read_u64<R: Read>(r: &mut R) -> io::Result<u64> {
    Ok(read_vec::<u64, R>(r, 1)?[0])
}
fn read_f64<R: Read>(r: &mut R) -> io::Result<f64> {
    Ok(read_vec::<f64, R>(r, 1)?[0])
}

pub fn write(eco: &Economy, path: &Path) -> io::Result<()> {
    let mut w = BufWriter::with_capacity(1 << 22, File::create(path)?);
    w.write_all(MAGIC)?;
    w.write_all(&VERSION.to_le_bytes())?;
    w.write_all(&(eco.r as u32).to_le_bytes())?;
    w.write_all(&(eco.c as u32).to_le_bytes())?;
    w.write_all(&(eco.nnz() as u64).to_le_bytes())?;
    for x in [eco.profitrate, eco.epsilon, eco.e] {
        w.write_all(&x.to_le_bytes())?;
    }
    for v in [&eco.lab, &eco.imp, &eco.out, &eco.y] {
        w.write_all(bytes(v))?;
    }
    w.write_all(bytes(&eco.colptr))?;
    w.write_all(bytes(&eco.rowidx))?;
    w.write_all(bytes(&eco.f))?;
    w.write_all(bytes(&eco.k))?;
    w.flush()
}

/// Only the size, read from the header (to check memory before loading the rest).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Header {
    pub r: usize,
    pub c: usize,
    pub nnz: usize,
}

fn check_magic<R: Read>(r: &mut R) -> io::Result<()> {
    let mut m = [0u8; 4];
    r.read_exact(&mut m)?;
    let version = read_u32(r)?;
    if &m != MAGIC || version != VERSION {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "not an economy.bin (LVB1 v1)"));
    }
    Ok(())
}

pub fn read_header(path: &Path) -> io::Result<Header> {
    let mut r = BufReader::new(File::open(path)?);
    check_magic(&mut r)?;
    let rr = read_u32(&mut r)? as usize;
    let c = read_u32(&mut r)? as usize;
    let nnz = read_u64(&mut r)? as usize;
    Ok(Header { r: rr, c, nnz })
}

pub fn read(path: &Path) -> io::Result<Economy> {
    read_parts(path, true)
}

/// Like `read`, without the capital matrix K (the last block of the file, 8 bytes per entry), for
/// the modes that do not use it (cibcom); `k` comes back empty.
pub fn read_without_k(path: &Path) -> io::Result<Economy> {
    read_parts(path, false)
}

/// Size of a complete economy.bin with this header.
fn file_size(r: usize, c: usize, nnz: usize) -> u64 {
    (4 + 4 + 4 + 4 + 8 + 3 * 8 + 8 * (3 * c + r) + 8 * (c + 1) + (4 + 8 + 8) * nnz) as u64
}

fn read_parts(path: &Path, with_k: bool) -> io::Result<Economy> {
    let file = File::open(path)?;
    let len = file.metadata()?.len();
    let mut r = BufReader::with_capacity(1 << 22, file);
    check_magic(&mut r)?;
    let rr = read_u32(&mut r)? as usize;
    let c = read_u32(&mut r)? as usize;
    let nnz = read_u64(&mut r)? as usize;
    // the size is checked up front because without K the end of the file is never read
    if len != file_size(rr, c, nnz) {
        let msg = format!("economy.bin has {len} bytes, expected {} for R={rr} C={c} nnz={nnz}", file_size(rr, c, nnz));
        return Err(io::Error::new(io::ErrorKind::InvalidData, msg));
    }
    let (profitrate, epsilon, e) = (read_f64(&mut r)?, read_f64(&mut r)?, read_f64(&mut r)?);
    let lab = read_vec(&mut r, c)?;
    let imp = read_vec(&mut r, c)?;
    let out = read_vec(&mut r, c)?;
    let y = read_vec(&mut r, rr)?;
    let colptr = read_vec(&mut r, c + 1)?;
    let rowidx = read_vec(&mut r, nnz)?;
    let f = read_vec(&mut r, nnz)?;
    let k = if with_k { read_vec(&mut r, nnz)? } else { Vec::new() };
    Ok(Economy { r: rr, c, profitrate, epsilon, e, lab, imp, out, y, colptr, rowidx, f, k })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::economy::{generate, Density};

    fn tmp(name: &str) -> std::path::PathBuf {
        let d = std::env::temp_dir().join(format!("labval-tests-{}", std::process::id()));
        std::fs::create_dir_all(&d).unwrap();
        d.join(name)
    }

    #[test]
    fn same_seed_same_bytes() {
        let (a, b) = (tmp("a.bin"), tmp("b.bin"));
        write(&generate(512, Density::Dense, 7).eco, &a).unwrap();
        write(&generate(512, Density::Dense, 7).eco, &b).unwrap();
        assert!(std::fs::read(&a).unwrap() == std::fs::read(&b).unwrap());
    }

    #[test]
    fn read_without_k_is_read_minus_k() {
        let eco = generate(300, Density::Sparse, 5).eco;
        let p = tmp("without_k.bin");
        write(&eco, &p).unwrap();
        let mut got = read_without_k(&p).unwrap();
        assert!(got.k.is_empty());
        got.k = eco.k.clone();
        assert!(got == eco);
    }

    #[test]
    fn read_without_k_rejects_a_truncated_file() {
        let eco = generate(300, Density::Sparse, 5).eco;
        let p = tmp("truncated.bin");
        write(&eco, &p).unwrap();
        let b = std::fs::read(&p).unwrap();
        std::fs::write(&p, &b[..b.len() - 8]).unwrap();
        assert!(read_without_k(&p).is_err());
        assert!(read(&p).is_err());
    }

    #[test]
    fn binary_round_trip() {
        for d in [Density::Dense, Density::Sparse] {
            let eco = generate(300, d, 5).eco;
            let p = tmp("round_trip.bin");
            write(&eco, &p).unwrap();
            assert!(read(&p).unwrap() == eco);
        }
    }

    #[test]
    fn header() {
        let p = tmp("header.bin");
        write(&generate(64, Density::Dense, 1).eco, &p).unwrap();
        let b = std::fs::read(&p).unwrap();
        assert_eq!(&b[0..4], b"LVB1");
        assert_eq!(u32::from_le_bytes(b[4..8].try_into().unwrap()), 1);
        assert_eq!(u32::from_le_bytes(b[8..12].try_into().unwrap()), 63);
        assert_eq!(u32::from_le_bytes(b[12..16].try_into().unwrap()), 71);
        assert_eq!(read_header(&p).unwrap(), Header { r: 63, c: 71, nnz: 63 * 71 });
    }
}

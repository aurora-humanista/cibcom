"""Where each input comes from, the file name it gets in data/, and the checks on a download."""
import io
import json
import os
import zipfile
from pathlib import Path

TRU_MEMBER = "nivel68_2010_2015_ods/68_tab2_2015.ods"

SOURCES = {
    "mip": (
        "mip2015_67.ods",
        "https://ftp.ibge.gov.br/Contas_Nacionais/Matriz_de_Insumo_Produto/2015/"
        "Matriz_de_Insumo_Produto_2015_Nivel_67.ods",
    ),
    "tru": (
        "tru68_2015.ods",
        "https://ftp.ibge.gov.br/Contas_Nacionais/Sistema_de_Contas_Nacionais/2015/tabelas_ods/"
        "tabelas_de_recursos_e_usos/nivel_68_2010_2015_ods.zip",
    ),
    "population": (
        "sidra_population_2015.json",
        "https://apisidra.ibge.gov.br/values/t/6579/n1/all/p/2015",
    ),
    "employed": (
        "sidra_employed_2015.json",
        "https://apisidra.ibge.gov.br/values/t/4093/n1/all/v/4090/p/201501,201502,201503,201504/c2/6794",
    ),
}

DATA_FILES = {key: name for key, (name, _url) in SOURCES.items()}
SIDRA_VALUES = {"population": 1, "employed": 4}  # the 2015 estimate; the four quarters of 2015


def validate_payload(key: str, payload: bytes) -> None:
    """Raises ValueError unless `payload` looks like the input `key` (a spreadsheet for the MIP and
    the TRU, a SIDRA table with one value for the population and four quarters for the employed), so an
    error page or a truncated download is never saved as data."""
    if key in ("mip", "tru"):
        try:
            with zipfile.ZipFile(io.BytesIO(payload)) as z:
                z.getinfo("content.xml")
        except (zipfile.BadZipFile, KeyError) as e:
            raise ValueError(f"{key}: not an ODS spreadsheet ({e})") from e
        return
    try:
        data = json.loads(payload)
        values = [float(r["V"]) for r in data[1:]]
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{key}: not a SIDRA table ({e})") from e
    expected = SIDRA_VALUES[key]
    if len(values) != expected:
        raise ValueError(f"{key}: SIDRA table with {len(values)} values, expected {expected}")


def write_atomic(target: Path, payload: bytes) -> None:
    """Writes to a temporary file next to `target`, then renames it, so an interrupted run never
    leaves a partial file that a later run would take as already downloaded."""
    tmp = target.with_name(target.name + ".part")
    tmp.write_bytes(payload)
    os.replace(tmp, target)

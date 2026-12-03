import csv
from src.core.dynamic_array import DynamicArray


class PostalRecord:
    """Registro postal normalizado."""

    def __init__(
        self,
        cp="",
        asentamiento="",
        tipo_asentamiento="",
        municipio="",
        estado="",
        ciudad="",
        zona="",
    ):
        self.cp = _clean_cp(cp)
        self.asentamiento = _clean_text(asentamiento)
        self.tipo_asentamiento = _clean_text(tipo_asentamiento)
        self.municipio = _clean_text(municipio)
        self.estado = _clean_text(estado)
        self.ciudad = _clean_text(ciudad)
        self.zona = _clean_text(zona)

    def __repr__(self):
        return (
            f"PostalRecord(cp={self.cp!r}, asentamiento={self.asentamiento!r}, "
            f"municipio={self.municipio!r}, estado={self.estado!r})"
        )


def _clean_text(val):
    if val is None:
        return ""
    return " ".join(str(val).strip().split())


def _clean_cp(cp_raw):
    if cp_raw is None:
        return ""
    digits = "".join(ch for ch in str(cp_raw).strip() if ch.isdigit())
    if not digits:
        return ""
    return digits.zfill(5) if len(digits) <= 5 else digits


def _pick_field(row_values, idx):
    if idx is not None and 0 <= idx < len(row_values):
        return row_values[idx]
    return ""


def load_postal_csv(filepath, encoding="latin-1", delimiter=None):
    """Carga un CSV/TXT de Correos de México en un DynamicArray de PostalRecord."""
    records = DynamicArray()
    if not filepath:
        return records

    with open(filepath, mode="r", encoding=encoding, newline="") as f:
        sample = f.read(4096)
        f.seek(0)

        if not sample:
            return records

        if delimiter is None:
            if "|" in sample:
                delimiter = "|"
            elif "\t" in sample:
                delimiter = "\t"
            else:
                delimiter = ","

        reader = csv.reader(f, delimiter=delimiter)

        header = None
        for row in reader:
            if not row:
                continue
            normalized_cells = [c.strip().lower().lstrip("\ufeff") for c in row]
            if (
                "d_codigo" in normalized_cells
                or "cp" in normalized_cells
                or "codigo_postal" in normalized_cells
            ):
                header = normalized_cells
                break

        if header is None:
            return records

        idx_cp = None
        idx_asent = None
        idx_tipo_asent = None
        idx_mun = None
        idx_edo = None
        idx_cd = None
        idx_zona = None

        for i, name in enumerate(header):
            if name in ("d_codigo", "cp", "codigo_postal", "c_p"):
                idx_cp = i
            elif name in ("d_asenta", "asentamiento", "colonia"):
                idx_asent = i
            elif name in ("d_tipo_asenta", "tipo_asentamiento"):
                idx_tipo_asent = i
            elif name in ("d_mnpio", "municipio"):
                idx_mun = i
            elif name in ("d_estado", "estado"):
                idx_edo = i
            elif name in ("d_ciudad", "ciudad"):
                idx_cd = i
            elif name in ("d_zona", "zona"):
                idx_zona = i

        for row in reader:
            if not row or len(row) < 2:
                continue
            cp_val = _clean_cp(_pick_field(row, idx_cp))
            asent_val = _clean_text(_pick_field(row, idx_asent))
            if not cp_val and not asent_val:
                continue

            rec = PostalRecord(
                cp=cp_val,
                asentamiento=asent_val,
                tipo_asentamiento=_pick_field(row, idx_tipo_asent),
                municipio=_pick_field(row, idx_mun),
                estado=_pick_field(row, idx_edo),
                ciudad=_pick_field(row, idx_cd),
                zona=_pick_field(row, idx_zona),
            )
            records.append(rec)

    return records
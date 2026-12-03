from src.core.dynamic_array import DynamicArray


class PostalRecord:
    def __init__(self, cp, asentamiento, tipo_asentamiento="", municipio="", estado=""):
        self.cp = str(cp).strip() if cp is not None else ""
        self.asentamiento = " ".join(str(asentamiento).split()) if asentamiento is not None else ""
        self.tipo_asentamiento = " ".join(str(tipo_asentamiento).split()) if tipo_asentamiento is not None else ""
        self.municipio = " ".join(str(municipio).split()) if municipio is not None else ""
        self.estado = " ".join(str(estado).split()) if estado is not None else ""

    def __repr__(self):
        return (
            f"PostalRecord(cp={self.cp!r}, asentamiento={self.asentamiento!r}, "
            f"municipio={self.municipio!r}, estado={self.estado!r})"
        )


def _read_text_with_fallback(file_path):
    encodings = ("utf-8-sig", "utf-8", "cp1252", "latin-1")
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc, errors="strict") as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    with open(file_path, "r", encoding="latin-1", errors="replace") as f:
        return f.read()


def _detect_delimiter(sample_line):
    candidates = ("|", "\t", ";", ",")
    best_delim = "|"
    best_count = 0
    for delim in candidates:
        count = len(sample_line.split(delim)) - 1
        if count > best_count:
            best_count = count
            best_delim = delim
    return best_delim


def _clean_cp(raw_cp):
    if raw_cp is None:
        return ""
    text = str(raw_cp).strip()
    digits = "".join(ch for ch in text if ch.isdigit())
    if 1 <= len(digits) <= 5 and text.replace("0", "").isdigit() is False and len(digits) == 5:
        return digits
    if digits:
        return digits.zfill(5) if len(digits) < 5 else digits[:5]
    return ""


def load_records(file_path):
    """Carga registros postales desde TXT, CSV o TSV tolerando variaciones de formato."""
    records = DynamicArray()
    raw_text = _read_text_with_fallback(file_path)
    lines = [line.strip("\r\n") for line in raw_text.splitlines() if line.strip()]
    if not lines:
        return records

    sample_line = ""
    sample_line_idx = 0
    for idx, line in enumerate(lines):
        if not line.lstrip().startswith("#"):
            sample_line = line
            sample_line_idx = idx
            break
    if not sample_line:
        return records

    delim = _detect_delimiter(sample_line)
    first_parts = [p.strip().strip('"').strip("'").lower() for p in sample_line.split(delim)]

    header_aliases = {
        "cp", "codigo", "codigo_postal", "c_postal", "d_codigo", "zip",
        "asentamiento", "colonia", "d_asenta", "nombre",
        "tipo", "tipo_asentamiento", "d_tipo_asenta",
        "municipio", "muni", "d_mnpio", "alcaldia",
        "estado", "edo", "d_estado",
    }
    has_header = any(col in header_aliases for col in first_parts)

    idx_cp = 0
    idx_asent = 1
    idx_tipo = 2
    idx_muni = 3
    idx_edo = 4

    if has_header:
        for i, col in enumerate(first_parts):
            if col in {"cp", "codigo", "codigo_postal", "c_postal", "d_codigo", "zip"}:
                idx_cp = i
            elif col in {"asentamiento", "colonia", "d_asenta", "nombre"}:
                idx_asent = i
            elif col in {"tipo", "tipo_asentamiento", "d_tipo_asenta"}:
                idx_tipo = i
            elif col in {"municipio", "muni", "d_mnpio", "alcaldia"}:
                idx_muni = i
            elif col in {"estado", "edo", "d_estado"}:
                idx_edo = i

    start_idx = sample_line_idx + 1 if has_header else sample_line_idx

    for line_idx in range(start_idx, len(lines)):
        line = lines[line_idx]
        if not line or line.lstrip().startswith("#"):
            continue

        parts = [p.strip().strip('"').strip("'") for p in line.split(delim)]
        if len(parts) == 1 and delim != ",":
            for alt in (",", ";", "\t", "|"):
                if alt != delim and alt in line:
                    parts = [p.strip().strip('"').strip("'") for p in line.split(alt)]
                    break

        cp_val = _clean_cp(parts[idx_cp]) if idx_cp < len(parts) else ""
        asent_val = parts[idx_asent] if idx_asent < len(parts) else ""
        tipo_val = parts[idx_tipo] if idx_tipo < len(parts) and len(parts) >= 5 else ""
        muni_val = parts[idx_muni] if idx_muni < len(parts) and len(parts) >= 4 else ""
        edo_val = parts[idx_edo] if idx_edo < len(parts) and len(parts) >= 5 else ""

        if not has_header and len(parts) == 4:
            cp_val = _clean_cp(parts[0])
            asent_val = parts[1]
            muni_val = parts[2]
            edo_val = parts[3]
            tipo_val = ""
        elif not has_header and len(parts) == 3:
            cp_val = _clean_cp(parts[0])
            asent_val = parts[1]
            muni_val = parts[2]
            edo_val = ""
            tipo_val = ""

        if not cp_val and not asent_val and not muni_val:
            continue

        records.append(
            PostalRecord(
                cp=cp_val,
                asentamiento=asent_val,
                tipo_asentamiento=tipo_val,
                municipio=muni_val,
                estado=edo_val,
            )
        )

    return records


def load_postal_csv(file_path):
    """Alias compatible con main.py para cargar archivos postales."""
    return load_records(file_path)
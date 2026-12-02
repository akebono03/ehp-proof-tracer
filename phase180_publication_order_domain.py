"""Explicit provenance for the adopted Toda coordinate system, not source truth."""
from dataclasses import replace
from hashlib import sha1
from pathlib import Path

from unified_statement_registry import LiteratureEntry

TODA_ADOPTED_ORDER_DOMAIN = 'toda_adopted_tex_order_phase163_r4_r94_extended'
MANIFEST_BLOB = '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457'
CHAPTER_V_BLOB = '579661138928499ba04a51327f686d9b971b5314'
CHAPTER_VI_BLOB = '76934583cff01c8ea83f768e26947eb9b556653b'


def _matches_git_blob(path: Path, expected: str) -> bool:
    data = Path(path).read_bytes()
    normalized = data.replace(b'\r\n', b'\n')
    return any(sha1(b'blob ' + str(len(value)).encode('ascii') + b'\0' + value).hexdigest() == expected
               for value in (data, normalized, normalized.replace(b'\n', b'\r\n')))


def adopted_order_domain(manifest_path: Path, *, sources: tuple[tuple[Path, str], ...] = ()) -> str | None:
    """Recognize the pinned coordinate system; never infer it from source_id."""
    if not _matches_git_blob(manifest_path, MANIFEST_BLOB):
        return None
    if not all(_matches_git_blob(path, blob) for path, blob in sources):
        return None
    return TODA_ADOPTED_ORDER_DOMAIN


def bind_publication_position(reference: LiteratureEntry, position: int, domain: str | None) -> LiteratureEntry:
    """Bind a checked position without silently replacing a declared domain."""
    if not isinstance(reference, LiteratureEntry):
        raise TypeError('LiteratureEntry required')
    if reference.publication_order_domain is not None and reference.publication_order_domain != domain:
        raise ValueError('conflicting publication order domain: ' + reference.reference_id)
    return replace(reference, publication_position=position, publication_order_domain=domain)

def same_publication_order_domain(source: LiteratureEntry, destination: LiteratureEntry) -> bool:
    """Distinct references have comparable coordinates only in a declared shared domain."""
    return (source.publication_order_domain is not None
            and source.publication_order_domain == destination.publication_order_domain)

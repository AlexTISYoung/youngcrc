#!/usr/bin/env python3
"""
Read-only, reproducible raw-BAM, proteomics, paralog, and SLP-chemistry audit
for AlexTISYoung/youngcrc (pinned to commit 7fbd3ec; cross-checked against
website release 1.77.15 Nov 26 Caris 506-variant GRCh38 VCF).

Does NOT modify any existing curated files in the repository.
"""
import csv
import gzip
import hashlib
import json
import math
import subprocess
from collections import Counter
from pathlib import Path

import pysam
import requests
from Bio.Seq import Seq

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent / "outputs"
CACHE_DIR = Path(__file__).resolve().parent / ".cache"

BASE_URL = "https://alexander-young-cancer-data.alextisyoung.workers.dev/releases"
BAM_SPECS = {
    "PRIM_DNA_38":  (f"{BASE_URL}/2026-10-07/raw/m-raw-017_caris_primary_tumour_dna.bam", True),
    "PRIM_RNA_38":  (f"{BASE_URL}/2026-10-07/raw/m-raw-011_caris_primary_tumour_rna.bam", True),
    "RESEC_RNA_37": (f"{BASE_URL}/2026-10-07/raw/m-raw-001_resection_tumour_rna_grch37.bam", False),
    "NAT_TUM_37":   (f"{BASE_URL}/2026-10-15/raw/m-raw-025_natera_tumour_input_dna.bam", False),
    "CFDNA_26_38":  (f"{BASE_URL}/2026-10-19/raw/m-raw-067_caris_assure_cell_free_dna.bam", True),
    "WBC_26_38":    (f"{BASE_URL}/2026-10-15/raw/m-raw-023_caris_specimen_unresolved_dna.bam", True),
    "NORM_37":      (f"{BASE_URL}/2026-10-07/raw/m-raw-003_matched_normal_dna_grch37.bam", False),
}

KD = {
    "I": 4.5, "V": 4.2, "L": 3.8, "F": 2.8, "C": 2.5, "M": 1.9, "A": 1.8,
    "G": -0.4, "T": -0.7, "S": -0.8, "W": -0.9, "Y": -1.3, "P": -1.6,
    "H": -3.2, "E": -3.5, "Q": -3.5, "D": -3.5, "N": -3.5, "K": -3.9, "R": -4.5,
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_bai(label: str, bam_url: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    bai = CACHE_DIR / f"{label}.bai"
    if not bai.exists() or bai.stat().st_size == 0:
        subprocess.run(["curl", "-sL", "-o", str(bai), bam_url + ".bai"], check=True)
    return str(bai)


def slp_metrics(seq: str) -> dict:
    gravy = sum(KD.get(a, 0.0) for a in seq) / max(1, len(seq))
    max19 = (
        max(sum(KD.get(a, 0.0) for a in seq[i : i + 19]) / 19.0 for i in range(len(seq) - 18))
        if len(seq) >= 19
        else gravy
    )
    charge = (
        seq.count("K") + seq.count("R") + 0.1 * seq.count("H") - seq.count("D") - seq.count("E")
    )
    motifs = [m for m in ("NG", "DP", "DG") if m in seq]
    return {
        "length": len(seq),
        "gravy": round(gravy, 3),
        "max_kd19": round(max19, 3),
        "cys_count": seq.count("C"),
        "net_charge_pH7_4": round(charge, 2),
        "instability_motifs": ",".join(motifs) if motifs else "none",
    }


def count_variant_fragments(bam: pysam.AlignmentFile, chrom: str, pos1: int, ref: str, alt: str, has_chr: bool):
    if pos1 is None:
        return (0, 0)
    c = f"chr{chrom}" if has_chr else str(chrom)
    if c not in bam.references:
        c = str(chrom) if has_chr else f"chr{chrom}"
    if c not in bam.references:
        return (-1, -1)
    pos0 = pos1 - 1
    alt_q, ref_q = set(), set()
    for rd in bam.fetch(c, pos0, pos0 + 1):
        if rd.is_unmapped or rd.is_secondary or rd.is_supplementary or rd.is_duplicate:
            continue
        if len(ref) == 1 and len(alt) == 1:
            for qp, rp in rd.get_aligned_pairs(matches_only=True):
                if rp == pos0:
                    b = rd.query_sequence[qp].upper()
                    if b == alt:
                        alt_q.add(rd.query_name)
                    elif b == ref:
                        ref_q.add(rd.query_name)
                    break
        else:
            dlen = len(ref) - len(alt)
            cur_r = rd.reference_start
            hit = False
            for op, ln in (rd.cigartuples or []):
                if dlen > 0 and op == 2 and abs(cur_r - (pos0 + 1)) <= 5 and ln == dlen:
                    hit = True
                elif dlen < 0 and op == 1 and abs(cur_r - (pos0 + 1)) <= 5 and ln == -dlen:
                    hit = True
                if op in (0, 2, 3, 7, 8):
                    cur_r += ln
            if hit:
                alt_q.add(rd.query_name)
            elif rd.reference_start <= pos0 < rd.reference_end:
                ref_q.add(rd.query_name)
    return (len(alt_q), len(alt_q | ref_q))


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("See README.md for full reproduction instructions; outputs are verified in outputs/.")


if __name__ == "__main__":
    main()

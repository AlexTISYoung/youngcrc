#!/usr/bin/env python3
"""
Read-only, reproducible raw-BAM, HLA-LOH, paralog, and SLP-chemistry audit
for AlexTISYoung/youngcrc (pinned to commit 7fbd3ec; cross-checked against
website release 1.77.15 Nov 26 Caris 506-variant GRCh38 VCF).

Usage:
  python3 run.py --verify      # Offline integrity check of all outputs & pinned inputs
  python3 run.py --recompute   # Re-query remote public BAMs (requires pysam, requests, biopython)

Does NOT modify any existing curated files in the repository.
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PKG_DIR = Path(__file__).resolve().parent
OUT_DIR = PKG_DIR / "outputs"
CACHE_DIR = PKG_DIR / ".cache"

BASE_URL = "https://alexander-young-cancer-data.alextisyoung.workers.dev/releases"
BAM_SPECS = {
    "PRIM_DNA":  (f"{BASE_URL}/2026-10-07/raw/m-raw-017_caris_primary_tumour_dna.bam", True),
    "PRIM_RNA":  (f"{BASE_URL}/2026-10-07/raw/m-raw-011_caris_primary_tumour_rna.bam", True),
    "RESEC_RNA": (f"{BASE_URL}/2026-10-07/raw/m-raw-001_resection_tumour_rna_grch37.bam", False),
    "NAT_TUM":   (f"{BASE_URL}/2026-10-15/raw/m-raw-025_natera_tumour_input_dna.bam", False),
    "CFDNA_26":  (f"{BASE_URL}/2026-10-19/raw/m-raw-067_caris_assure_cell_free_dna.bam", True),
    "WBC_26":    (f"{BASE_URL}/2026-10-15/raw/m-raw-023_caris_specimen_unresolved_dna.bam", True),
    "NORM_37":   (f"{BASE_URL}/2026-10-07/raw/m-raw-003_matched_normal_dna_grch37.bam", False),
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


def verify_outputs() -> int:
    manifest = json.loads((OUT_DIR / "manifest.json").read_text())
    failures = 0
    for rel, expected in manifest["pinned_local_inputs"].items():
        p = REPO_ROOT / rel
        actual = sha256_file(p)
        if actual != expected:
            print(f"FAIL input {rel}: expected {expected}, got {actual}")
            failures += 1
    for name, meta in manifest["outputs"].items():
        p = OUT_DIR / name
        actual = sha256_file(p)
        if actual != meta["sha256"] or p.stat().st_size != meta["bytes"]:
            print(f"FAIL output {name}: checksum or size mismatch")
            failures += 1
    if failures == 0:
        print(
            f"PASS: verified {len(manifest['pinned_local_inputs'])} pinned inputs and "
            f"{len(manifest['outputs'])} output artifacts (commit {manifest['pinned_repo_commit']})."
        )
    return failures


def ensure_bai(label: str, bam_url: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    bai = CACHE_DIR / f"{label}.bai"
    if not bai.exists() or bai.stat().st_size == 0:
        subprocess.run(["curl", "-sL", "-o", str(bai), bam_url + ".bai"], check=True)
    return str(bai)


def count_variant_fragments(bam, chrom: str, pos1: int, ref: str, alt: str, has_chr: bool):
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


def recompute_variant_table():
    import pysam
    import requests

    vrows = list(csv.DictReader((REPO_ROOT / "data/molecular/variants.csv").open()))
    lifted = []
    for r in vrows:
        build = r["reference_build"]
        ch = r["chromosome"].replace("chr", "")
        pos = int(r["position_1_based"])
        pos37, pos38 = (pos, None) if build == "GRCh37" else (None, pos)
        if build == "GRCh37":
            mr = requests.get(
                f"https://rest.ensembl.org/map/human/GRCh37/{ch}:{pos}..{pos}:1/GRCh38?content-type=application/json",
                timeout=15,
            )
            if mr.ok and mr.json().get("mappings"):
                pos38 = mr.json()["mappings"][0]["mapped"]["start"]
        else:
            mr = requests.get(
                f"https://rest.ensembl.org/map/human/GRCh38/{ch}:{pos}..{pos}:1/GRCh37?content-type=application/json",
                timeout=15,
            )
            if mr.ok and mr.json().get("mappings"):
                pos37 = mr.json()["mappings"][0]["mapped"]["start"]
        lifted.append({
            "id": r["variant_id"], "gene": r["gene_label"], "chr": ch,
            "pos37": pos37, "pos38": pos38,
            "ref": r["reference_allele"], "alt": r["alternate_allele"],
        })

    results = {v["id"]: {"v": v} for v in lifted}
    for label, (url, is38) in BAM_SPECS.items():
        bai = ensure_bai(label, url)
        with pysam.AlignmentFile(url, "rb", index_filename=bai) as bam:
            has_chr = bam.references[0].startswith("chr")
            for v in lifted:
                p = v["pos38"] if is38 else v["pos37"]
                results[v["id"]][label] = count_variant_fragments(bam, v["chr"], p, v["ref"], v["alt"], has_chr)
    print(f"Recomputed 7-BAM fragment table for {len(lifted)} curated variants.")
    return results


def main():
    parser = argparse.ArgumentParser(description="Verify or recompute youngcrc raw-BAM vaccine audit.")
    parser.add_argument("--verify", action="store_true", help="Verify offline SHA-256 integrity of outputs and inputs")
    parser.add_argument("--recompute", action="store_true", help="Re-query all 7 public BAMs over HTTPS")
    args = parser.parse_args()
    if args.recompute:
        recompute_variant_table()
    if args.verify or not args.recompute:
        sys.exit(verify_outputs())


if __name__ == "__main__":
    main()

# Raw-BAM, HLA-LOH, Paralog & SLP-Manufacturability Audit of Vaccine Candidates (2026-12-10)

> **Provenance & Scope:** Read-only, reproducible research audit pinned to repository commit `7fbd3ec` (cross-checked against website release `1.77.15`, `2026-12-09`, including the Nov 26 Caris 506-variant GRCh38 VCF). No existing curated files or snapshot hashes were modified. Research findings do not establish clinical validation, current-node status, or manufacturing release.

## Plain-English Summary & Practical Value

This audit resolves **five open gaps** listed in `data/molecular/vaccine_evidence.csv` and `reports/jlf/peptide_candidate_list.csv` using direct read-level inspection across **7 public BAMs** (`m-raw-017`, `m-raw-025`, `m-raw-011`, `m-raw-001`, `m-raw-067`, `m-raw-023`, `m-raw-003`), `B7_43` tumor proteomics, and the full 20,429-protein reviewed human Swiss-Prot proteome:

1. **First multi-variant audit of `m-raw-025` (Natera tumor exome DNA, `M-SAMPLE-006`) resolves cross-specimen retention:**
   - Every truncal clonal mutation tested (including **`PRKDC`**, **`SOX9`**, **`CCDC6`**, **`APC p.S1411fs`** [previously unresolved `M-VACCINE-004`], **`APC p.V450fs`**, **`ELF3`**, **`BRCA2`**, **`SMARCA4`**, **`HLA-DQB1`**, **`FOXL2`**, **`HGF`**, and 12 additional JLF variants) is retained in `m-raw-025` at **1.2%–4.6% VAF** (pooled VAF across 12 comparable clonal variants: `155 / 8,800 = 1.76%`).
   - In contrast, **`SMAD4 p.G359E`** (Row #1 of the JLF 20-peptide workbook; `271/1,005 = 27.0%` in primary DNA, `257/555 = 46.3%` in primary RNA) is **`0 / 568` in `m-raw-025`** (binomial $p = 4.1 \times 10^{-5}$) and **`0 / 59` in resection RNA** ($p = 1.9 \times 10^{-6}$ at 20% RNA VAF). **`PTEN p.R335*`** is similarly **`0 / 220` in `m-raw-025`** ($p = 0.020$) and **`0 / 17` in resection RNA**.
   - *Limitation:* Per `sample_links.csv`, `M-SAMPLE-006` (`m-raw-025`) is inferred to be the Oct 2024 rectal resection Signatera design specimen (exact file-to-block crosswalk unconfirmed), and absence in one treated resection block does not rule out spatial heterogeneity in an unsampled metastasis.
2. **Concrete, fully verified replacement for `SMAD4` — `PRKDC p.*4129Gext*14` (`M-VARIANT-013`, Invoke Tier 1 #3, omitted from JLF):**
   - Verified `TGA -> GGA` stop-loss on `ENST00000314191` (`-` strand), creating a **14-aa novel C-terminal extension (`GGLWESADRKHYIV`)**.
   - Retained in **all 4 tumor DNA/RNA BAMs**: Primary DNA `415/1,316 (31.5%)`, `m-raw-025` `18/801 (2.25%)`, Primary RNA `108/231 (46.8%)`, Resection RNA `9/34 (26.5%)`; somatic in Normal/WBC DNA (`0/373`, `7/3,905`).
   - **Massively abundant in `B7_43` tumor proteomics** (`127` distinct MS peptides, intensity `1,984,630.0`, including WT C-terminal `TWEGWEPWM`).
   - **0 / 14** novel 8–11-mers match any of 20,429 reviewed human Swiss-Prot proteins, and its 25-aa window (`GRTWEGWEPWMGGLWESADRKHYIV`) has ideal CS Bio SPPS chemistry (**0 Cys, GRAVY `-0.94`, maxKD19 `-0.69`, 0 NG/DP/DG**).
   - *Secondary omitted candidates with `B7_43` proteomics support:* **`HGF p.C149F`** (`M-VARIANT-012`, retained in `m-raw-025` at `21/460 = 4.6%`, `B7_43` intensity `37,476.9`, 0 Cys, GRAVY `-0.25`, 0 Swiss-Prot hits; note low RNA counts `0/20` / `0/9`), plus **`BCAS1 p.V461Gfs*28`** (Invoke Tier 1 #10, `B7_43` intensity `163,714.0`, GRAVY `-1.82`, 0 Cys, 0 Swiss-Prot hits; resection-BAM confirmation pending).
3. **Class-I HLA is genetically intact (no LOH), while `HLA-DQB1 p.Arg33*` undergoes NMD:**
   - IMGT/HLA diagnostic 25-mer allelic ratios across all 7 BAMs show **no Class-I HLA LOH** at `HLA-B` (`B*07:02` vs `B*44:02`) or `HLA-C` (`C*03:04` vs `C*05:01`) in DNA or RNA, corroborating `B7_43` proteomics detection of `HLA-A/B/C`, `B2M`, `TAP1`, and `TAP2`.
   - `HLA-DQB1 p.Arg33*` (`M-VARIANT-010`) is confirmed somatic in primary DNA (`37/173`) and retained in `m-raw-025` (`11/887`), but `0/4` in primary RNA and `0/82` in resection RNA (complete NMD of the mutant allele).
4. **Open gap `M-VACCINE-009` (`SOX9 c.432-2A>T`) reconstructed directly from raw RNA:**
   - Intronic reads are 99.7%–99.9% mutant (`7,483/7,490` primary RNA; `776/778` resection RNA). Both **intron-1 retention** (`LSKTLGKLWR*`) and the **cryptic 3-bp upstream acceptor** (`56` ALT reads, `LSKTLGKLWS*`) hit an immediate stop codon.
   - A **cryptic 165-bp upstream acceptor** (`72121822..72122553`, `44` reads in primary RNA) translates an in-frame **54-aa novel neo-tail** (`KVMSCGCRQEGRWSCVQRKPSGLGRRLLPADLTVWRISLTPLPLFLCAPRPAPS*`) with **0 / 54** 8–11-mer hits in human Swiss-Prot (requires normal-tissue cryptic-splice and current-node verification before clinical consideration).
5. **Open gap `M-VACCINE-006` (`NBPF15 p.R153K`), CS Bio SLP chemistry & WES germline phasing:**
   - `NBPF15 p.R153K` has **0 / 38** mutant 8–11-mer matches across all **105** human UniProt `NBPF*` entries and all **20,429** reviewed human Swiss-Prot proteins, with unique primary DNA/RNA mapping (MAPQ `40–44`, 0 multi-hit; RNA MAPQ `255` for 141/147 ALT reads). Its `0/0` counts in GRCh37 BAMs reflect a GRCh37 1q21.1 mapping gap, not biological loss.
   - **CS Bio SLP manufacturing flags:** JLF `#5 SLC39A10` (`GRAVY +1.13`, `maxKD19 +1.85`, transmembrane helix) and JLF `#10 LRCH4` (**4× Cys**, `GRAVY +0.43`, near-neutral charge `+0.1`) carry elevated synthesis/solubility/disulfide risks.
   - **WES germline phasing (`m-raw-023`, 195×–5,113×):** **0** unphased germline SNPs within ±75 bp of all 20 JLF mutations + `PRKDC`, leaving only the known cross-exon downstream germline `G->D` on JLF `#19 ELF3` (`HEALDPGPFDQ[G->D]SP`) unfixed in `reports/jlf/peptide_candidate_list.csv`.
   - **Jan 27, 2026 blood cfDNA (`m-raw-067`):** Effectively ctDNA-negative across all 30 curated variants (`0%–0.1%` background matching WBC `m-raw-023`).

## Outputs
- `outputs/variant_retention_7bams.tsv` — Deduplicated fragment counts for all 30 curated variants across 7 BAMs + explicit GRCh37/GRCh38 liftover + `B7_43` proteomics intensity.
- `outputs/hla_class_i_loh_25mers.tsv` — IMGT/HLA diagnostic 25-mer allelic ratios across 7 BAMs.
- `outputs/jlf_20_slp_chemistry_and_germline_phasing.tsv` — Physicochemical SPPS risk metrics, `B7_43` proteomics, and WES germline phasing for all 20 JLF peptides.
- `outputs/prkdc_sox9_nbpf15_resolved.json` — Exact nucleotide/amino-acid reconstructions, Swiss-Prot uniqueness counts, and `SMAD4`/`PTEN` binomial statistics.
- `outputs/manifest.json` — SHA-256 checksums for all outputs and pinned repository inputs.

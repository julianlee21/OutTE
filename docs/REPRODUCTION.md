# Reproduction

## Published synthetic models

The generator implements the SR and ISXR processes and the Python random
draw order used in the archived simulation scripts. It uses a simulation
seed of 123. SR has 300 observations and ISXR has 1,000. In ISXR the output
columns are I, X, R, S plus any additional independent chains. Use 0, 3
or 6 additional independent variables for the published designs.

```sh
./scripts/run examples/paper_models.py sr run-sr-sweep --sweep --confounders 0
./scripts/run examples/paper_models.py isxr run-isxr-sweep --sweep --confounders 6
```

Each row of `prefix-scores.tsv` corresponds to a prefix length. Pruned
estimates use the network inferred at that length and the prefix length as
the IDTxl seed. The original plots show pruned curves for 0 and 6 extra
variables and unpruned curves for 0, 3, and 6. The current script writes
both modes. To test a single prefix or shorten a sweep, use
`--first-prefix`. The corrected software profile uses the same width and
normalization as the PRE simulations. It skips the unused FDR calculation
while scoring the original uncorrected graph.

## Version distinction

The default installs the official v1.6.0 tag at
`8d3dacfabe92715e69032310dcb043d9a46d01b9` (package metadata 1.6).
The old PRE snapshot was based on the v1.5.1 era and had a local source
tree. The archival mode and modern dependency are therefore distinct
provenance. Setting the same seed and inputs with this release reruns the
PRE workflow with the upstream fix. Byte-for-byte recovery of an old run
would require the author's exact inputs, PRE snapshot and runtime.
Use the recorded sequential seed 123 for the oral analysis and the kernel
profile with width 0.5 and normalization. Where a lawfully obtained archival
edge list is available, use `--edges` to reproduce the downstream scores
without running the corrected network inference.

The JIDT resource delivered by v1.6.0 has SHA-256
`2d367c244b729877fdaf0608884cf97ae964a8035c3020215b799812143a5b11`.
It is byte-identical to the standalone JAR explicitly loaded by the
archival PRE script. A different JAR inside the old local IDTxl tree was
not the JAR selected by the PRE script. The public launcher checks the
pip-installed resource and needs no source edits to IDTxl or JIDT.

## Original oral data

The source study is David et al. (2014),
[Host lifestyle affects human microbiota on daily timescales](https://doi.org/10.1186/gb-2014-15-7-r89).
Its Data availability section identifies the European Nucleotide Archive
study [ERP006059](https://www.ebi.ac.uk/ena/browser/view/ERP006059).
Use the study page's read-run table, or obtain a tab-separated manifest:

```sh
curl -fL --get 'https://www.ebi.ac.uk/ena/portal/api/filereport' \
  --data-urlencode 'accession=ERP006059' \
  --data-urlencode 'result=read_run' \
  --data-urlencode 'fields=run_accession,sample_accession,fastq_ftp' \
  --data-urlencode 'format=tsv' -o ena-runs.tsv
```

Use the source study's saliva sample annotations and study methods to
select and process reads into an abundance matrix. Raw reads are not the
analyzed PRE matrix. The recorded PRE preprocessing joined the species
abundance table to saliva sample identifiers and the ordered sample
metadata. Obtain those exact processed artifacts and their reuse terms
from the relevant authors or data custodians for an exact reproduction.
The archived PRE input contains 879 variables and 286 observations,
matching the December 29, 2024 run log. Its observation columns match
the collection-day labels in the archived saliva metadata in order.
The 286 observations come from 277 distinct collection days, with two
observations on each of nine days. The archived lag-one run uses 285
adjacent observation pairs. Section V of the paper reports 226 days and
`Nobs = 225`. The available files and run records do not establish how
the published counts were obtained.

Given an authorized copy of the old variable-row matrix, transpose it into
the public format using the converter. It drops the sample-time header and
keeps the order of its columns. Optional labels must be provided in a
separate text file, one label per old matrix row.

```sh
./scripts/run examples/convert_pre_matrix.py authorized-matrix.tsv observations.tsv
./scripts/run -m outte_pre observations.tsv run-oral --seed 123
```

The source code license covers this repository's code and authored
examples. It does not cover external sequencing reads, taxonomic
abundances, subject metadata, or the original article. No such files are
included. Follow the source study's and data custodian's applicable terms.

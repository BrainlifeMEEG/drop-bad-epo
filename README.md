<h1 align="center">Drop Bad Epochs</h1>

<p align="center">
  Drops bad epochs from MNE-Python epoched MEG/EEG data with Epochs.drop, by index (from a parameter and/or a file) and/or by annotation label, with before/after plots and an HTML report.
</p>

<p align="center">
  <a href="https://github.com/brainlife/abcd-spec"><img src="https://img.shields.io/badge/ABCD_Spec-v1.1-green.svg" alt="ABCD Spec v1.1"></a>
  <a href="https://doi.org/10.25663/brainlife.app.798"><img src="https://img.shields.io/badge/Brainlife-brainlife.app.798-blue.svg" alt="Run on brainlife.io"></a>
  <a href="license.txt"><img src="https://img.shields.io/badge/License-AGPL--3.0-lightgrey.svg" alt="License"></a>
</p>

## At a glance

<!-- brainlife-app:begin (generated from the App manifest; edit the manifest, not this block) -->

> **Drops bad epochs from MNE-Python epoched MEG/EEG data with Epochs.drop, by index (from a parameter and/or a file) and/or by annotation label, with before/after plots and an HTML report.**

Reads an MNE epochs file, collects the indices of the epochs to remove from the `drop` parameter and from an optional file holding a single line of comma-separated indices (the `events` input), adds the epochs that overlap an annotation whose label is listed in `drop_annotations` (found with `mne.Epochs.get_annotations_per_epoch`, for epochs that carry the annotations of the raw data they were cut from), removes the union with `mne.Epochs.drop` (the drop log records `USER` for index-based drops and the annotation label otherwise) and saves the remaining epochs together with a text summary, before/after figures, an HTML report and a `product.json`. Use it to remove epochs flagged as bad by visual inspection or by another quality-control step. Indices are 0-based positions among the epochs contained in the input file.

| | |
|---|---|
| **Inputs** | `neuro/meeg/mne/epochs` · `neuro/meg/fif-override` (optional) |
| **Outputs** | `neuro/meeg/mne/epochs` · `generic/image/png` · `report/html` |
| **Container** | `brainlifemeeg/mne:1.12.1` |
| **Resources** | 1 CPU · 16 GB memory · 2.25 h walltime |
| **Run it** | [doi.org/10.25663/brainlife.app.798](https://doi.org/10.25663/brainlife.app.798) |

#### Inputs

| Input | Datatype | Required | Description |
|---|---|---|---|
| `mne` | `neuro/meeg/mne/epochs` | yes | Epoched file to remove epochs from. |
| `events` | `neuro/meg/fif-override` | no | Its `events.tsv` holds a single line of comma-separated indices of the epochs to drop. |

#### Outputs

| Output | Datatype | Description |
|---|---|---|
| `out_dir` | `neuro/meeg/mne/epochs` (tag `no-bad-epo`) | Epochs after dropping (`meg-epo.fif`) and a text summary of the dropped and remaining epochs (`info.txt`). |
| `out_figs` | `generic/image/png` | Epoch images before dropping, after dropping, and for the epochs dropped from the `events` file and from the `drop` parameter. |
| `out_report` | `report/html` | HTML report with the original, dropped and remaining epochs (`report.html`). |

<details>
<summary><b>Parameters</b> (2)</summary>

| Parameter | Type | Default | Description |
|---|---|---|---|
| `drop` | string | none | Comma-separated indices of the epochs to drop (e.g. `1, 5, 16`). Blank: nothing is dropped from this parameter. |
| `drop_annotations` | string | none | Comma-separated annotation labels (case-insensitive, e.g. `BAD_ptp,BAD_muscle,BAD boundary`); every epoch overlapping one of them is dropped. Blank: nothing is dropped by annotation. |

</details>

<!-- brainlife-app:end -->

## Running the App

### On brainlife.io

Open the App at [doi.org/10.25663/brainlife.app.798](https://doi.org/10.25663/brainlife.app.798), choose the `neuro/meeg/mne/epochs` dataset for `mne` and, optionally, the `neuro/meg/fif-override` dataset for `events`, set `drop` and/or `drop_annotations` if wanted and press **Execute**. The remaining epochs (`out_dir`), the figures (`out_figs`), the HTML report (`out_report`) and `product.json` are saved to your project.

### Locally

You need [Singularity/Apptainer](https://apptainer.org/) (the App runs in `brainlifemeeg/mne:1.12.1`).

1. Clone this repository with its submodule:

   ```bash
   git clone --recurse-submodules --branch v1.0 https://github.com/BrainlifeMEEG/drop-bad-epo.git
   cd drop-bad-epo
   ```

2. Create `config.json` with the paths to your inputs and the parameters (`events` is optional):

   ```json
   {
       "mne": "/path/to/sub-01_task-example_epo.fif",
       "events": "/path/to/events.tsv",
       "drop": "1, 5, 16",
       "drop_annotations": "BAD_ptp,BAD_muscle"
   }
   ```

3. Run the App:

   ```bash
   ./main
   ```

## Configuration Parameters

| key | type | default | description |
|-----|------|---------|-------------|
| `drop` | string | none | comma-separated list of 0-based epoch indices to drop (e.g. `"1, 5, 16"`); blank means nothing is dropped from this parameter |
| `drop_annotations` | string | none | comma-separated annotation labels, compared case-insensitively (e.g. `"BAD_ptp,BAD_muscle,BAD boundary,EDGE boundary"`); every epoch overlapping one of them is dropped. Labels absent from the data are reported in `product.json`. Only useful for epochs created with `reject_by_annotation=false`, since otherwise the overlapping epochs were already dropped at epoching; blank means nothing is dropped by annotation |

`mne` (required) and `events` (optional) are the input keys, see Inputs above. The epochs dropped are the union of the indices from `events` and `drop` and of the epochs overlapping a `drop_annotations` label.

## Local Testing

```bash
# Set up a config.json, e.g.:
# {
#     "mne": "in_dir/meg-epo.fif",
#     "drop": "1,5,10"
# }

./main
```

## Technical Details

- **Execution**: Python with MNE-Python and the shared `brainlife_utils` library
- **Data format**: MNE `.fif` format (compatible with all downstream Brainlife.io apps)
- **Epoch dropping**: Uses MNE's [`Epochs.drop()`](https://mne.tools/stable/generated/mne.Epochs.html#mne.Epochs.drop) method for reliable epoch removal
- **Index handling**: Supports comma-separated indices or file-based index lists
- **Annotation handling**: `drop_annotations` uses `Epochs.get_annotations_per_epoch()`; the drop log records `USER` for index-based drops and the matching label otherwise
- **Metadata**: `product.json` records epochs already dropped in the input file, the number of indices read from each source, the epochs dropped, and the before/after figures

## Limitations

- If the `events` file or the `drop` value cannot be parsed, or an index is out of range, that source is ignored and only a warning is written to the log: the App still completes and nothing is dropped from that source.

## Citing

If you use this App, please cite it, the software it builds on and brainlife.io:

- Drop Bad Epochs. brainlife.io App. [doi:10.25663/brainlife.app.798](https://doi.org/10.25663/brainlife.app.798)
- Gramfort A, et al. MEG and EEG data analysis with MNE-Python. Front Neurosci 7(267):1-13 (2013). [doi:10.3389/fnins.2013.00267](https://doi.org/10.3389/fnins.2013.00267)
- Hayashi S, Caron BA, Heinsfeld AS, et al. brainlife.io: a decentralized and open-source cloud platform to support neuroscience research. *Nature Methods* 21:809–813 (2024). [doi:10.1038/s41592-024-02237-2](https://doi.org/10.1038/s41592-024-02237-2)
- Avesani P, McPherson B, Hayashi S, et al. The open diffusion data derivatives, brain data upcycling via integrated publishing of derivatives and reproducible open cloud services. *Scientific Data* 6:69 (2019). [doi:10.1038/s41597-019-0073-y](https://doi.org/10.1038/s41597-019-0073-y)

## Authors

- Maximilien Chaumon (https://github.com/dnacombo)

## Funding

[![Wellcome-226486/Z/22/Z](https://img.shields.io/badge/Wellcome-226486%2FZ%2F22%2FZ-purple.svg)](https://wellcome.org/)
[![NIH-NINDS-U24NS140384](https://img.shields.io/badge/NIH_NINDS-U24NS140384-green.svg)](https://reporter.nih.gov/project-details/11261037)
[![NIH-NINDS-UM1NS132207](https://img.shields.io/badge/NIH_NINDS-UM1NS132207-green.svg)](https://reporter.nih.gov/project-details/11411328)
[![NIH-NIBIB-R01EB029272](https://img.shields.io/badge/NIH_NIBIB-R01EB029272-green.svg)](https://reporter.nih.gov/project-details/10262925)
[![NIH-NIBIB-R01EB030896](https://img.shields.io/badge/NIH_NIBIB-R01EB030896-green.svg)](https://reporter.nih.gov/project-details/10428625)
[![NIH-NIMH-R01MH126699](https://img.shields.io/badge/NIH_NIMH-R01MH126699-green.svg)](https://reporter.nih.gov/project-details/10460628)
[![NIH-NIDCD-R01DC020088](https://img.shields.io/badge/NIH_NIDCD-R01DC020088-green.svg)](https://reporter.nih.gov/project-details/11140284)
[![NSF-BCS-1734853](https://img.shields.io/badge/NSF_BCS-1734853-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1734853)
[![NSF-BCS-2203524](https://img.shields.io/badge/NSF_BCS-2203524-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2203524)
[![NSF-IIS-1636893](https://img.shields.io/badge/NSF_IIS-1636893-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1636893)
[![NSF-OAC-2148729](https://img.shields.io/badge/NSF_OAC-2148729-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2148729)
[![NSF-IIS-1912270](https://img.shields.io/badge/NSF_IIS-1912270-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1912270)
[![NSF-IIS-2148700](https://img.shields.io/badge/NSF_IIS-2148700-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2148700)
[![NSF-OAC-1916518](https://img.shields.io/badge/NSF_OAC-1916518-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1916518)
[![ANR-20-NEUC-0004](https://img.shields.io/badge/ANR-20--NEUC--0004-orange.svg)](https://anr.fr/Project-ANR-20-NEUC-0004/)

<sub>brainlife.io, which runs this App, is publicly funded by Wellcome, the U.S. National Institutes of Health and the U.S. National Science Foundation; acknowledging that support helps keep it running. These Apps were also supported by the French Agence Nationale de la Recherche (ANR-20-NEUC-0004).</sub>

## License

Copyright (c) 2026 MEEG Brainlife team. Licensed under AGPL-3.0, see [license.txt](license.txt).

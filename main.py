"""
Drop bad epochs by index from epoched MEG/EEG data.

This app removes specified epochs from an MNE Epochs object by their indices.
Epoch indices to drop can be provided either from a file or as a comma-separated
list in the configuration. Epochs can also be dropped by annotation: every epoch
overlapping an annotation whose label is listed in `drop_annotations` is dropped.

Inputs:
    - mne: Path to MNE epochs .fif file
    - events: Optional path to file containing comma-separated epoch indices to drop
    - drop: Optional comma-separated string of epoch indices to drop
    - drop_annotations: Optional comma-separated annotation labels; epochs
      overlapping any of them are dropped (case-insensitive)

Outputs:
    - out_dir/meg-epo.fif: Epochs file with specified epochs removed
    - out_dir/info.txt: Summary of dropped epochs
    - out_figs/: Plots of dropped/kept epochs
    - product.json: Metadata about dropped epochs
"""

# Copyright (c) 2026 brainlife.io
#
# Drop bad epochs from MNE epochs file by index.
#
# Authors:
# - Maximilien Chaumon (https://github.com/dnacombo)

import sys
import os
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'brainlife_utils'))

# Standard imports
import re
import mne

# Import shared utilities
from brainlife_utils import (
    load_config,
    setup_matplotlib_backend,
    ensure_output_dirs,
    create_product_json,
    add_info_to_product,
    add_image_to_product,
    exit_with_error,
    require_config_keys
)

setup_matplotlib_backend()

# Ensure output directories exist
ensure_output_dirs('out_dir', 'out_figs', 'out_report')

# Load configuration
config = load_config()
require_config_keys(config, ['mne'])

# == LOAD DATA ==
data_file = config['mne']
epochs = mne.read_epochs(data_file, verbose=False)
print(f'Loaded {len(epochs)} epochs')

# == CREATE REPORT ==
report = mne.Report(title='Drop Bad Epochs Report')
report.add_epochs(epochs=epochs, title='Original Epochs before Dropping')

product_items = []

# get already discarded bad epochs for info
all_reasons = set(reason[0] for reason in epochs.drop_log if reason)
already_bad = [int(idx) for idx, reason in enumerate(epochs.drop_log) if reason]

if already_bad:
    print(f'Previously, {all_reasons} epochs were already dropped.')
    add_info_to_product(product_items,f'Previously dropped epochs {all_reasons}', 'info')


# == COLLECT INDICES TO DROP ==
# A list of epochs to drop that cannot be read is a fatal error: carrying on
# would silently keep epochs the user asked to remove.
n_epochs = len(epochs)


def parse_indices(text, source):
    """Comma-separated epoch indices -> list of int, or fail the app."""
    tokens = [x.strip() for x in str(text).split(',') if x.strip()]
    try:
        indices = [int(x) for x in tokens]
    except ValueError:
        exit_with_error(product_items,
                        f"{source} must be comma-separated epoch indices (integers), got {text!r}.")
    out_of_range = [i for i in indices if not 0 <= i < n_epochs]
    if out_of_range:
        exit_with_error(product_items,
                        f"{source}: epoch indices {out_of_range} are out of range "
                        f"(the input has {n_epochs} epochs, indices 0 to {n_epochs - 1}).")
    return indices


def plot_selected(indices, filename):
    """Figure of the epochs about to be dropped; a failure here is only a warning."""
    try:
        fig = epochs[indices].plot_image(picks='data', combine='gfp', show=False)
        fig[0].savefig(os.path.join('out_figs', filename))
        plt.close(fig[0])
    except Exception as e:
        add_info_to_product(product_items, f'Could not plot the epochs to drop ({filename}): {e}', 'warning')


todrop1 = []

# Read indices from file if provided
if config.get('events') and config['events'] != 'None':
    try:
        with open(config['events']) as f:
            events_text = f.read()
    except OSError as e:
        exit_with_error(product_items, f"Could not read the 'events' file {config['events']!r}: {e}")
    todrop1 = parse_indices(events_text, f"The 'events' file {config['events']!r}")
    print(f'Read {len(todrop1)} epoch indices from file: {config["events"]}')
    add_info_to_product(product_items, f'Read {len(todrop1)} epoch indices from file: {config["events"]}', 'info')
    if todrop1:
        plot_selected(todrop1, 'epochs_dropped_from_file.png')

# Parse drop parameter if provided
todrop2 = []
if config.get('drop') and config['drop'] != 'None':
    todrop2 = parse_indices(config['drop'], "'drop'")
    print(f'Read {len(todrop2)} epoch indices from config: {todrop2}')
    add_info_to_product(product_items, f'Read {len(todrop2)} epoch indices from user input: {todrop2}', 'info')
    if todrop2:
        plot_selected(todrop2, 'epochs_dropped_from_config.png')

# Collect epochs overlapping the requested annotation labels (indices in the
# same, original numbering as the index-based drops above)
todrop3 = {}          # epoch index -> label (first matching label, in list order)
per_label = {}
_labels_cfg = config.get('drop_annotations')
if _labels_cfg is not None and not isinstance(_labels_cfg, str):
    exit_with_error(product_items,
                    f"'drop_annotations' must be a comma-separated string of labels, got {_labels_cfg!r}")
drop_labels = [x.strip() for x in (_labels_cfg or '').split(',') if x.strip()]
if drop_labels:
    order = {lab.lower(): k for k, lab in enumerate(drop_labels)}
    per_label = {lab: 0 for lab in drop_labels}
    # epochs.annotations is None when the file carries no annotations
    _ann = epochs.annotations
    present = {d.lower() for d in _ann.description} if _ann is not None else set()
    missing = [lab for lab in drop_labels if lab.lower() not in present]
    if missing:
        add_info_to_product(product_items, f'Annotation label(s) not present in the data: {missing}', 'warning')
    for idx, ann in enumerate(epochs.get_annotations_per_epoch()):
        hits = sorted({order[d.lower()] for _, _, d in ann if d.lower() in order})
        if hits:
            todrop3[idx] = drop_labels[hits[0]]
            for k in hits:
                per_label[drop_labels[k]] += 1
    msg = (f'{len(todrop3)} epoch(s) overlap the annotation label(s) {drop_labels}: '
           + ', '.join(f'{lab}: {n}' for lab, n in per_label.items()))
    print(msg)
    add_info_to_product(product_items, msg, 'info')

# Create union of all drops
todrop = sorted(list(set(todrop1) | set(todrop2) | set(todrop3)))

# plot epochs before dropping
fig = epochs.plot_image(picks = 'data', combine='gfp', show=False)
fig[0].savefig(os.path.join('out_figs', 'epochs_before_dropping.png'))
plt.close(fig[0])
# == DROP EPOCHS ==
if todrop:
    todrop_epochs = epochs[todrop]
    report.add_epochs(epochs=todrop_epochs, title='Dropped Epochs')

    print(f'Dropping {len(todrop)} epochs: {todrop}')
    # drop by group so the drop log records why: 'USER' for index-based drops,
    # the annotation label otherwise. Indices refer to the epochs before any drop.
    by_index = sorted(set(todrop1) | set(todrop2))
    groups = [('USER', by_index)] + [
        (lab, sorted(i for i, l in todrop3.items() if l == lab and i not in by_index))
        for lab in drop_labels]
    removed = []
    for reason, idx in groups:
        if not idx:
            continue
        shifted = [i - sum(r < i for r in removed) for i in idx]
        epochs.drop(shifted, reason=reason)
        removed.extend(idx)
    fig = epochs.plot_image(picks = 'data', combine='gfp', show=False)
    # fig = epochs.plot(picks='data',n_epochs=40, title='Remaining epochs after dropping',
    #         events=True, butterfly=True, show=False)
    fig[0].savefig(os.path.join('out_figs', 'epochs_after_dropping.png'))
    plt.close(fig[0])
    msg = f'Dropped {len(todrop)} epochs: {todrop}'
    add_info_to_product(product_items,msg)
else:
    print('No epochs to drop')
    add_info_to_product(product_items,'No epochs dropped')

print(f'Remaining epochs: {len(epochs)}')

# == SAVE PROCESSED EPOCHS ==
epochs.save(os.path.join('out_dir', 'meg-epo.fif'), overwrite=True)

# == SAVE INFO TEXT FILE ==
info_text = f'Dropped epochs: {todrop}\nRemaining epochs: {len(epochs)}'
with open(os.path.join('out_dir', 'info.txt'), 'w') as f:
    f.write(info_text)

# Add epochs visualization
report.add_epochs(epochs=epochs, title='Remaining Epochs After Dropping')

# Add drop statistics
report.add_html(
    title='Drop Summary',
    html=f'<div>'
         f'Total epochs dropped: {len(todrop)}<br>'
         f'Remaining epochs: {len(epochs)}<br>'
         f'Dropped indices: {todrop}'
         + (f'<br>Epochs overlapping each annotation label: '
            + ', '.join(f'{lab}: {n}' for lab, n in per_label.items()) if drop_labels else '')
         + f'</div>'
)

# Save report
report.save(os.path.join('out_report', 'report.html'), overwrite=True, verbose=False, open_browser=False)

# == CREATE PRODUCT.JSON ==
add_info_to_product(product_items,f'Total epochs dropped: {len(todrop)}', 'success')
# add the three figures to product
add_image_to_product(product_items, name='Epochs before dropping', filepath=os.path.join('out_figs', 'epochs_before_dropping.png'))
if todrop:
    add_image_to_product(product_items, name='Epochs after dropping', filepath=os.path.join('out_figs', 'epochs_after_dropping.png'))
create_product_json(product_items)

"""Replace Nikon's subject-detection networks inside the firmware image.

Seven networks in the image can be exchanged for retrained ones of the same length and
structure: the five image-processor networks (People, Animals, Birds, Vehicles, Airplanes)
and the two networks the camera runs in photo mode for Subject detection Auto, Animals and
Vehicles while AF is active. No code, header, length or table changes. A subject that is not
selected keeps Nikon's own networks.

The model files are in resources/models under their own licence. Their source and SHA-256 are in
resources/subject-models.json.
"""
import json
from pathlib import Path

from patches.z8prores.package import require, sha

ROOT = Path(__file__).resolve().parents[2]
BASE = 0x40160000
MODELS = ROOT/'resources/models'                # also holds the single-point AF files


def catalog():
    data = json.loads((ROOT/'resources/subject-models.json').read_text())
    require(data['schema'] == 1, 'Unsupported subject model catalog')
    return data


SUBJECTS = tuple(catalog()['subjects'])


def selected_subjects(names):
    names = list(names or ())
    require(len(names) == len(set(names)) and set(names) <= set(SUBJECTS),
            'Select supported subjects, without duplicates')
    return [s for s in SUBJECTS if s in names]


def rows_for(names):
    chosen = selected_subjects(names)
    return [row for row in catalog()['models'] if row['subject'] in chosen]


def load(row, folder):
    """The replacement body, only from the exact published file."""
    path = Path(folder)/row['file']
    require(path.is_file(), f"Missing model file {row['file']} in {folder}; "
                            f"download {row['source']} from {catalog()['source']}")
    require(path.stat().st_size == row['file_bytes'], f"{row['file']}: wrong length")
    raw = path.read_bytes()
    require(sha(raw) == row['file_sha256'], f"{row['file']}: not the supported version of this model")
    body = raw[row['wrapper_bytes']:]
    require(len(body) == row['bytes'] and sha(body) == row['body_sha256'], f"{row['file']}: wrong contents")
    return body


def edits(eg, names, folder):
    out = []
    for row in rows_for(names):
        at = int(row['address'], 16) - BASE
        old = bytes(eg[at:at+row['bytes']])
        require(sha(old) == row['stock_sha256'], f"{row['name']}: the original network was not found")
        out.append(dict(offset=at, old=old, new=load(row, folder),
                        purpose=f"subject detection: {row['name']} network ({row['file']})"))
    return out

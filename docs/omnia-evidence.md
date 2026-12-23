# Omnia 0.2.0 independent evaluation evidence preservation

[← Independent result](omnia-independent-result.md) · [Release checklist](release-0.2.0.md)

**Preserved and restored successfully on 2026-12-23 UTC.** The original
`independent-v1` run and its actual input bytes are retained in a private
local archive. The concrete storage location, original artifact locations
and management record are maintained outside Git. The archive has no
public download or repository attachment.

## Archive identity

| Property | Recorded value |
| --- | --- |
| Format | Zstandard-compressed tar (`.tar.zst`) |
| Compressed size | 794,239,860 bytes (757.45 MiB) |
| Uncompressed regular-file payload | 1,200,886,353 bytes |
| Files | 44, including the member checksum inventory |
| Archive SHA-256 | `f788beff1560c245e01addfb23b86f54e47d185c91a132c7a2485031c32c12a0` |
| Member checksum inventory SHA-256 | `4c7aa75d3cfdf4efc7719bd594ff29e21242bd9d4462bf7b24a5b2044672bac8` |
| Original PCM stream | 780 clips, 1,187,160,000 bytes |
| Original ground truth | 9,720 integer reference starts in the manifest; controls have empty start lists |
| Restoration verification completed | 2026-12-23 10:52:28 UTC |

The archive preserves the first-run files byte-for-byte. It includes the
PCM spool, manifest (including the original ground truth), predictions,
raw numerical and rendered reports, authorization, run record, execution
log, frozen configuration and exclusion manifest. It also contains the
candidate wheel and sdist, dependency wheels and lock, preflight records,
supporting development verification records, the recorded runtime evidence,
the reviewed report and a source archive of clean harness revision
`354ec3cfd97dc5121acec172ebdffdacb026e489`. Original files are retained
alongside this archive in private storage. See the [independent result's
artifact table](omnia-independent-result.md#evidence-after-execution) for
the original file hashes, all of which are unchanged.

## Restoration and verification

The archive was decompressed, extracted into a temporary private directory,
and all 43 checksummed members and the checksum inventory were verified.
The restored PCM stream was read sequentially in manifest order. Each of
the 780 slices matched its original SHA-256, the reference count was
9,720, and the stream length matched exactly with no trailing bytes.
No inputs were regenerated or analyzed and no numerical report was rescored.

To verify another copy, obtain its path from the private management record
and substitute it for `$ARCHIVE`. Use an empty private restoration
directory and compare the first SHA-256 output with the archive identity
above. The relative paths in the restored tree are archive member names.

```sh
shasum -a 256 "$ARCHIVE"
zstd -t "$ARCHIVE"
RESTORED=$(mktemp -d)
zstd -dc "$ARCHIVE" | tar -xf - -C "$RESTORED"
cd "$RESTORED"
shasum -a 256 evidence/members.sha256
shasum -a 256 -c evidence/members.sha256
```

The initial run stored consecutive little-endian float32 mono PCM clips
in `inputs.pcm`, without container headers. The manifest's `samples`,
`dtype`, `key`, `starts` and `sha256` fields provide the byte boundaries,
original input rate, original reference sample positions and expected
digest of each clip. Preserve the spool and manifest in their original
form. Check them without importing Sonivestigia or running the evaluator.

```python
from pathlib import Path
import hashlib
import json

data = Path("dist/p0-020/independent-v1/data")  # within the restored tree
rows = json.loads((data / "manifest.json").read_bytes())
assert len(rows) == 780
assert {row["group"] for row in rows} == set(range(100, 120))
assert sum(len(row["starts"]) for row in rows) == 9720
total = 0
with (data / "inputs.pcm").open("rb") as spool:
    for row in rows:
        assert row["dtype"] == "<f4"
        pcm = spool.read(row["samples"] * 4)
        assert len(pcm) == row["samples"] * 4
        assert hashlib.sha256(pcm).hexdigest() == row["sha256"]
        total += len(pcm)
    assert not spool.read(1)
assert total == 1187160000
```

## Use policy

This independent dataset has been opened and scored once for the frozen
0.2.0 evaluation. Preserve its original PCM, reference positions and results
as research evidence. The entire population and its derived data are
excluded from future development, model or parameter tuning, evaluation
criteria selection, and regression or benchmark fixtures. Future
independent evaluations of changed candidates require freshly reserved
sources under their own reviewed protocol. Verification of archival
integrity may read bytes and compare hashes; it does not require acoustic
analysis. The [frozen report](omnia-independent-result.md) remains the
record of the sole independent evaluation.

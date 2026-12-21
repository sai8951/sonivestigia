# Releasing Sonivestigia 0.1.0

## Local verification (no publication)

Start from a clean, reviewed checkout. Use Python 3.13 for packaging.
Keep old development artifacts outside the candidate directory.
Build the wheel from the sdist with the default two-stage build.

```sh
set -eu
python3 -m venv build/tools
. build/tools/bin/activate
python -m pip install build twine
out="$PWD/dist/v0.1.0"
test ! -e "$out"
python -m build --outdir "$out"
python scripts/check_release.py "$out"
python -m twine check --strict "$out"/*
(cd "$out" && shasum -a 256 *.whl *.tar.gz) > dist/v0.1.0.sha256
python -m venv build/verify
py="$PWD/build/verify/bin/python"
"$py" -m pip install "$out"/sonivestigia-0.1.0-py3-none-any.whl pytest
"$py" -m pip check
"$py" -I examples/mono.py
"$py" -I -m pytest -q -c /dev/null tests
"$py" -I benchmarks/accuracy.py sonivestigia
```

The checkout supplies the test inputs. Isolated Python and the empty pytest
configuration avoid importing src. Recheck [the release list](release.md),
the final six CI jobs, metadata, README rendering and license. Keep the
commit ID, artifact digests and benchmark summary with the release record.
A changed artifact requires fresh review. Stop here until approved.

## Approved release only

1. Check the PyPI account, project ownership or new-name eligibility and
   two-factor authentication. A missing public project does not reserve a name.
   Use an authorized upload credential via a secure prompt. Never put secrets
   into files in the checkout, command arguments or logs.
2. Tag the approved commit `v0.1.0` after CI passes. Match the files to the
   approved checksums using `(cd dist/v0.1.0 && shasum -a 256 -c ../v0.1.0.sha256)`.
   Publish exactly the reviewed files from the tools environment with
   `python -m twine upload --repository pypi dist/v0.1.0/sonivestigia-0.1.0.tar.gz dist/v0.1.0/sonivestigia-0.1.0-py3-none-any.whl`.
   On partial failure, compare remote digests before taking any further action.
3. Verify both published hashes, install `sonivestigia==0.1.0` from PyPI in
   a new environment outside the checkout, run pip check and repeat the
   example. Record the release link and close the distribution checklist.
   Start the [application migration](vox-picta-migration.md) separately.

See the [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/).

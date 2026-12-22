# PyPI Trusted Publishing

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

[PyPI release](../.github/workflows/publish.yml) is independent of the
six-job CI matrix. Both operations require a manual dispatch. A push, a
tag, a GitHub release or a successful CI run cannot start publication.
The default operation, `prepare`, has read-only repository access.
Only `publish` runs in the `pypi` environment with `id-token: write`.
PyPI authenticates the workflow through GitHub OIDC. No PyPI API token,
password or repository secret is needed. Twine only checks package metadata.

## One-time setup

The maintainer registers a GitHub pending publisher in
[PyPI account settings](https://pypi.org/manage/account/publishing/).

| Field | Value |
| --- | --- |
| PyPI Project Name | `sonivestigia` |
| Owner | `sai8951` |
| Repository name | `sonivestigia` |
| Workflow name | `publish.yml` |
| Environment name | `pypi` |

Use the filename alone. Registration does not reserve the name or publish
files. Confirm account access and 2FA. After the first successful publication,
check the publisher in project settings. See the [PyPI first-release guide](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).

In GitHub Settings → Environments, create `pypi` before the first release.
Restrict deployments to selected **tags** matching `v*.*.*`. Protect release
tags and changes to the workflow. Configure required reviewers where
available. The environment declaration in YAML does not configure protection
rules. Keep the workflow on the default branch and in the tagged commit.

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

Local archives are rehearsals. Separate builds can have different digests.
The following steps select the exact files for release.

## Prepare and review

1. Confirm the six CI jobs passed on the intended main commit. In Actions →
   PyPI release → Run workflow, select `main` and `prepare`. Leave the two
   publish-only inputs blank. With GitHub CLI the equivalent is
   `gh workflow run publish.yml --ref main -f operation=prepare`.
2. The job builds the wheel from the sdist once, checks both archives,
   installs the wheel in a fresh environment and runs the example, tests
   and accuracy profile. It checks both hashes again before artifact upload.
3. Record the successful run ID, full SHA, individual SHA-256 values and
   **Approval checksum** from the summary. In a fresh checkout of that SHA
   with an absent dist directory, download the artifact and verify it.
   Replace RUN_ID with the numeric ID. Use Linux or macOS with sha256sum.

```sh
set -eu
test ! -e dist
gh run download RUN_ID --name "candidate-$(git rev-parse HEAD)" --dir dist
python scripts/check_release.py dist
python -m twine check --strict dist/*
sha256sum dist/*.whl dist/*.tar.gz
sha256sum dist/*.whl dist/*.tar.gz | sha256sum
```

The last digest covers two lines including the relative paths, wheel first.
Compare it with the approval checksum. The artifact ZIP digest and the
local rehearsal manifest are different values. Review file contents and
release notes. Stop until explicitly approved. Artifacts expire after 14
days. If unavailable, dispatch a new prepare run and review it again.

## Publish only after approval

Create the approved tag (for example `v0.1.0`) at the exact reviewed commit
and confirm its remote target. Manually dispatch on the **tag**, substituting
the approved run ID and 64-character checksum. This command publishes to
production PyPI. There is no dry-run flag for this operation.

```sh
gh workflow run publish.yml --ref v0.1.0 -f operation=publish \
  -f prepare_run=RUN_ID -f checksum=APPROVED_SHA256
```

Review the deployment if prompted. The job checks the source workflow,
event, main branch, commit and success, then downloads the named artifact.
It accepts exactly the two version-matched files and verifies the approved
checksum before invoking the [PyPA publish action](https://github.com/pypa/gh-action-pypi-publish).
No source checkout, package installation or rebuild occurs in this job.
A skipped job is not evidence of publication. Check the publish step itself.

Verify both SHA-256 values on PyPI, install the exact version in a fresh
environment outside the checkout, run pip check and the example. Record
the release link before starting the [application migration](vox-picta-migration.md).
If an upload partially succeeds, stop and inspect published files and hashes
before deciding how to recover. Rerunning the publish job is disabled.

"""Execute the reviewed Omnia protocol, or rehearse it on development data."""
import argparse
from datetime import datetime, timezone
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import traceback
import zipfile

import numpy as np
import sonivestigia

from . import omnia_evaluate as ev
from . import omnia_report as forms

ROOT = forms.ROOT
INVENTORY = ROOT/'docs/omnia-separation.md'
DEVELOPMENT_MANIFEST = '0e8709d2ace5b4aa93b783cb60dd6a1670748e22d1dad341c04d9ac2458b29ed'
INTERPRETER = 'a1252d269b1f3f2a60331194e5344ebb994a667afde0c29d3ad0da539717b9d4'
ENVIRONMENT = dict(PYTHONNOUSERSITE='1', PYTHONHASHSEED='0',
                   OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1', OMP_NUM_THREADS='1')


def checked_bytes(path, expected):
    data = path.read_bytes()
    if ev.digest(data) != expected:
        raise ValueError(f'digest mismatch: {path}')
    return data


def verify_candidate(candidate, config):
    if (platform.python_version(), np.__version__, platform.platform()) != (
            config['python'], config['numpy'], config['platform']):
        raise ValueError('unexpected numerical environment')
    if any(os.environ.get(k) != v for k, v in ENVIRONMENT.items()) or os.environ.get('PYTHONPATH'):
        raise ValueError('unexpected environment variables')
    if type(np.random.default_rng(0).bit_generator).__name__ != config['rng']:
        raise ValueError('unexpected RNG')
    checked_bytes(Path(sys.executable), INTERPRETER)
    lock = ROOT/'docs/p0-0.2.0-macos-arm64.lock'
    for line in checked_bytes(lock, config['lock_sha256']).decode().splitlines():
        name, version = line.split()[0].split('==')
        if metadata.version(name) != version:
            raise ValueError(f'unexpected installed version: {name}')
    if metadata.version('sonivestigia') != '0.2.0' or sys.prefix == sys.base_prefix:
        raise ValueError('expected installed 0.2.0 candidate in a virtual environment')
    wheel = candidate/'artifacts/sonivestigia-0.2.0-py3-none-any.whl'
    checked_bytes(wheel, config['wheel_sha256'])
    package = Path(sonivestigia.__file__).resolve().parent
    if not package.is_relative_to(Path(sys.prefix).resolve()):
        raise ValueError('candidate imported outside the virtual environment')
    with zipfile.ZipFile(wheel) as archive:
        members = {name for name in archive.namelist()
                   if name.startswith('sonivestigia/') and name.endswith('.py')}
        installed = {'sonivestigia/' + p.relative_to(package).as_posix()
                     for p in package.rglob('*.py')}
        if members != installed or any(archive.read(name) != (package.parent/name).read_bytes()
                                       for name in members):
            raise ValueError('installed package differs from candidate wheel')
    check = subprocess.run([sys.executable, '-m', 'pip', 'check'], check=True,
                           capture_output=True, text=True)
    return dict(interpreter_sha256=INTERPRETER, package=str(package),
                verified_python_members=len(members), pip_check=check.stdout.strip(),
                environment=ENVIRONMENT)


def reject_overlap(rows, excluded):
    for field in ('group', 'sha256'):
        if {row[field] for row in rows} & {row[field] for row in excluded}:
            raise ValueError(f'excluded source overlap: {field}')


def validate_authorization(path, directory, config_sha, inventory_sha, template_sha):
    if path is None:
        raise ValueError('explicit independent authorization record required')
    approval = json.loads(path.read_bytes())
    expected = dict(run_id=directory.name, configuration_sha256=config_sha,
                    inventory_sha256=inventory_sha, template_sha256=template_sha)
    if any(approval.get(key) != value for key, value in expected.items()):
        raise ValueError('authorization does not match this run and frozen configuration')
    for key in ('approved_at_utc', 'reviewer', 'approval_reference'):
        if not isinstance(approval.get(key), str) or not approval[key].strip():
            raise ValueError(f'missing authorization field: {key}')
    return approval


def run(directory, candidate, split, authorization=None):
    if split is ev.Split.INDEPENDENT and authorization is None:
        raise ValueError('explicit independent authorization record required')
    if split is ev.Split.DEVELOPMENT and authorization is not None:
        raise ValueError('development rehearsal does not use independent authorization')
    config = forms.configuration(split)
    blank = forms.render(ev.Split.INDEPENDENT).encode()
    template = checked_bytes(ROOT/'docs/omnia-report.md', ev.digest(blank))
    inventory = INVENTORY.read_bytes()
    excluded = checked_bytes(candidate/'development/manifest.json', DEVELOPMENT_MANIFEST)
    excluded_rows = json.loads(excluded)
    ev.validate(excluded_rows)
    environment = verify_candidate(candidate, config)

    directory.mkdir()
    record_path = directory/'run-record.json'
    record = dict(run_id=directory.name, utc=datetime.now(timezone.utc).isoformat(),
                  command=sys.orig_argv,
                  cwd=str(Path.cwd()), split=config['split'], status='preflight', **environment)
    try:
        config_sha = ev.save(directory/'configuration.json', config)
        inventory_sha = ev.digest(inventory)
        template_sha = ev.digest(template)
        record.update(configuration_sha256=config_sha, inventory_sha256=inventory_sha,
                      template_sha256=template_sha, exclusion_manifest_sha256=DEVELOPMENT_MANIFEST)
        (directory/'source-inventory.md').write_bytes(inventory)
        (directory/'blank-report.md').write_bytes(template)
        (directory/'excluded-development.json').write_bytes(excluded)
        if split is ev.Split.INDEPENDENT:
            record['authorization'] = validate_authorization(
                authorization, directory, config_sha, inventory_sha, template_sha)
        ev.save(record_path, record)

        def before_scoring(rows, manifest):
            if split is ev.Split.INDEPENDENT:
                reject_overlap(rows, excluded_rows)
                record['separation'] = 'disjoint'
            else:
                if manifest != DEVELOPMENT_MANIFEST:
                    raise ValueError('development manifest changed')
                record['separation'] = 'exact development replay'
            record.update(manifest_sha256=manifest, status='scoring')
            ev.save(record_path, record)

        passed = ev.run(directory/'data', split=split, before_scoring=before_scoring,
                        archive_pcm=True)
        verified = forms.verified_report(directory/'data', split)
        preview = forms.render(split, verified).encode()
        (directory/'report.md').write_bytes(preview)
        record.update(status=verified['decision']['status'],
                      predictions_sha256=verified['predictions'],
                      report_sha256=ev.digest((directory/'data/report.json').read_bytes()),
                      rendered_report_sha256=ev.digest(preview))
        ev.save(record_path, record)
        return passed
    except (Exception, KeyboardInterrupt):
        (directory/'error.log').write_text(traceback.format_exc(), encoding='utf-8')
        record['status'] = 'invalid'
        ev.save(record_path, record)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--development', action='store_true')
    mode.add_argument('--independent', action='store_true')
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--authorization', type=Path)
    parser.add_argument('directory', type=Path, help='new output directory')
    args = parser.parse_args()
    split = ev.Split.DEVELOPMENT if args.development else ev.Split.INDEPENDENT
    raise SystemExit(0 if run(args.directory, args.candidate, split, args.authorization) else 1)

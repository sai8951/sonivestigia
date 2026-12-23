"""Build an empty independent form or verify and render a development rehearsal."""
import argparse
import json
from pathlib import Path

from . import omnia_evaluate as ev

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    'docs/omnia-evaluation.md': 'b3b4e43ca1cc953b4375d149aa6df79935e4e2cafa67ffcc8f8b9440ff7bf523',
    'benchmarks/windows.py': '0c91423a7b654fd4ee6f333f0118d0754a93373dda101ec62343ddc46c57028b',
    'benchmarks/omnia_evaluate.py': 'bd85eab89fafe3cb93c8f9dc856c6b9ae2868a0125f279324559e044a1bce151',
    'benchmarks/omnia_run.py': 'ef86126962f9c217a4249b439d62d4cae22a7e801b7ed8e134a78741134482f6',
}
WHEEL = 'ae31c59c7a652fff7acfc5429fac6897b5fc5a3001d3af627ee0295567ff8daf'
LOCK = 'fafdc25b1baa303a1e004f1203c77d6217b33d3ce4a7e081bdfe9b6a75508576'


def configuration(split):
    for name, checksum in PINS.items():
        if ev.digest((ROOT/name).read_bytes()) != checksum:
            raise ValueError(f'changed protocol or code: {name}')
    return dict(split=split.name.lower(), seeds=list(split.value),
                rates=list(ev.RATES), families=list(ev.FAMILIES), beds=list(ev.BEDS),
                controls=list(ev.CONTROLS), duration_s=10, starts_per_positive=18,
                dtype='<f4', group='seed', outputs=None, api='omnia.analyze',
                analysis_hz=22050, hop=256, spectrum=1024, rise=512,
                history_hops=43, threshold_exclusive=5, suppression_hops=4,
                lookahead_hops=1, ticks_per_second=ev.CLOCK, match_ms=25,
                limits=dict(min_f1=.90, min_family_recall=.80,
                            max_median_ms=12, max_control_fp_min=1),
                candidate='43b20e115b41a9822d1c59888b3faff8241d284f',
                wheel_sha256=WHEEL, lock_sha256=LOCK, pins=PINS,
                python='3.13.18', numpy='2.5.5', rng='PCG64',
                platform='macOS-27.2.1-arm64-arm-64bit-Mach-O',
                excluded=['other splits and derivatives', 'stress probes',
                          'recordings and derivatives', 'parameter searches'])


def verified_report(folder, split):
    config = configuration(split)
    saved = json.loads((folder/'report.json').read_bytes())
    for key in ('split', 'python', 'numpy', 'platform'):
        if saved[key] != config[key]:
            raise ValueError(f'unexpected {key}')
    if (saved['runner'] != PINS['benchmarks/omnia_evaluate.py']
            or saved['ticks_per_second'] != ev.CLOCK):
        raise ValueError('unexpected scorer or clock')
    data = (folder/'predictions.json').read_bytes()
    if ev.digest(data) != saved['predictions']:
        raise ValueError('prediction digest mismatch')
    calculated = ev.report(json.loads(data), folder/'manifest.json', saved['manifest'], split=split)
    for key, value in calculated.items():
        if json.dumps(saved[key], sort_keys=True) != json.dumps(value, sort_keys=True, allow_nan=False):
            raise ValueError(f'inconsistent {key}')
    return saved


def verified_development(folder):
    return verified_report(folder, ev.Split.DEVELOPMENT)


def render(split, report=None):
    if report is not None and report['split'] != split.name.lower():
        raise ValueError('wrong split')
    config = configuration(split)
    status = 'UNRUN' if report is None else report['decision']['status'].upper()
    lines = [
        f"# Omnia 0.2.0 · {split.name} · {status}", '',
        '[README](../README.md#documentation) · [Protocol](omnia-evaluation.md) · '
        '[Entry checks](release-0.2.0.md#independent-evaluation-entry-conditions)', '',
        'Complete the entry checks before opening the split. Fill results only after the run.',
        'A numerical verdict alone cannot authorize a release.', '',
        '## Fixed configuration', '', '```json', json.dumps(config, sort_keys=True, indent=2), '```', '',
        '## Run record', '',
        '- UTC date, run ID, operator and reviewer — [pending]',
        '- Candidate, installed files, environment and pin verification — [pending]',
        '- Harness revision, configuration and template hashes, exact command — [pending]',
        '- Compatibility, physical, streaming and rehearsal evidence — [pending]',
        '- Source inventory, prior runs, overlap audit and exclusions — [pending]',
        '- Listening deferral and limits on accuracy claims — [pending]',
        '- Authorization reference, scope and date — [pending]',
        '', '## Evidence after execution', '',
        '- Input manifest SHA-256 — ' + (report['manifest'] if report else '[pending]'),
        '- Prediction SHA-256 — ' + (report['predictions'] if report else '[pending]'),
        '- Report digest, log location, interruptions and deviations — [pending]', '',
        '## Inclusive gates', '',
        '| Criterion | Cutoff | Counts or matched n | Value | Verdict | Reviewer |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    def fmt(x):
        if x is None:
            return 'N/A'
        return f'{x:.6f}' if isinstance(x, float) else str(x)

    def gate(key, label, cutoff, counts, value):
        if report is None:
            return f'| {label} | {cutoff} | [pending] | [pending] | [pending] | [pending] |'
        checks = report['decision'].get('checks', {})
        verdict = 'invalid' if key not in checks else ('pass' if checks[key] else 'fail')
        return f'| {label} | {cutoff} | {counts} | {fmt(value)} | {verdict} | [pending] |'

    pos = report['positive'] if report else {}
    neg = report['negative'] if report else {}
    tp = pos.get('tp', 0)
    denom = 2*tp + pos.get('fp', 0) + pos.get('fn', 0)
    lines.append(gate('f1', 'Pooled F1', '≥ 0.90', f'{2*tp}/{denom}', pos.get('f1')))
    for f in ev.FAMILIES:
        row = report['families'][f] if report else {}
        lines.append(gate(f, f'{f} recall', '≥ 0.80',
                          f"{row.get('tp')}/{row.get('references')}", row.get('recall')))
    lines.append(gate('timing', 'Median absolute error', '≤ 12 ms', tp, pos.get('median_ms')))
    lines.append(gate('controls', 'Control FP/min', '≤ 1',
                      f"{neg.get('fp')} / {neg.get('seconds', 0)/60:g} min", neg.get('fp_min')))

    cells = {tuple(c['condition']): c for c in report['cells']} if report else {}
    for negative in (False, True):
        names = ev.CONTROLS if negative else ev.FAMILIES
        beds = ('negative',) if negative else ev.BEDS
        fields = ('clips seconds fp fp_min' if negative else
                  'clips references tp fp fn precision recall f1 bias_ms median_ms p95_ms').split()
        title = 'Controls' if negative else 'Isolated attacks'
        lines.extend(['', '## ' + title, '', '| Hz | Kind | Bed | ' + ' | '.join(fields) + ' |',
                      '| ' + '--- | '*(3+len(fields))])
        for rate in (*ev.RATES, 'All'):
            for kind in (*names, 'Pooled') if rate == 'All' else names:
                for bed in (('All',) if rate == 'All' else beds):
                    if report is None:
                        values = ['[pending]'] * len(fields)
                    else:
                        if rate != 'All':
                            row = cells[rate, kind, bed]
                        elif kind == 'Pooled':
                            row = neg if negative else pos
                        else:
                            row = report['controls' if negative else 'families'][kind]
                        values = [fmt(row[k]) for k in fields]
                    lines.append(f'| {rate} | {kind} | {bed} | ' + ' | '.join(values) + ' |')
    lines.extend(['', '## Review and disposition', '',
                  'Decisions use unrounded values. Decimal measurements are shown to six places.',
                  'Bed 20 and 10 denote positive SNR in dB. Bias is the signed median.',
                  'Median and p95 use absolute errors on matched attacks only.', '',
                  '- Coverage, failed conditions, timing disagreements and missing values — [pending]',
                  '- [Development baseline](omnia-validation.md) comparison — [pending]',
                  '- [Low frequencies](omnia-low-frequency.md) and [mixtures](omnia-periodic.md) outside gates — [pending]',
                  '- Evidence validity, pass/fail/invalid, reviewer and decision date — [pending]',
                  '- Release hold or next review, deviations and split retirement — [pending]'])
    return '\n'.join(line.rstrip() for line in lines) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--blank', action='store_true', help='print the unfilled independent form')
    mode.add_argument('--development', type=Path, help='verify existing rehearsal results')
    args = parser.parse_args()
    if args.blank:
        print(render(ev.Split.INDEPENDENT), end='')
    else:
        print(render(ev.Split.DEVELOPMENT, verified_development(args.development)), end='')

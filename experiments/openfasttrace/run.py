#!/usr/bin/env python3
"""Finite mutation test driver, NOT a traceability engine or OFT adapter.
Only copies fixtures, changes selected bytes, invokes native tools and asserts
observed diagnostics. Every OFT link/status is produced by OFT itself.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUT = Path('output')
OUT.mkdir(exist_ok=True)
JAVA = os.environ.get('JAVA', '.tools/jre/bin/java')
OFT = [JAVA, '-jar', '.tools/openfasttrace-4.10.0.jar']
receipts = []

def command(label, args, expected=0):
    p = subprocess.run(args, text=True, capture_output=True)
    entry = dict(label=label, command=args, exit=p.returncode,
                 stdout=p.stdout, stderr=p.stderr)
    receipts.append(entry)
    (OUT / 'commands.json').write_text(json.dumps(receipts, indent=2) + '\n')
    assert p.returncode == expected, entry
    return p.stdout

def fixture(name):
    dest = OUT / 'cases' / name
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree('artifacts', dest)
    return dest

def change(path, old, new):
    text = path.read_text()
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new))

def trace(label, path, full=False, expected=0):
    args = OFT + ['trace', '-c', 'BLACK_AND_WHITE', '-v', 'ALL']
    if not full:
        args += ['-a', 'req,rule,scn']
    result = command(label, args + [str(path)], expected)
    (OUT / f'{label}.txt').write_text(result)
    return result

command('java', [JAVA, '-version'])
command('oft-help', OFT + ['help'])
command('python', ['python3', '--version'])
command('node', ['node', '--version'])
command('npm', ['npm', '--version'])
command('git', ['git', '--version'])
command('quint-version', ['node_modules/.bin/quint', '--version'])
command('dependencies', ['npm', 'ls', '--all', '--json'])
command('gherkin-syntax', ['node', 'check-gherkin.cjs', 'artifacts/capabilities.feature'])
command('quint-typecheck', ['node_modules/.bin/quint', 'typecheck', 'artifacts/capabilities.qnt'])
# Confirm actual CLI spelling, rather than silently relying on misleading help text.
command('cli-lowercase-probe', OFT + ['trace', '-c', 'black-and-white', 'artifacts'], 2)
base = trace('baseline-supported', Path('artifacts'))
full = trace('baseline-full', Path('artifacts'), full=True, expected=1)
assert '7 total' in base and '3 direct, 1 transitive defects' in full
empty_model = command('quint-direct-import', OFT + ['convert', '-s', 'artifacts/capabilities.qnt'])
assert len(ET.fromstring(empty_model)) == 0

# TC-01/02: native report and native machine-readable export, both directions.
html = command('TC-01-02-html', OFT + ['trace', '-a', 'req,rule,scn', '-o', 'html',
               '-f', 'output/navigation.html', 'artifacts'])
xml = command('TC-01-02-origins', OFT + ['convert', '-s', 'artifacts'])
ET.fromstring(xml)
(OUT / 'origins.xml').write_text(xml)
assert '[covered shallow  ] ← scn~intersection~1' in base
assert '[covers           ] → rule~RN-009~1' in base
report = (OUT / 'navigation.html').read_text()
rule_section = report.split('id="rule~RN-009~1"', 1)[1].split('</section>', 1)[0]
scenario_section = report.split('id="scn~intersection~1"', 1)[1].split('</section>', 1)[0]
assert 'href="#scn~intersection~1"' in rule_section
assert 'href="#rule~RN-009~1"' in scenario_section
assert 'artifacts/capabilities.feature:5' in rule_section
assert 'artifacts/functional.md:18' in scenario_section

p = fixture('TC-03')
change(p/'functional.md', 'Compose and suspend capabilities hierarchically.',
       'Compose capabilities without hierarchical suspension. (INTENTIONAL MUTANT)')
r = trace('TC-03', p)
assert 'ok - 7 total' in r

p = fixture('TC-04')
change(p/'functional.md', '`req~RF-014~1`', '`req~RF-014~2`')
change(p/'functional.md', 'Compose and suspend capabilities hierarchically.',
       'Compose capabilities without hierarchical suspension. (INTENTIONAL MUTANT)')
r = trace('TC-04', p, expected=1)
assert 'outdated' in r

p = fixture('TC-05')
change(p/'capabilities.qnt', 'local.intersect(parentEffective)', 'local.union(parentEffective)')
command('TC-05-typecheck', ['node_modules/.bin/quint', 'typecheck', str(p/'capabilities.qnt')])
assert trace('TC-05-supported', p) == base
assert trace('TC-05-full', p, full=True, expected=1) == full

p = fixture('TC-06')
change(p/'capabilities.qnt', 'local.intersect(parentEffective)', 'local.union(parentEffective)')
change(p/'capabilities.qnt', 'mdl~capability-intersection~1', 'mdl~capability-intersection~2')
assert trace('TC-06-full', p, full=True, expected=1) == full
# Native structured leaf revision support is distinct from Quint support.
p = fixture('TC-06-gherkin-control')
change(p/'capabilities.feature', '@id:scn~intersection~1', '@id:scn~intersection~2')
r = trace('TC-06-gherkin-control', p)
assert 'scn~intersection~2' in r and 'ok - 7 total' in r

p = fixture('TC-07')
change(p/'functional.md', 'Compose and suspend capabilities hierarchically.',
       'Compose capabilities without hierarchical suspension. (INTENTIONAL MUTANT)')
change(p/'capabilities.qnt', 'local.intersect(parentEffective)', 'local.union(parentEffective)')
# Replace only the first matching step (two scenarios share the original wording).
f = p/'capabilities.feature'
f.write_text(f.read_text().replace('Then Map is not effective at the descendant',
                                  'Then Map is effective at the descendant', 1))
r = trace('TC-07-supported', p)
assert 'ok - 7 total' in r
trace('TC-07-full', p, full=True, expected=1)

p = fixture('TC-08')
f = p/'functional.md'
text = f.read_text()
start, end = text.index('## RF-014'), text.index('## RN-009')
f.write_text(text[:start] + text[end:])
r = trace('TC-08', p, expected=1)
assert 'orphaned' in r

p = fixture('TC-09')
with (p/'capabilities.feature').open('a') as f:
    f.write('\n  @id:scn~no-origin~1\n  Scenario: Unjustified specification element\n'
            '    Given an experimental fixture\n    Then no functional origin is declared\n')
r = trace('TC-09', p)
assert 'scn~no-origin~1' in r and 'ok - 8 total' in r
# Unannotated elements are also invisible, not automatically treated as gaps.
with (p/'capabilities.feature').open('a') as f:
    f.write('\n  Scenario: No identifier\n    Given an experimental fixture\n'
            '    Then no identifier is declared\n')
r = trace('TC-09-unannotated', p)
assert 'ok - 8 total' in r

p = fixture('TC-10')
(p/'moved').mkdir()
for old, new in [('functional.md', 'requirements-renamed.md'),
                 ('capabilities.feature', 'behavior-renamed.feature'),
                 ('capabilities.qnt', 'model-renamed.qnt')]:
    (p/old).rename(p/'moved'/new)
assert trace('TC-10', p) == base
assert trace('TC-10-full', p, full=True, expected=1) == full
moved = command('TC-10-origins', OFT + ['convert', '-s', str(p)])
assert 'requirements-renamed.md' in moved and 'behavior-renamed.feature' in moved

# TC-11 is the baseline graph itself, not a duplicated mapping document.
r = trace('TC-11', Path('artifacts'))
assert '[covered shallow  ] ← scn~intersection~1' in r
assert '[covered shallow  ] ← scn~suspend~1' in r
assert '[covers           ] → rule~RN-010~1' in r

p = fixture('TC-12')
change(p/'functional.md', '`rule~RN-009~1`', '`rule~RN-009~2`')
r = trace('TC-12', p, expected=1)
assert 'not ok (transitive)' in r and 'outdated' in r
print(f'{len(receipts)} commands checked; observed limitations retained. See output/commands.json.')

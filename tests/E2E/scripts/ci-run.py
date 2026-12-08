# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from ci_common import (
    DEVELOPMENT_SUITE,
    ROOT,
    private_dir,
    redact,
    report_dir,
    write_private,
    write_report,
)


def validate_report(path, expected, cli_exit):
    if cli_exit:
        msg = 'The CLI returned a failure; a report cannot override its exit status.'
        raise ValueError(msg)
    root = ET.parse(path).getroot()
    suites = list(root.iter('testsuite'))
    cases = list(root.iter('testcase'))
    names = [case.get('name') for case in cases]
    if len(cases) != 8 or len(set(names)) != 8 or set(names) != set(expected):
        msg = 'JUnit must contain exactly the eight intended cases, once each.'
        raise ValueError(msg)
    for suite in suites:
        for field in ('failures', 'errors', 'skipped'):
            if int(suite.get(field, '0')) != 0:
                msg = 'JUnit contains failed, erroneous or skipped cases.'
                raise ValueError(msg)
    if any(node.tag in {'failure', 'error', 'skipped'} for node in root.iter()):
        msg = 'JUnit contains a failure, error or skip element.'
        raise ValueError(msg)
    if not suites or sum(int(suite.get('tests', '0')) for suite in suites) != 8:
        msg = 'JUnit test counts do not reconcile.'
        raise ValueError(msg)
    if any(case.get('status') != 'success' for case in cases):
        msg = 'JUnit has a non-success case status.'
        raise ValueError(msg)
    identifiers = []
    for case in cases:
        values = [node.get('value') for node in case.iter() if node.get('name') == 'testCaseUuid']
        if len(values) != 1 or not values[0]:
            msg = 'JUnit case identity is missing or ambiguous.'
            raise ValueError(msg)
        identifiers.extend(values)
    if len(set(identifiers)) != 8:
        msg = 'JUnit case identities are duplicated.'
        raise ValueError(msg)
    return {'tests': 8, 'failures': 0, 'errors': 0, 'skipped': 0}


def suite_idle(suite, token, opener=urllib.request.urlopen):
    request = urllib.request.Request('https://app.testrigor.com/api/v1/apps/' + suite + '/status',
                                     headers={'auth-token': token, 'Accept': 'application/json', 'User-Agent': 'odoo-e2e-ci/1.0'})
    try:
        with opener(request, timeout=30) as response:
            status = response.status
            body = json.load(response)
    except urllib.error.HTTPError as error:
        status = error.code
        try:
            body = json.load(error)
        finally:
            error.close()
    # CLI 3.0.0: 227 new, 228 running; 200 finished, 229 canceled, 230 failed.
    # Unknown/unauthorized/network states fail closed. This is not an atomic global lock.
    details = str(body.get('detailsUrl', ''))
    valid_details = re.fullmatch(r'https://app\.testrigor\.com/(?:test-suites|suites)/' + re.escape(suite) + r'/runs/[A-Za-z0-9_-]+', details) is not None
    if status not in {200, 229, 230} or body.get('type') != 'WebDesktopChrome' or not valid_details:
        msg = 'Remote suite is busy or idle status could not be established; no run was launched.'
        raise ValueError(msg)


def run():
    suite = os.environ.get('TESTRIGOR_SUITE_ID', '')
    token = os.environ.get('TESTRIGOR_API_KEY', '')
    if not token.strip() or not re.fullmatch(r'[A-Za-z0-9_-]{8,100}', suite) or (suite == DEVELOPMENT_SUITE and os.environ.get('E2E_ALLOW_EXISTING_SUITE') != 'true'):
        msg = 'A dedicated CI suite and token are required.'
        raise ValueError(msg)
    if not os.environ.get('TR_BRANCH', '').startswith('ci-') or os.environ.get('TR_COMMIT') != os.environ['SOURCE_SHA']:
        msg = 'Explicit isolated CI branch and source commit context are required.'
        raise ValueError(msg)
    expected = sorted(path.stem for path in (ROOT / 'tests/E2E/test-cases').glob('*.yaml'))
    if len(expected) != 8:
        msg = 'Expected exactly eight source cases.'
        raise ValueError(msg)
    state = private_dir()
    report = state / 'junit.xml'
    report.unlink(missing_ok=True)
    write_private('ci-settings.json', {
        'maximumNumerOfRetries': 0, 'maximumNumberOfPreviousClickRetries': 0, 'useParallelCombinator': False,
    })
    cli = Path(os.environ['RUNNER_TEMP']) / 'testrigor-cli/node_modules/@testrigor/testrigor-cli/bin/run'
    node_version = subprocess.check_output(['node', '--version'], text=True).strip()
    cli_version = subprocess.check_output(['node', str(cli), '--version'], text=True).strip()
    if node_version != 'v22.15.0' or not cli_version.startswith('@testrigor/testrigor-cli/3.0.0 '):
        msg = 'Installed runtime or CLI differs from the verified version.'
        raise ValueError(msg)
    suite_idle(suite, token)
    command = [
        'node', str(cli), 'test-suite', 'run', suite,
        '--localhost', '--url', 'http://localhost:18069/web/login',
        '--branch', os.environ['TR_BRANCH'], '--commit', os.environ['TR_COMMIT'],
        '--test-cases-path', 'tests/E2E/test-cases/*.yaml', '--rules-path', 'tests/E2E/rules/*.yaml',
        '--variables-path', str(state / 'ci-variables.json'), '--settings-path', str(state / 'ci-settings.json'),
        '--junit-report-save-path', str(report),
    ]
    # No authoritative mutation flag, labels, exclusions, async dispatch or credentials in argv.
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    output = redact(result.stdout + '\n' + result.stderr)
    (report_dir() / 'cli.log').write_text(output, encoding='utf-8')
    urls = set(re.findall(r'https://app\.testrigor\.com/test-suites/' + re.escape(suite) + r'/runs/([A-Za-z0-9_-]+)', output))
    summary = {
        'cli_exit': result.returncode, 'source_sha': os.environ['SOURCE_SHA'], 'source_ref': os.environ['SOURCE_REF'],
        'harness_sha': os.environ['HARNESS_SHA'], 'execution_branch': os.environ['TR_BRANCH'],
        'cli_version': '3.0.0', 'node_version': '22.15.0', 'root_sync': False,
        'run_id': next(iter(urls)) if len(urls) == 1 else None,
    }
    write_report('execution.json', summary)
    if report.exists():
        (report_dir() / 'junit.xml').write_text(redact(report.read_text(encoding='utf-8')), encoding='utf-8')
    if result.returncode:
        return result.returncode if 0 < result.returncode < 256 else 1
    if len(urls) != 1:
        msg = 'CLI output did not identify one unique run.'
        raise ValueError(msg)
    summary['junit'] = validate_report(report, expected, result.returncode)
    write_report('execution.json', summary)
    print('Eight E2E cases passed; fresh JUnit reconciled. See sanitized execution artifact.')  # noqa: T201
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(run())
    except (OSError, ValueError, ET.ParseError) as error:
        print(redact(str(error)), file=sys.stderr)  # noqa: T201
        raise SystemExit(1) from None

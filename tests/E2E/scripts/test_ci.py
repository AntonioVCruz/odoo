# Part of Odoo. See LICENSE file for full copyright and licensing details.
import copy
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import ci_common

SPEC = importlib.util.spec_from_file_location('ci_run', Path(__file__).with_name('ci-run.py'))
ci_run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ci_run)


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        state = self.directory / 'private'
        state.mkdir()
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, {'ODOO_E2E_STATE_DIR': str(state), 'ODOO_E2E_REPORT_DIR': str(self.directory / 'reports')}).start()
        self.names = [f'TC-{number:02} fixture' for number in range(1, 9)]
        self.report = self.directory / 'junit.xml'
        self.tree = ET.Element('testsuites', tests='8')
        suite = ET.SubElement(self.tree, 'testsuite', tests='8', failures='0')
        for number, name in enumerate(self.names):
            case = ET.SubElement(suite, 'testcase', name=name, status='success')
            properties = ET.SubElement(case, 'properties')
            ET.SubElement(properties, 'properties', name='testCaseUuid', value=f'uuid-{number}')

    def save(self, tree=None):
        ET.ElementTree(self.tree if tree is None else tree).write(self.report, encoding='utf-8')

    def test_positive_and_failure_report_fixtures(self):
        self.save()
        self.assertEqual(ci_run.validate_report(self.report, self.names, 0)['tests'], 8)
        for kind in ('missing_case', 'extra_case', 'duplicate_name', 'failed', 'skipped', 'bad_count', 'missing_uuid', 'duplicate_uuid', 'non_success'):
            with self.subTest(kind=kind):
                tree = copy.deepcopy(self.tree)
                suite = tree.find('testsuite')
                cases = suite.findall('testcase')
                if kind == 'missing_case':
                    suite.remove(cases[0])
                elif kind == 'extra_case':
                    suite.append(copy.deepcopy(cases[0]))
                elif kind == 'duplicate_name':
                    cases[0].set('name', cases[1].get('name'))
                elif kind == 'failed':
                    ET.SubElement(cases[0], 'failure')
                elif kind == 'skipped':
                    suite.set('skipped', '1')
                elif kind == 'bad_count':
                    suite.set('tests', '0')
                elif kind == 'missing_uuid':
                    cases[0].remove(cases[0].find('properties'))
                elif kind == 'duplicate_uuid':
                    cases[0].find('properties/properties').set('value', 'uuid-1')
                else:
                    cases[0].set('status', 'failed')
                self.save(tree)
                with self.assertRaises(ValueError):
                    ci_run.validate_report(self.report, self.names, 0)

    def test_exit_and_missing_malformed_report(self):
        self.save()
        with self.assertRaises(ValueError):
            ci_run.validate_report(self.report, self.names, 1)
        self.report.unlink()
        with self.assertRaises(FileNotFoundError):
            ci_run.validate_report(self.report, self.names, 0)
        self.report.write_text('<bad', encoding='utf-8')
        with self.assertRaises(ET.ParseError):
            ci_run.validate_report(self.report, self.names, 0)

    def test_status_fails_closed(self):
        for status in (200, 227, 228, 229, 230, 401, 403, 429, 500):
            def opener(request, timeout, status=status):
                content = json.dumps({'type': 'WebDesktopChrome', 'detailsUrl': 'https://app.testrigor.com/test-suites/fixture-suite/runs/fixture-run'}).encode()
                if status != 200:
                    raise urllib.error.HTTPError(request.full_url, status, 'fixture', {}, io.BytesIO(content))
                response = unittest.mock.MagicMock()
                response.__enter__.return_value.status = status
                response.__enter__.return_value.read.return_value = content
                return response
            if status in {200, 229, 230}:
                ci_run.suite_idle('fixture-suite', 'fixture-token', opener)
            else:
                with self.assertRaises(ValueError):
                    ci_run.suite_idle('fixture-suite', 'fixture-token', opener)
        with self.assertRaises(urllib.error.URLError):
            ci_run.suite_idle('fixture-suite', 'fixture-token', unittest.mock.Mock(side_effect=urllib.error.URLError('offline')))
        # Live API returns /suites/ while CLI output uses /test-suites/.
        response = unittest.mock.MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.read.return_value = b'{"type":"WebDesktopChrome","detailsUrl":"https://app.testrigor.com/suites/fixture-suite/runs/fixture-run"}'
        ci_run.suite_idle('fixture-suite', 'fixture-token', unittest.mock.Mock(return_value=response))
        for body in (b'<html>OK</html>', b'{}', b'{"type":"WebDesktopChrome","detailsUrl":"https://wrong.example"}'):
            response = unittest.mock.MagicMock()
            response.__enter__.return_value.status = 200
            response.__enter__.return_value.read.return_value = body
            with self.assertRaises(ValueError):
                ci_run.suite_idle('fixture-suite', 'fixture-token', unittest.mock.Mock(return_value=response))

    def test_secret_redaction_and_artifact_separation(self):
        ci_common.write_private('bootstrap.json', {'runner_password': 'secret-fixture-value'})
        ci_common.write_private('ci-variables.json', {'e2e_username': 'synthetic-login', 'e2e_password': 'cloud-pass-fixture'})
        with patch.dict(os.environ, {'TESTRIGOR_API_KEY': 'api-fixture-token'}):
            self.assertEqual(ci_common.redact('secret-fixture-value synthetic-login cloud-pass-fixture api-fixture-token'), '[REDACTED] [REDACTED] [REDACTED] [REDACTED]')
        with patch.dict(os.environ, {'ODOO_E2E_REPORT_DIR': str(ci_common.private_dir() / 'reports')}):
            with self.assertRaises(ValueError):
                ci_common.report_dir()

    def test_real_gate_configuration_matrix(self):
        workflow = (ci_common.ROOT / '.github/workflows/e2e-tests.yml').read_text(encoding='utf-8')
        script = textwrap.dedent(re.search(r"          python3 - <<'PY'\n(.*?)\n          PY", workflow, re.DOTALL).group(1))
        baseline = {'E2E_REQUESTED': 'true', 'E2E_ENABLED': 'true', 'E2E_SUITE': 'dedicated-fixture-suite', 'E2E_TOKEN': 'fixture-token'}
        fixtures = [({}, True), ({'E2E_REQUESTED': 'false'}, False), ({'E2E_ENABLED': ''}, False),
                    ({'E2E_SUITE': ''}, False), ({'E2E_TOKEN': ''}, False), ({'E2E_TOKEN': '  '}, False),
                    ({'E2E_SUITE': 'bad/../suite'}, False), ({'E2E_SUITE': 'short'}, False),
                    ({'E2E_SUITE': 'Another_CI-2026'}, True)]
        for number, (changes, expected) in enumerate(fixtures):
            output = self.directory / f'gate-{number}.txt'
            result = subprocess.run([sys.executable, '-c', script], env={**os.environ, **baseline, **changes, 'GITHUB_OUTPUT': str(output)}, text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(output.read_text(encoding='utf-8').strip(), f'ready={str(expected).lower()}')
            self.assertNotIn('fixture-token', result.stdout + result.stderr)

    def test_invalid_configuration_stops_before_dispatch(self):
        for suite, token in (('', 'fixture-token'), ('bad/../suite', 'fixture-token'), ('fixture-suite', ''), ('fixture-suite', '  ')):
            with self.subTest(suite=suite, token=bool(token.strip())), \
                    patch.dict(os.environ, {'TESTRIGOR_SUITE_ID': suite, 'TESTRIGOR_API_KEY': token}), \
                    patch.object(ci_run, 'suite_idle') as probe, patch.object(ci_run.subprocess, 'run') as execute:
                with self.assertRaises(ValueError):
                    ci_run.run()
                probe.assert_not_called()
                execute.assert_not_called()

    def test_run_preserves_exit_and_rejects_stale_report(self):
        checkout = self.directory / 'checkout'
        cases = checkout / 'tests/E2E/test-cases'
        cases.mkdir(parents=True)
        for name in self.names:
            (cases / (name + '.yaml')).write_text('customSteps: |\n  reload\n', encoding='utf-8')
        environment = {
            'TESTRIGOR_SUITE_ID': 'fixture-suite', 'TESTRIGOR_API_KEY': 'fixture-token',
            'SOURCE_SHA': 'abc123', 'SOURCE_REF': 'refs/heads/master', 'HARNESS_SHA': 'abc123',
            'TR_BRANCH': 'ci-fixture-1', 'TR_COMMIT': 'abc123', 'RUNNER_TEMP': str(self.directory),
        }
        report = ci_common.private_dir() / 'junit.xml'
        for code, fresh in ((7, True), (0, False), (0, True)):
            self.save()
            report.write_bytes(self.report.read_bytes())

            def execute(command, **kwargs):
                self.assertFalse(report.exists(), 'A stale report survived dispatch preparation.')
                self.assertNotIn('--explicit-mutations', command)
                self.assertNotIn('fixture-token', command)
                if fresh:
                    report.write_bytes(self.report.read_bytes())
                return subprocess.CompletedProcess(command, code, 'https://app.testrigor.com/test-suites/fixture-suite/runs/fixture-run', '')

            with patch.dict(os.environ, environment), patch.object(ci_run, 'ROOT', checkout), patch.object(ci_run, 'suite_idle'), \
                    patch.object(ci_run.subprocess, 'check_output', side_effect=['v22.15.0', '@testrigor/testrigor-cli/3.0.0 linux-x64 node-v22.15.0']), \
                    patch.object(ci_run.subprocess, 'run', side_effect=execute):
                if code:
                    self.assertEqual(ci_run.run(), code)
                elif not fresh:
                    with self.assertRaises(FileNotFoundError):
                        ci_run.run()
                else:
                    self.assertEqual(ci_run.run(), 0)

    @unittest.skipIf(os.name == 'nt', 'POSIX file-mode fixture; verified separately in Linux container')
    def test_private_parent_and_readable_container_mounts(self):
        spec = importlib.util.spec_from_file_location('ci_runtime', Path(__file__).with_name('ci-runtime.py'))
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        state = ci_common.private_dir()
        for name in ('bootstrap.json', 'odoo.conf', 'initdb/01-role.sql'):
            path = state / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('synthetic-fixture', encoding='utf-8')
            path.chmod(0o600)
        runtime.permissions()
        self.assertEqual(state.stat().st_mode & 0o777, 0o700)
        for name in ('bootstrap.json', 'odoo.conf', 'initdb/01-role.sql'):
            self.assertEqual((state / name).stat().st_mode & 0o777, 0o644)

    def test_destructive_cleanup_refuses_local_or_unexpected_paths(self):
        spec = importlib.util.spec_from_file_location('ci_runtime', Path(__file__).with_name('ci-runtime.py'))
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        for actions, runner in (('false', str(self.directory)), ('true', str(self.directory / 'other'))):
            with patch.dict(os.environ, {'GITHUB_ACTIONS': actions, 'RUNNER_TEMP': runner}), \
                    patch.object(runtime.subprocess, 'run') as execute, patch.object(runtime.shutil, 'rmtree') as remove:
                with self.assertRaises(ValueError):
                    runtime.destroy()
                execute.assert_not_called()
                remove.assert_not_called()


if __name__ == '__main__':
    unittest.main()

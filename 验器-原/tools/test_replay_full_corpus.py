#!/usr/bin/env python3
"""Harness unit tests only: these are NOT mathematical checker runs."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).with_name('replay_full_corpus.py')
spec = importlib.util.spec_from_file_location('full_replay', MODULE)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

LEAN = ('con-leche: accepted 52173 declarations, 5 axioms justified by the solution solution.ndjson '
        '(216571 declarations accepted) (--verified)\n' + ''.join(
            'con-leche: theorem ' + name + ' justified by the solution\n' for name in runner.TARGETS))
RUST = ''.join('theorem ' + name + ' : Type := _\n' for name in runner.TARGETS) + (
    'axiom propext {a b : Prop} : Iff a b → Eq a b\n'
    'axiom Quot.sound.{u} {α : Sort u} : Prop\n'
    'axiom Classical.choice.{u} {α : Sort u} : Nonempty α → α\n'
    'Checked 222121 declarations with no errors\n')


class VerdictTests(unittest.TestCase):
    def test_accepted_diagnostics(self):
        for engine, text in [('lean', LEAN), ('rust', RUST)]:
            self.assertEqual(runner.classify(engine, 0, text, '')['status'], 'accepted')

    def test_exit_zero_alone_is_not_acceptance(self):
        for engine in ('lean', 'rust'):
            self.assertEqual(runner.classify(engine, 0, 'Usage: checker --help', '')['status'], 'diagnostic_mismatch')

    def test_nonzero_cannot_pass_even_with_success_text(self):
        for engine, text in [('lean', LEAN), ('rust', RUST)]:
            self.assertFalse(runner.classify(engine, 1, text, '')['matches_expected'])

    def test_contradictory_failure_diagnostic_cannot_pass(self):
        self.assertFalse(runner.classify('lean', 0, LEAN, 'con-leche: invalid: type mismatch')['matches_expected'])
        self.assertFalse(runner.classify('rust', 0, RUST, 'Error: export file declares unpermitted axiom')['matches_expected'])

    def test_missing_target(self):
        text = LEAN.replace('con-leche: theorem riemannHypothesis justified by the solution\n', '')
        self.assertEqual(runner.classify('lean', 0, text, '')['status'], 'diagnostic_mismatch')

    def test_duplicate_target(self):
        text = LEAN + 'con-leche: theorem riemannHypothesis justified by the solution\n'
        self.assertFalse(runner.classify('lean', 0, text, '')['matches_expected'])

    def test_wrong_full_count(self):
        self.assertFalse(runner.classify('lean', 0, LEAN.replace('216571', '216570'), '')['matches_expected'])
        self.assertFalse(runner.classify('rust', 0, RUST.replace('222121', '222120'), '')['matches_expected'])

    def test_unverified_mode(self):
        self.assertFalse(runner.classify('lean', 0, LEAN.replace('--verified', '--trusted'), '')['matches_expected'])

    def test_skipped_axiom_or_printer_error(self):
        for problem in ['Skipping exported but unpermitted axioms', '1 pretty printer errors', 'Unable to print axioms']:
            self.assertFalse(runner.classify('rust', 0, RUST + problem, '')['matches_expected'])

    def test_extra_or_missing_axiom(self):
        for text in [RUST + 'axiom evil : True\n', RUST.replace('axiom propext {a b : Prop} : Iff a b → Eq a b\n', '')]:
            self.assertFalse(runner.classify('rust', 0, text, '')['matches_expected'])

    def test_timeout_and_resource_do_not_become_rejection(self):
        self.assertEqual(runner.classify('lean', -15, '', '', 'timeout')['status'], 'timed_out')
        self.assertEqual(runner.classify('rust', -15, '', '', 'rss_limit')['status'], 'resource_exhausted')
        self.assertEqual(runner.classify('rust', -9, '', '', oom_delta=1)['status'], 'resource_exhausted')
        self.assertEqual(runner.classify('rust', -9, '', '')['status'], 'execution_error')

    def test_unsupported_and_known_rejection(self):
        self.assertEqual(runner.classify('lean', 2, '', 'not implemented')['status'], 'unsupported')
        self.assertEqual(runner.classify('lean', 1, '', 'con-leche: invalid: type mismatch')['status'], 'rejected')
        self.assertEqual(runner.classify('rust', 101, '', 'assertion failed')['status'], 'execution_error')

    def test_memory_failure_is_not_math_verdict(self):
        self.assertEqual(runner.classify('lean', -6, '', 'out of memory')['status'], 'resource_exhausted')

    def test_cgroup_oom_is_observed_only_same_group(self):
        before = {'available': True, 'path': '/sys/fs/cgroup/job', 'memory.events': {'oom_kill': 7}}
        after = {'available': True, 'path': '/sys/fs/cgroup/job', 'memory.events': {'oom_kill': 8}}
        self.assertEqual(runner.cgroup_oom_delta(before, after), 1)
        self.assertIsNone(runner.cgroup_oom_delta(before, {'available': False}))
        changed = copy.deepcopy(after)
        changed['path'] += '2'
        self.assertIsNone(runner.cgroup_oom_delta(before, changed))

    def test_cgroup_oom_does_not_overwrite_other_verdicts(self):
        self.assertEqual(runner.classify('lean', 1, '', 'con-leche: invalid: type mismatch', oom_delta=1)['status'], 'rejected')
        self.assertEqual(runner.classify('lean', None, '', '', stopped_reason='launch_error', oom_delta=1)['status'], 'execution_error')

    def test_byte_identity_detects_equal_size_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / 'sample'
            file.write_bytes(b'abc')
            expected = runner.hash_file(file)
            self.assertEqual(runner.verify_file(file, expected), expected)
            file.write_bytes(b'abd')
            with self.assertRaises(ValueError):
                runner.verify_file(file, expected)


if __name__ == '__main__':
    unittest.main(verbosity=2)

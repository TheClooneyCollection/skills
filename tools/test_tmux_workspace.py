#!/usr/bin/env python3
"""Public CLI integration tests; every case owns an isolated tmux server."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import uuid

CLI = Path(__file__).resolve().parents[1] / 'skills/tmux-workspace/scripts/tmux-workspace'


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.socket = 'workspace-test-' + uuid.uuid4().hex
        self.env = dict(os.environ)
        self.env.pop('TMUX', None)
        self.env.pop('TMUX_PANE', None)
        self.tmux('-f', '/dev/null', 'new-session', '-d', '-s', 'main', 'exec sleep 2147483647')
        self.one = self.tmux('display-message', '-p', '-t', 'main:0', '#{window_id}')
        self.two = self.tmux('new-window', '-d', '-t', 'main:1', '-P', '-F', '#{window_id}', 'exec sleep 2147483647')

    def tearDown(self):
        subprocess.run(['tmux', '-L', self.socket, 'kill-server'], capture_output=True)

    def tmux(self, *args):
        return subprocess.check_output(['tmux', '-L', self.socket, *args], env=self.env, text=True).rstrip('\n')

    def cli(self, *args, ok=True, env=None):
        proc = subprocess.run([str(CLI), '-L', self.socket, *args], env=env or self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        return json.loads(proc.stdout) if ok else proc.stderr

    def links(self):
        return self.tmux('list-windows', '-a', '-F', '#{session_name}:#{window_index}:#{window_id}').splitlines()

    def test_apply_rerun_restore_preserves_process_options_and_all_links(self):
        self.tmux('link-window', '-s', self.two, '-t', 'main:4')
        self.tmux('new-session', '-d', '-s', 'group', '-t', 'main')
        self.tmux('set-option', '-w', '-t', self.two, '@hidden', 'true')
        self.tmux('set-option', '-p', '-t', self.two, '@agent', 'untouched')
        before = self.links()
        panes = self.tmux('list-panes', '-a', '-F', '#{pane_id}:#{pane_pid}')
        first = self.cli('apply', 'stream', '--from', 'main', '--include', self.one, '--hide', self.two)
        second = self.cli('apply', 'stream', '--from', 'main', '--include', self.one, '--hide', self.two)
        self.assertEqual(first, second)
        self.assertEqual(self.tmux('show-options', '-wqv', '-t', self.two, '@hidden'), '1')
        self.assertEqual(self.tmux('show-options', '-qv', '-t', 'tw-hold-stream', '@hidden'), '1')
        self.assertTrue(all('tw-hold-stream:' in row for row in self.links() if row.endswith(':' + self.two)))
        self.cli('restore', 'stream')
        self.assertEqual(self.links(), before)
        self.assertEqual(self.tmux('list-panes', '-a', '-F', '#{pane_id}:#{pane_pid}'), panes)
        self.assertEqual(self.tmux('show-options', '-wqv', '-t', self.two, '@hidden'), 'true')
        self.assertEqual(self.tmux('show-options', '-pqv', '-t', self.two, '@agent'), 'untouched')
        self.assertEqual(self.cli('status'), {})

    def test_invalid_requests_have_no_mutations(self):
        before = self.links()
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one, '--hide', '@9999', ok=False)
        self.cli('apply', 'main', '--from', 'main', '--include', self.one, ok=False)
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one, '--hide', self.one, ok=False)
        self.assertEqual(self.links(), before)
        self.assertEqual(self.cli('status'), {})

    def test_hide_all_keeps_group_sessions_alive_and_restores_absent_option(self):
        self.tmux('new-session', '-d', '-s', 'group', '-t', 'main')
        before = self.links()
        self.cli('hide', 'quiet', '--from', 'main', '--hide', self.one, self.two)
        self.assertEqual(self.tmux('list-sessions', '-F', '#{session_name}').splitlines(), ['group', 'main', 'tw-hold-quiet'])
        self.cli('restore', 'quiet')
        self.assertEqual(self.links(), before)
        self.assertEqual(self.tmux('show-options', '-wqv', '-t', self.one, '@hidden'), '')

    def test_conflicts_preserve_new_windows_and_relocate_restored_links(self):
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one, '--hide', self.two)
        new = self.tmux('new-window', '-d', '-t', 'main:1', '-P', '-F', '#{window_id}', 'exec sleep 2147483647')
        extra = self.tmux('new-window', '-d', '-t', 'stream:', '-P', '-F', '#{window_id}', 'exec sleep 2147483647')
        result = self.cli('restore', 'stream')
        self.assertTrue(result['relocated'])
        self.assertIn('main:1:' + new, self.links())
        self.assertTrue(any(row.startswith('main:') and row.endswith(':' + self.two) for row in self.links()))
        self.assertTrue(any(row.startswith('stream:') and row.endswith(':' + extra) for row in self.links()))
        self.assertEqual(self.tmux('show-options', '-qv', '-t', 'stream', '@tmux_workspace_owner'), '')

    def test_workspace_conflict_and_group_change_fail_before_mutation(self):
        self.cli('apply', 'first', '--from', 'main', '--include', self.one)
        before = self.links()
        self.cli('apply', 'second', '--from', 'main', '--hide', self.one, ok=False)
        self.assertEqual(self.links(), before)
        self.cli('hide', 'quiet', '--from', 'main', '--hide', self.two)
        self.tmux('new-session', '-d', '-s', 'new-group', '-t', 'main')
        before = self.links()
        self.cli('restore', 'quiet', ok=False)
        self.assertEqual(self.links(), before)

    def test_update_selection_and_create_then_hide(self):
        self.cli('create', 'stream', '--from', 'main')
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one)
        self.cli('apply', 'stream', '--from', 'main', '--include', self.two)
        selected = [r for r in self.links() if r.startswith('stream:')]
        self.assertEqual(len(selected), 1)
        self.assertTrue(selected[0].endswith(':' + self.two))
        self.cli('restore', 'stream')
        self.cli('hide', 'stream', '--from', 'main', '--hide', self.two)
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one)
        self.cli('restore', 'stream')
        self.assertEqual(self.links(), ['main:0:' + self.one, 'main:1:' + self.two])

    def test_group_restore_collision_keeps_one_replacement_link_per_group(self):
        self.tmux('new-session', '-d', '-s', 'group', '-t', 'main')
        self.cli('hide', 'quiet', '--from', 'main', '--hide', self.two)
        self.tmux('new-window', '-d', '-t', 'main:1', 'exec sleep 2147483647')
        self.cli('restore', 'quiet')
        restored = [r for r in self.links() if r.endswith(':' + self.two)]
        self.assertEqual(len(restored), 2)
        self.assertEqual(restored[0].split(':')[1], restored[1].split(':')[1])

    def test_renumbered_destination_keeps_user_added_window_during_restore(self):
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one, self.two)
        new = self.tmux('new-window', '-d', '-t', 'stream:', '-P', '-F', '#{window_id}', 'exec sleep 2147483647')
        self.tmux('set-option', '-t', 'stream', 'renumber-windows', 'on')
        self.cli('restore', 'stream')
        self.assertTrue(any(r.startswith('stream:') and r.endswith(':' + new) for r in self.links()))
        self.assertTrue(any(r.startswith('main:') and r.endswith(':' + self.two) for r in self.links()))

    def test_changed_holding_group_is_rejected_without_unlinking_hidden_window(self):
        self.cli('hide', 'quiet', '--from', 'main', '--hide', self.two)
        self.tmux('new-session', '-d', '-s', 'holding-group', '-t', 'tw-hold-quiet')
        before = self.links()
        self.cli('hide', 'quiet', '--from', 'main', '--hide', self.two, ok=False)
        self.cli('restore', 'quiet', ok=False)
        self.assertEqual(self.links(), before)

    def test_user_added_panes_in_scratch_window_survive_restore(self):
        self.cli('create', 'stream', '--from', 'main')
        new_pane = self.tmux('split-window', '-d', '-t', 'stream:', '-P', '-F', '#{pane_id}', 'exec sleep 2147483647')
        self.cli('restore', 'stream')
        self.assertIn(new_pane, self.tmux('list-panes', '-a', '-F', '#{pane_id}').splitlines())
        self.assertEqual(self.tmux('show-options', '-qv', '-t', 'stream', '@tmux_workspace_owner'), '')

    def test_wrong_server_identity_rejects_state_without_mutation(self):
        self.tmux('set-option', '-g', '@tmux_workspace_state', json.dumps({'server': 'other', 'workspaces': {}}))
        before = self.links()
        self.cli('apply', 'stream', '--from', 'main', '--include', self.one, ok=False)
        self.assertEqual(self.links(), before)

    def test_every_mutation_failure_is_recoverable_before_and_after_execution(self):
        # A wrapper injects a single interrupted boundary. Only public state and
        # live links are asserted, allowing internal command sequences to change.
        real = subprocess.check_output(['which', 'tmux'], text=True).strip()
        mutators = ['set-option', 'new-session', 'new-window', 'link-window', 'unlink-window']
        for mode in ('before', 'after'):
            for operation in ('apply', 'restore'):
                for boundary in range(1, 31):
                    with self.subTest(mode=mode, operation=operation, boundary=boundary), tempfile.TemporaryDirectory() as tmp:
                        before = self.links()
                        if operation == 'restore':
                            self.cli('apply', 'quiet', '--from', 'main', '--include', self.one, '--hide', self.two)
                        wrapper = Path(tmp) / 'tmux'
                        counter = Path(tmp) / 'count'
                        wrapper.write_text('#!/usr/bin/env python3\nimport os,sys,subprocess\nfrom pathlib import Path\n' +
                            'args=sys.argv[1:]\np=Path(' + repr(str(counter)) + ')\n' +
                            'n=int(p.read_text()) if p.exists() else 0\n' +
                            'if any(x in args for x in ' + repr(mutators) + '):\n n+=1;p.write_text(str(n))\n' +
                            ' fail=n==' + str(boundary) + '\n' +
                            ' if fail and ' + repr(mode) + '=="before": sys.exit(1)\n' +
                            ' result=subprocess.run([' + repr(real) + ']+args)\n' +
                            ' sys.exit(1 if fail else result.returncode)\n' +
                            'os.execv(' + repr(real) + ',["tmux"]+args)\n')
                        wrapper.chmod(0o755)
                        env = dict(self.env, PATH=tmp + os.pathsep + self.env['PATH'])
                        args = ['restore', 'quiet'] if operation == 'restore' else ['apply', 'quiet', '--from', 'main', '--include', self.one, '--hide', self.two]
                        result = subprocess.run([str(CLI), '-L', self.socket, *args], env=env, capture_output=True, text=True)
                        count = int(counter.read_text())
                        if result.returncode and operation == 'apply':
                            self.cli(*args)
                        if 'quiet' in self.cli('status'):
                            self.cli('restore', 'quiet')
                        self.assertEqual(self.links(), before)
                        if count < boundary:
                            break

    def test_partial_failure_can_retry_without_losing_original_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = subprocess.check_output(['which', 'tmux'], text=True).strip()
            wrapper = Path(tmp) / 'tmux'
            wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\nargs=sys.argv[1:]\nif "unlink-window" in args:\n print("injected unlink failure",file=sys.stderr);sys.exit(1)\nos.execv(' + repr(real) + ',["tmux"]+args)\n')
            wrapper.chmod(0o755)
            env = dict(self.env, PATH=tmp + os.pathsep + self.env['PATH'])
            before = self.links()
            self.cli('hide', 'quiet', '--from', 'main', '--hide', self.two, ok=False, env=env)
            state = self.cli('status', 'quiet')
            self.assertEqual(state['hidden'][self.two]['links'][0]['index'], 1)
            self.cli('hide', 'quiet', '--from', 'main', '--hide', self.two)
            self.cli('restore', 'quiet')
            self.assertEqual(self.links(), before)


if __name__ == '__main__':
    unittest.main()

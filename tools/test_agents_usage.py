"""Run agents-usage against generated Claude and Codex homes in a temporary HOME."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/agents-usage/scripts/agents-usage'
SINCE = '2026-01-01T00:00'


def write_jsonl(path, entries):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(entry) + '\n' for entry in entries))


def claude_reply(request, tokens, session='s1', cwd='/work/app'):
    return {'type': 'assistant', 'sessionId': session, 'cwd': cwd, 'requestId': request,
            'timestamp': '2026-06-01T10:00:00Z',
            'message': {'model': 'claude-test', 'usage': {
                'input_tokens': tokens, 'output_tokens': 1,
                'cache_read_input_tokens': 0, 'cache_creation_input_tokens': 0}}}


def codex_rollout(response, tokens, cached):
    return [
        {'type': 'session_meta', 'payload': {'cwd': '/work/api', 'model': 'codex-test'}},
        {'type': 'token_usage_record', 'timestamp': '2026-06-01T10:00:00Z',
         'payload': {'response_id': response, 'session_id': 'c1', 'usage': {
             'input_tokens': tokens, 'cached_input_tokens': cached, 'output_tokens': 2}}},
    ]


class AgentsUsage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = {'PATH': os.environ.get('PATH', ''), 'HOME': str(self.home), 'TZ': 'UTC'}

    def run_usage(self, *args, **env):
        result = subprocess.run([sys.executable, str(SCRIPT), '--since', SINCE, *args],
                                env={**self.env, **env}, capture_output=True, text=True, check=True)
        return result.stdout

    def test_counts_each_claude_request_once_and_names_agents(self):
        message = {'type': 'user', 'sessionId': 's1', 'timestamp': '2026-06-01T09:59:00Z',
                   'message': {'content': '[request from boss to app-main via tmux-ask] hi'}}
        reply = claude_reply('r1', 10)
        write_jsonl(self.home / '.claude/projects/p/s1.jsonl', [message, reply, reply])

        out = self.run_usage('--by', 'agent')

        self.assertIn('app-main  /work/app', out)
        self.assertRegex(out, r'total\s+10\s+1\s+0\s+0\s+11\s+1\s')

    def test_claude_config_dir_overrides_the_default(self):
        write_jsonl(self.home / 'alt/projects/p/s1.jsonl', [claude_reply('r1', 7)])

        out = self.run_usage('--by', 'project', CLAUDE_CONFIG_DIR=str(self.home / 'alt'))

        self.assertRegex(out, r'/work/app\s+7\s')

    def test_reads_default_and_extra_codex_homes_with_separate_totals(self):
        write_jsonl(self.home / '.codex/sessions/a.jsonl', codex_rollout('x1', 100, 40))
        write_jsonl(self.home / 'second/sessions/b.jsonl', codex_rollout('x2', 50, 0))
        write_jsonl(self.home / 'env-home/sessions/c.jsonl', codex_rollout('x3', 30, 0))

        out = self.run_usage('--source', 'codex', '--by', 'project',
                             '--codex-home', str(self.home / 'second'),
                             AGENTS_USAGE_CODEX_HOMES=str(self.home / 'env-home'))

        self.assertRegex(out, r'codex total\s+60\s+2\s+40\s+0\s')
        self.assertRegex(out, r'second total\s+50\s')
        self.assertRegex(out, r'env-home total\s+30\s')

    def test_ignores_codex_homes_that_are_not_configured(self):
        write_jsonl(self.home / '.codex-other/sessions/a.jsonl', codex_rollout('x1', 100, 0))

        out = self.run_usage('--source', 'codex')

        self.assertIn('no usage since', out)


if __name__ == '__main__':
    unittest.main()

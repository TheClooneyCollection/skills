"""Offline fixture tests; HTTP uses an in-memory socket and Tailscale is a stub."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import runpy
import signal
from types import SimpleNamespace
import subprocess
import tempfile
import unittest

MODULE = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'skills/docs-preview/scripts/serve-preview.py'))
Preview, NoStore, tailnet = (MODULE[key] for key in ('Preview', 'NoStore', 'tailnet'))


class PreviewFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.docs = self.root / 'docs'
        self.docs.mkdir()
        (self.docs / 'one.md').write_text('# One\n[Two](two.md#two)\n![image](image.svg)')
        (self.docs / 'two.md').write_text('# Two')
        (self.docs / 'image.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        (self.docs / '.secret.md').write_text('hidden')
        (self.docs / 'credentials.txt').write_text('secret')
        (self.root / 'outside.md').write_text('outside')
        (self.root / 'outside.svg').write_text('outside')
        (self.docs / 'escape.svg').symlink_to(self.root / 'outside.svg')
        (self.docs / 'escape.md').symlink_to(self.root / 'outside.md')
        self.preview = Preview([str(self.docs)])

    def request(self, path, method='GET', host='127.0.0.1:12345', server=None):
        # Exercise the real HTTP handler without a listening socket or network.
        output = io.BytesIO()
        class Socket:
            def makefile(self, mode, *args):
                return io.BytesIO((method + ' ' + path + ' HTTP/1.0\r\n' + ('Host: ' + host + '\r\n' if host is not None else '') + '\r\n').encode())
            def sendall(self, data):
                output.write(data)
        class Quiet(NoStore):
            def log_message(self, *args):
                pass
        Quiet(Socket(), ('127.0.0.1', 1), server or SimpleNamespace(allowed_hosts={'127.0.0.1:12345','localhost:12345','host.tail.test:12345'}), preview=self.preview)
        headers, body = output.getvalue().split(b'\r\n\r\n', 1)
        self.assertIn(b'Cache-Control: no-store, max-age=0', headers)
        self.assertIn(b"default-src 'none'", headers)
        self.last_headers = headers
        return int(headers.split()[1]), body

    def launch(self, *flags, detect=None, run=None, busy=None):
        self.active = {}
        self.served = {}
        self.output = io.StringIO()

        def unexpected(*args):
            self.fail(f'Unexpected network operation: {args}')

        def bind(address, handler):
            host, port = address
            if host == busy:
                raise OSError('Address in use')
            address = (host, port or (12345 + len(self.active)))
            server = SimpleNamespace(server_address=address, server_close=lambda: self.active.pop(address))
            self.active[address] = server
            return server

        def listen(servers):
            self.served = {server.server_address: server for server in servers}
            raise KeyboardInterrupt

        with redirect_stdout(self.output), redirect_stderr(self.output):
            MODULE['main']([*flags, str(self.docs)], bind=bind, listen=listen,
                           detect=detect or unexpected, run=run or unexpected)
        return self.output.getvalue()

    def test_phone_and_laptop_share_the_selected_port_without_tailscale(self):
        ip = '192.168.1.7'
        output = self.launch('--lan', detect=lambda: ip)
        self.assertIn('LAN: http://192.168.1.7:12345', output)
        self.assertIn('Local: http://127.0.0.1:12345', output)
        self.assertNotIn('tailscale', output.lower())
        self.assertEqual(set(self.served), {('127.0.0.1', 12345), (ip, 12345)})
        phone = self.served[ip, 12345]
        for host, status in [('192.168.1.7:12345', 200), ('192.168.1.7:80', 421), ('other.test:12345', 421)]:
            self.assertEqual(self.request('/api/doc?id=0', host=host, server=phone)[0], status)
        self.assertEqual(self.request('/', server=self.served['127.0.0.1', 12345])[0], 200)
        self.assertFalse(self.active)

    def test_default_and_local_only_keep_lan_closed(self):
        def offline(argv):
            return subprocess.CompletedProcess(argv, 0, '{"BackendState":"Stopped"}', '')
        self.assertIn('Tailscale unavailable', self.launch(run=offline))
        self.assertEqual(set(self.served), {('127.0.0.1', 12345)})
        self.assertNotIn('LAN:', self.launch('--local-only'))
        self.assertEqual(set(self.served), {('127.0.0.1', 12345)})
        self.assertEqual(self.request('/', host='192.168.1.7:12345',
                                      server=self.served['127.0.0.1', 12345])[0], 421)

    def test_conflicting_modes_and_busy_lan_port_leave_no_listener(self):
        with self.assertRaises(SystemExit):
            self.launch('--lan', '--local-only')
        with self.assertRaises(SystemExit):
            self.launch('--lan', detect=lambda: '10.0.0.1', busy='10.0.0.1')
        self.assertIn('Address in use', self.output.getvalue())
        self.assertFalse(self.active)

    def test_lan_requires_a_private_route(self):
        for ip in ('10.1.2.3', '172.31.1.1', '192.168.0.1'):
            self.assertEqual(MODULE['lan_ip'](lambda: ip), ip)
        for ip in ('0.0.0.0', '127.0.0.1', '100.64.0.1', '8.8.8.8'):
            with self.assertRaises(SystemExit):
                self.launch('--lan', detect=lambda: MODULE['lan_ip'](lambda: ip))
            self.assertIn('No private LAN IPv4', self.output.getvalue())

    def test_select_browse_link_image_and_refresh(self):
        status, body = self.request('/api/catalog')
        self.assertEqual(status, 200)
        self.assertEqual([d['label'] for d in json.loads(body)['docs']], ['one.md','two.md'])
        self.assertEqual(self.preview.resolve('0','two.md#two'), {'kind':'document','id':'1','anchor':'two'})
        self.assertEqual(self.request('/image?id=0&href=image.svg')[0], 200)
        self.assertIn(b'# One', self.request('/api/doc?id=0')[1])
        (self.docs/'one.md').write_text('# Revised')
        self.assertIn(b'# Revised', self.request('/api/doc?id=0')[1])
        self.assertEqual(self.request('/api/doc?id=0','HEAD'), (200,b''))
        (self.docs/'one.md').unlink()
        self.assertEqual(self.request('/api/doc?id=0')[0], 404)

    def test_only_exact_loopback_and_tailnet_hosts_can_read_documents(self):
        for host in ('127.0.0.1:12345', 'localhost:12345', 'host.tail.test:12345'):
            self.assertEqual(self.request('/api/doc?id=0', host=host)[0], 200)
        for host in (None, '', 'attacker.test:12345', 'localhost', 'localhost:80',
                     '127.0.0.1:12345.attacker.test', 'host.tail.test:12346',
                     '127.0.0.1:12345\r\nHost: attacker.test:12345'):
            for method in ('GET', 'HEAD'):
                self.assertEqual(self.request('/api/doc?id=0', method, host)[0], 421, host)

    def test_images_have_a_sandbox_policy_but_the_ui_can_run(self):
        self.assertEqual(self.request('/image?id=0&href=image.svg')[0], 200)
        self.assertIn(b'; sandbox', self.last_headers)
        self.assertEqual(self.request('/%69mage?id=0&href=image.svg')[0], 200)
        self.assertIn(b'; sandbox', self.last_headers)
        self.assertEqual(self.request('/')[0], 200)
        self.assertNotIn(b'; sandbox', self.last_headers)

    def test_directory_selection_skips_hidden_and_dependency_trees(self):
        for directory in ('.hidden/deep', 'node_modules/package', 'nested/node_modules/package', 'nested/visible'):
            folder = self.docs / directory
            folder.mkdir(parents=True)
            (folder / 'readme.md').write_text('# Nested')
        data = json.loads(Preview([str(self.docs)]).response('/api/catalog')[2])
        self.assertEqual([doc['label'] for doc in data['docs']],
                         ['nested/visible/readme.md', 'one.md', 'two.md'])

    def test_folder_tree_prioritizes_readme_and_skill_and_keeps_link_ids(self):
        guides = self.docs / 'guides'
        guides.mkdir()
        for name in ('a.md', 'SKILL.md', 'README.md'):
            (guides / name).write_text('# Guide')
        preview = Preview(['Manual=' + str(self.docs)])
        tree = json.loads(preview.response('/api/catalog')[2])['tree']
        self.assertEqual(tree[0]['name'], 'Manual')
        folder = tree[0]['children'][0]
        self.assertEqual(folder['name'], 'guides')
        self.assertEqual([node['name'] for node in folder['children']], ['README.md', 'SKILL.md', 'a.md'])
        target = preview.resolve(folder['children'][0]['id'], '../one.md')
        self.assertEqual(target['id'], tree[0]['children'][1]['id'])
        self.assertNotIn(str(self.root), json.dumps(tree))

    def test_individual_files_keep_distinct_parent_branches(self):
        files = []
        for name in ('alpha', 'beta'):
            folder = self.docs / name / 'guide'
            folder.mkdir(parents=True)
            file = folder / 'start.md'
            file.write_text(name)
            files.append(str(file))
        tree = json.loads(Preview(files).response('/api/catalog')[2])['tree']
        self.assertEqual([item['name'] for item in tree], ['alpha', 'beta'])
        self.assertEqual([item['children'][0]['name'] for item in tree], ['guide', 'guide'])

    def test_glob_tree_distinguishes_same_names_and_omits_unselected_files(self):
        for name in ('alpha', 'beta'):
            folder = self.docs / name
            folder.mkdir()
            (folder / 'one.md').write_text(name)
        preview = Preview([str(self.docs / '*' / 'one.md'), 'Intro=' + str(self.docs / 'one.md')])
        tree = json.loads(preview.response('/api/catalog')[2])['tree']
        self.assertEqual(tree, [
            {'name': 'alpha', 'children': [{'name': 'one.md', 'id': '0'}]},
            {'name': 'beta', 'children': [{'name': 'one.md', 'id': '1'}]},
            {'name': 'Intro', 'id': '2'}])

    def test_versions_and_globs_keep_labels_and_order(self):
        preview = Preview(['A='+str(self.docs/'one.md'),'B='+str(self.docs/'two.md')], 'versions')
        data=json.loads(preview.response('/api/catalog')[2])
        self.assertEqual(data['mode'], 'versions')
        self.assertNotIn('tree', data)
        self.assertEqual([d['label'] for d in data['docs']], ['A','B'])
        self.assertEqual(len(Preview([str(self.docs/'*.md')]).docs), 2)
        self.assertEqual(len(Preview([str(self.docs/'one.md')]*2,'versions').docs), 2)
        self.assertEqual(len(Preview([str(self.docs/'one.md')]*2).docs), 1)
        for inputs, mode in [([str(self.docs/'one.md')],'versions'), ([str(self.root/'missing*.md')],'files'), ([str(self.docs/'credentials.txt')],'files')]:
            with self.assertRaises(ValueError): Preview(inputs,mode)

    def test_secrets_unselected_files_and_symlink_escapes_are_not_served(self):
        for path in ['/api/doc?id=20','/image?id=0&href=escape.svg','/image?id=0&href=../outside.svg','/image?id=0&href=credentials.txt','/image?id=0&href=.secret.md','/.git/config','/assets/../scripts/serve-preview.py','/assets/%2e%2e/SKILL.md','/assets/vendor/','/docs/one.md']:
            with self.subTest(path=path): self.assertEqual(self.request(path)[0],404)
        for href in ['https://example.com/image.svg','//example.com/image.svg','javascript:alert(1)']:
            self.assertEqual(self.preview.resolve('0',href)['kind'],'external')
        (self.docs/'two.md').unlink()
        (self.docs/'two.md').symlink_to(self.root/'outside.md')
        self.assertEqual(self.request('/api/doc?id=1')[0],404)
        single=Preview([str(self.docs/'one.md')])
        self.assertEqual(single.resolve('0','two.md')['kind'],'unavailable')

    def test_explicit_image_root_allows_relative_parent_images_only(self):
        preview=Preview([str(self.docs/'one.md')],roots=[str(self.root)])
        self.assertEqual(preview.resolve('0','../outside.svg')['kind'],'image')
        self.assertEqual(preview.resolve('0','../outside.md')['kind'],'unavailable')

    def test_ui_and_every_bundled_asset_are_available_without_cache(self):
        for path in MODULE['ASSETS'].rglob('*'):
            if path.is_file():
                route='/assets/'+path.relative_to(MODULE['ASSETS']).as_posix()
                self.assertEqual(self.request(route)[0],200,route)
        self.assertEqual(self.request('/')[0],200)


class TailnetFlow(unittest.TestCase):
    def test_private_url_and_serve_setup_use_the_selected_port(self):
        responses = {
            ('tailscale','status','--json'): subprocess.CompletedProcess([],0,json.dumps({'BackendState':'Running','Self':{'DNSName':'host.tail.test.'}}),''),
            ('tailscale','serve','--bg','--https=12345','12345'): subprocess.CompletedProcess([],0,'','')}
        url, warning = tailnet(12345,lambda argv: responses[tuple(argv)])
        self.assertEqual(url,'https://host.tail.test:12345')
        self.assertIsNone(warning)

    def test_owned_proxy_is_removed_on_exit_and_sigterm_only_once(self):
        for interrupted in (False, True):
            commands = []
            def run(argv):
                commands.append(argv)
                if argv[1] == 'status':
                    return subprocess.CompletedProcess(argv, 0, json.dumps({'BackendState':'Running', 'Self':{'DNSName':'host.tail.test'}}), '')
                return subprocess.CompletedProcess(argv, 0, '', '')
            proxy = MODULE['TailnetProxy'](12345, run)
            proxy.start()
            try:
                if interrupted:
                    MODULE['terminate'](signal.SIGTERM, None)
            except SystemExit as error:
                self.assertEqual(error.code, 128 + signal.SIGTERM)
            finally:
                proxy.close()
            proxy.close()  # atexit after finally must not remove anything twice
            self.assertEqual(commands.count(['tailscale','serve','--https=12345','off']), 1)

    def test_unowned_proxy_is_never_removed(self):
        def run(argv):
            self.assertEqual(argv, ['tailscale', 'status', '--json'])
            return subprocess.CompletedProcess(argv, 0, '{"BackendState":"Stopped"}', '')
        proxy = MODULE['TailnetProxy'](12345, run)
        proxy.start()
        proxy.close()

    def test_missing_offline_and_failed_tailscale_fall_back_to_local(self):
        def absent(argv): raise FileNotFoundError()
        def offline(argv): return subprocess.CompletedProcess([],0,'{"BackendState":"Stopped"}','')
        def bad_json(argv): return subprocess.CompletedProcess([],0,'bad','')
        def fail(argv):
            return subprocess.CompletedProcess([],0,'{"BackendState":"Running","Self":{"DNSName":"host.test"}}','') if argv[1]=='status' else subprocess.CompletedProcess([],1,'','denied')
        for run in (absent,offline,bad_json,fail):
            url,warning=tailnet(12345,run)
            self.assertIsNone(url)
            self.assertIn('local URL',warning)


if __name__=='__main__':
    unittest.main()

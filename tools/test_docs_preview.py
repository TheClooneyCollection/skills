"""Offline fixture tests; HTTP uses an in-memory socket and Tailscale is a stub."""
import io
import json
from pathlib import Path
import runpy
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

    def request(self, path, method='GET'):
        # Exercise the real HTTP handler without a listening socket or network.
        output = io.BytesIO()
        class Socket:
            def makefile(self, mode, *args):
                return io.BytesIO((method + ' ' + path + ' HTTP/1.0\r\n\r\n').encode())
            def sendall(self, data):
                output.write(data)
        class Quiet(NoStore):
            def log_message(self, *args):
                pass
        Quiet(Socket(), ('127.0.0.1', 1), None, preview=self.preview)
        headers, body = output.getvalue().split(b'\r\n\r\n', 1)
        self.assertIn(b'Cache-Control: no-store, max-age=0', headers)
        self.assertIn(b"default-src 'none'", headers)
        return int(headers.split()[1]), body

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

    def test_versions_and_globs_keep_labels_and_order(self):
        preview = Preview(['A='+str(self.docs/'one.md'),'B='+str(self.docs/'two.md')], 'versions')
        data=json.loads(preview.response('/api/catalog')[2])
        self.assertEqual(data['mode'], 'versions')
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

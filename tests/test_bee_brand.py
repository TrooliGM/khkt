"""Branding contract; no provider calls, database changes or migrations."""
import os
os.environ['PYTHON_DOTENV_DISABLED']='1'
import unittest
import re
from pathlib import Path
from html.parser import HTMLParser
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fastapi import HTTPException
from fastapi.testclient import TestClient
from starlette.requests import Request
import app
from advisor.protection import same_origin,COOKIE

ROOT=Path(__file__).resolve().parents[1]
TITLE='Bee | La Bàn Hướng Nghiệp';FULL='Bee – La Bàn Hướng Nghiệp'
class Head(HTMLParser):
    def __init__(self,text):super().__init__();self.meta={};self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta':self.meta[a.get('name') or a.get('property')]=a.get('content')
class BrandTests(unittest.TestCase):
    def test_every_html_entry_has_consistent_brand_and_social_metadata(self):
        for path in ['index.html','chat.html','stories.html','stable-chat.html','public/index.html','public/chat.html','public/stories.html']:
            with self.subTest(path=path):
                text=(ROOT/path).read_text(encoding='utf-8');head=Head(text)
                self.assertEqual(text.count('<title>'+TITLE+'</title>'),1)
                self.assertEqual(head.meta['application-name'],FULL)
                self.assertEqual(head.meta['og:site_name'],FULL)
                self.assertEqual(head.meta['og:title'],TITLE)
                self.assertEqual(head.meta['twitter:title'],TITLE)
                self.assertIn('Bee',head.meta['description'])
                self.assertEqual(head.meta['description'],head.meta['og:description'])
                self.assertNotIn('Bee – Bee',text)
                self.assertIn('href="/assets/compass.svg"',text)
                # Approved decorative compass label is a common noun, not the old brand.
                remaining=text.replace(TITLE,'').replace(FULL,'').replace('Một chiếc la bàn nhỏ','').replace('aria-label="La bàn xanh"','')
                self.assertIsNone(re.search(r'la\s*bàn',remaining,re.IGNORECASE),path)
        for name in ['index.html','chat.html','stories.html']:
            self.assertEqual((ROOT/name).read_bytes(),(ROOT/'public'/name).read_bytes())
    def test_html_routes_and_error_fallback_keep_exact_browser_title(self):
        with TestClient(app.app) as client:
            for path in ['/','/ai-career-advisor','/chat','/mot-ngay-lam-viec']:
                response=client.get(path);self.assertEqual(response.status_code,200,path)
                self.assertIn('<title>'+TITLE+'</title>',response.text)
            self.assertEqual(client.get('/openapi.json').json()['info']['title'],TITLE)
        with TemporaryDirectory() as directory,patch.object(app,'ROOT',Path(directory)):
            response=app.html_page('missing.html');self.assertEqual(response.status_code,503)
            self.assertIn('<title>'+TITLE+'</title>',response.body.decode())
            self.assertIn('Bee đang được cập nhật',response.body.decode())
    def test_full_real_catalog_and_original_story_attribution_remain_intact(self):
        with TestClient(app.app) as client:
            groups=client.get('/api/career-library/categories').json()['items']
            catalog=client.get('/api/career-stories').json()['items']
            self.assertEqual(len(groups),12);self.assertEqual(sum(g['count'] for g in groups),200)
            self.assertEqual(len(catalog),200);self.assertTrue(all(c['video_count']==1 for c in catalog))
            note=client.get('/api/career-stories/lap-trinh').json()['note']
            self.assertIn('do La Bàn biên soạn',note) # Historical author text in API/data is not rewritten.
    def test_csrf_contract_and_cookie_name_remain_compatible(self):
        self.assertEqual(COOKIE,'laban_guest')
        request=Request({'type':'http','method':'POST','path':'/','scheme':'https','server':('labanhuongnghiep.vercel.app',443),'headers':[(b'host',b'labanhuongnghiep.vercel.app'),(b'origin',b'https://untrusted.invalid')]})
        with self.assertRaises(HTTPException) as error:same_origin(request)
        self.assertEqual(error.exception.status_code,403)
        self.assertEqual(error.exception.detail,'Yêu cầu phải xuất phát từ website Bee.')
    def test_new_ai_identity_and_existing_tool_contract(self):
        for name in ['prompt.txt','stable-prompt.txt']:
            prompt=(ROOT/'advisor'/name).read_text(encoding='utf-8')
            self.assertIn('Bạn là Bee AI,',prompt)
            self.assertNotIn('Bạn là La Bàn AI',prompt)
        self.assertIn('present_laban_actions',(ROOT/'advisor/prompt.txt').read_text(encoding='utf-8'))
        self.assertIn('Một chiếc la bàn nhỏ',(ROOT/'index.html').read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()

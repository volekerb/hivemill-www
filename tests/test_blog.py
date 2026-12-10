"""Blog contract: every post is listed on the index, dated, and has exactly one h1."""
from html.parser import HTMLParser
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get('SITE_ROOT', ROOT / 'build/site')).resolve()


class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.h1s, self.times = [], 0, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and attrs.get('href'):
            self.hrefs.append(attrs['href'])
        if tag == 'h1':
            self.h1s += 1
        if tag == 'time' and attrs.get('datetime'):
            self.times.append(attrs['datetime'])


def scan(path):
    page = Scan()
    page.feed(path.read_text(encoding='utf-8'))
    return page


class TestBlog(unittest.TestCase):
    def test_every_post_is_listed_dated_and_has_one_h1(self):
        for base in (ROOT, SITE):
            index = base / 'blog/index.html'
            self.assertTrue(index.is_file(), f'missing {index}')
            listed = scan(index)
            self.assertEqual(listed.h1s, 1, 'blog index h1')
            posts = sorted(p for p in (base / 'blog').glob('*/index.html'))
            self.assertTrue(posts, 'the blog has at least one post')
            for post in posts:
                slug = post.parent.name
                self.assertIn(f'/blog/{slug}/', listed.hrefs, f'{slug} is not linked from blog/index.html')
                page = scan(post)
                self.assertEqual(page.h1s, 1, f'{slug}: exactly one h1')
                self.assertTrue(page.times, f'{slug}: needs <time datetime>')

    def test_index_lists_posts_newest_first(self):
        index = scan(ROOT / 'blog/index.html')
        self.assertEqual(index.times, sorted(index.times, reverse=True))

    def test_nav_links_to_blog_on_public_pages(self):
        for page in (SITE / 'index.html', SITE / 'catalog/index.html', SITE / 'blog/index.html'):
            hrefs = scan(page).hrefs
            self.assertTrue(any(h.rstrip('/').endswith('blog') for h in hrefs), str(page))


if __name__ == '__main__':
    unittest.main()

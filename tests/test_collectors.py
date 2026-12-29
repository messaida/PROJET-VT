import config
from collector import arxiv_collector, github_collector, rss_collector, web_collector


class FausseReponse:
    def __init__(self, json_data=None, content=b"", text="", status=200):
        self._json = json_data
        self.content = content
        self.text = text
        self.status_code = status
        self.ok = status < 400

    def json(self):
        return self._json

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception("http %d" % self.status_code)


def test_github(monkeypatch):
    monkeypatch.setattr(config, "GITHUB_REPOS", [{"repo": "a/b", "techno": "Neo4j"}])
    data = [
        {"name": "v1", "html_url": "https://g/1", "published_at": "2026-12-01T00:00:00Z",
         "body": "notes", "prerelease": False, "draft": False},
        {"name": "v2-rc", "html_url": "https://g/2", "published_at": "2026-12-02T00:00:00Z",
         "body": "", "prerelease": True, "draft": False},
        {"name": "brouillon", "html_url": "https://g/3", "draft": True},
    ]
    monkeypatch.setattr("requests.get", lambda *a, **k: FausseReponse(json_data=data))
    items = github_collector.collecter()
    assert len(items) == 2
    assert items[0]["type"] == "release" and items[0]["techno"] == "Neo4j"
    assert items[1]["prerelease"] is True


def test_github_panne(monkeypatch):
    monkeypatch.setattr(config, "GITHUB_REPOS", [{"repo": "a/b", "techno": "Neo4j"}])
    monkeypatch.setattr("requests.get", lambda *a, **k: FausseReponse(status=403))
    assert github_collector.collecter() == []


RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><title>Article un</title><link>https://b/1</link>
<pubDate>Mon, 01 Dec 2026 10:00:00 GMT</pubDate>
<description>&lt;p&gt;Du texte &lt;b&gt;html&lt;/b&gt;&lt;/p&gt;</description></item>
</channel></rss>"""


def test_rss_avec_url_de_secours(monkeypatch):
    monkeypatch.setattr(config, "RSS_FEEDS", [
        {"nom": "Blog", "techno": "Neo4j", "urls": ["https://mort", "https://vivant"]}])

    def fausse_get(url, **k):
        return FausseReponse(status=404) if "mort" in url else FausseReponse(content=RSS)

    monkeypatch.setattr("requests.get", fausse_get)
    items = rss_collector.collecter()
    assert len(items) == 1
    assert items[0]["title"] == "Article un"
    assert items[0]["content"] == "Du texte html"
    assert items[0]["published_at"].startswith("2026-12-01")


def test_rss_tout_en_panne(monkeypatch):
    monkeypatch.setattr(config, "RSS_FEEDS", [{"nom": "B", "techno": None, "urls": ["https://x"]}])
    monkeypatch.setattr("requests.get", lambda *a, **k: FausseReponse(status=500))
    assert rss_collector.collecter() == []


ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>Un papier
 sur GQL</title><link href="http://arxiv.org/abs/1"/><published>2026-11-05T00:00:00Z</published>
<summary>Resume du papier.</summary></entry></feed>"""


def test_arxiv(monkeypatch):
    monkeypatch.setattr(config, "ARXIV_QUERIES", ["all:gql"])
    monkeypatch.setattr("requests.get", lambda *a, **k: FausseReponse(content=ATOM))
    items = arxiv_collector.collecter()
    assert len(items) == 1
    assert items[0]["type"] == "paper"
    assert items[0]["title"] == "Un papier sur GQL"
    assert items[0]["url"] == "http://arxiv.org/abs/1"


HTML = """<html><body><nav><a href="/">Accueil</a></nav>
<article><a href="/post/1">Une longue annonce sur la nouvelle version</a>
<time datetime="2026-12-02">2 dec</time><p>Details de la version.</p></article>
<article><a href="/post/1">Une longue annonce sur la nouvelle version</a></article>
</body></html>"""


def test_scraping_web():
    page = {"nom": "Site", "url": "https://site.test/blog", "techno": "Memgraph"}
    items = web_collector.extraire(HTML, page)
    assert len(items) == 1                       # menu et doublon ignores
    assert items[0]["url"] == "https://site.test/post/1"
    assert items[0]["published_at"] == "2026-12-02"
    assert items[0]["techno"] == "Memgraph"


def test_web_panne(monkeypatch):
    monkeypatch.setattr("requests.get", lambda *a, **k: FausseReponse(status=500))
    assert web_collector.collecter() == []

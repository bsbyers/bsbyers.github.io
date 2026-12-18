"""Run: python3 tests/importers/test_importers.py  (synthetic samples only; no real export is in the repository)."""
import json, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    subprocess.run([sys.executable, ROOT / "scripts/import_medium.py", HERE / "medium", t / "m"], check=True, capture_output=True)
    md = (t / "m" / "2023-01-30-sample-post.md").read_text()
    assert "title: Sample Post" in md and "subtitle: A synthetic subtitle" in md, md
    assert "original_url: https://medium.com/@someone/sample-post-abc123" in md
    assert "**bold**" in md and "*italic*" in md and "[link](https://example.org/x)" in md
    assert "![a diagram](https://cdn-images-1.medium.com/max/800/1*abc.png)" in md and "- one" in md and "> A quoted line." in md
    assert "### Sample Post" not in md, "title repeated in body"
    rep = json.loads((t / "m" / "import_report.json").read_text())
    assert any(r.get("skipped") == "draft" for r in rep)
    subprocess.run([sys.executable, ROOT / "scripts/import_linkedin.py", HERE / "linkedin", t / "l"], check=True, capture_output=True)
    art = (t / "l" / "articles" / "2022-07-01-sample-article.md").read_text()
    assert "title: Sample Article" in art and "## A heading" in art and "[link](https://example.org)" in art, art
    posts = json.loads((t / "l" / "posts.json").read_text())
    assert len(posts) == 1 and posts[0]["text"] == "A public post, with a comma." and posts[0]["date"] == "2024-05-07"
print("importers: all checks passed")

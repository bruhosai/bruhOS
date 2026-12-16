from bruhos.dashboard import _public_files


def test_public_files_excludes_symlinked_files(tmp_path):
    web = tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text("ok")
    (web / "app.js").write_text("ok")
    outside = tmp_path / "secret.txt"
    outside.write_text("secret")
    (web / "leak.txt").symlink_to(outside)

    public = _public_files(web)

    assert "/app.js" in public
    assert "/leak.txt" not in public

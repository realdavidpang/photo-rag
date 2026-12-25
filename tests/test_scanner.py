"""Tests for the scanner -- YOUR FIRST TASK.

TEST-FIRST WORKFLOW: these tests are already written. scanner.py raises
NotImplementedError everywhere, so right now:

    uv run pytest tests/test_scanner.py -v   ->  all fail

Your job: implement scanner.py until they all pass. Read the failure output
-- pytest shows you the traceback, which tells you WHICH hint you need.

Note the pattern: the pure function diff_against_manifest is tested with
hand-built dicts (no disk), and scan_photos is tested with real files in
tmp_path (pytest's built-in temp directory -- never pollute your real folder
with tests).
"""

from photo_rag.indexer.scanner import (  # noqa: I001
    ChangeType,  # noqa: F401 -- imported as API-surface documentation for you
    PhotoRecord,
    ScanResult,  # noqa: F401 -- imported as API-surface documentation for you
    diff_against_manifest,
    hash_file,
    scan_photos,
)


def make_record(path, hash_value="h1", size=100, mtime=1.0) -> PhotoRecord:
    return PhotoRecord(path=path, hash=hash_value, size_bytes=size, mtime=mtime)


# ---------------------------------------------------------------------------
# diff_against_manifest -- pure logic, no disk needed
# ---------------------------------------------------------------------------


def test_all_new_on_first_run():
    old: dict = {}
    current = {"/a.jpg": make_record("/a.jpg"), "/b.jpg": make_record("/b.jpg")}
    result = diff_against_manifest(current, old)
    assert len(result.new) == 2
    assert result.changed == [] and result.deleted == [] and result.unchanged == {}


def test_unchanged_same_hash():
    old = {"/a.jpg": make_record("/a.jpg", hash_value="abc")}
    current = {"/a.jpg": make_record("/a.jpg", hash_value="abc")}
    result = diff_against_manifest(current, old)
    assert result.new == [] and result.changed == [] and result.deleted == []
    assert list(result.unchanged.keys()) == ["/a.jpg"]


def test_changed_different_hash():
    old = {"/a.jpg": make_record("/a.jpg", hash_value="abc")}
    current = {"/a.jpg": make_record("/a.jpg", hash_value="xyz")}
    result = diff_against_manifest(current, old)
    assert len(result.changed) == 1
    assert result.changed[0].path == "/a.jpg"


def test_deleted_file_gone_from_disk():
    old = {"/a.jpg": make_record("/a.jpg"), "/b.jpg": make_record("/b.jpg")}
    current = {"/b.jpg": make_record("/b.jpg")}
    result = diff_against_manifest(current, old)
    assert len(result.deleted) == 1
    assert result.deleted[0].path == "/a.jpg"


def test_needs_embedding_is_new_plus_changed():
    old = {"/a.jpg": make_record("/a.jpg", hash_value="abc")}
    current = {
        "/a.jpg": make_record("/a.jpg", hash_value="xyz"),  # changed
        "/b.jpg": make_record("/b.jpg"),                    # new
        "/c.jpg": make_record("/c.jpg", hash_value="same"), # unchanged? no old entry -> new
    }
    result = diff_against_manifest(current, old)
    assert len(result.needs_embedding) == 3


# ---------------------------------------------------------------------------
# scan_photos -- end to end with real files in a tmp dir
# ---------------------------------------------------------------------------


def test_scan_detects_new_then_unchanged(tmp_path):
    photos = tmp_path / "photos"
    photos.mkdir()
    (photos / "a.jpg").write_bytes(b"fake jpeg bytes A")
    (photos / "b.png").write_bytes(b"fake png bytes B")
    (photos / "notes.txt").write_bytes(b"ignored, not a photo")

    manifest = tmp_path / "manifest.json"

    # First run: everything is new.
    result = scan_photos(photos, manifest)
    assert len(result.new) == 2
    assert result.changed == [] and result.deleted == []

    # Caller persists the manifest (mirrors real pipeline ordering).
    from photo_rag.indexer.scanner import save_manifest

    save_manifest(manifest, {str(r.path): r for r in result.new})

    # Second run, nothing changed: everything is unchanged.
    result2 = scan_photos(photos, manifest)
    assert result2.new == [] and result2.changed == []
    assert len(result2.unchanged) == 2


def test_scan_detects_edited_and_deleted(tmp_path):
    photos = tmp_path / "photos"
    photos.mkdir()
    a = photos / "a.jpg"
    b = photos / "b.jpg"
    a.write_bytes(b"original A")
    b.write_bytes(b"original B")

    from photo_rag.indexer.scanner import (  # noqa: F401
        load_manifest,
        save_manifest,
    )
    from photo_rag.indexer.scanner import scan_photos as scan

    manifest = tmp_path / "manifest.json"
    first = scan(photos, manifest)
    save_manifest(manifest, {str(r.path): r for r in first.new})

    # Edit a.jpg, delete b.jpg.
    a.write_bytes(b"edited A, different bytes")
    b.unlink()

    result = scan(photos, manifest)
    assert len(result.changed) == 1 and result.changed[0].path == a
    assert len(result.deleted) == 1 and result.deleted[0].path == b
    assert len(result.unchanged) == 0


def test_hash_file_is_content_based(tmp_path):
    f = tmp_path / "x.bin"
    f.write_bytes(b"hello")
    h1 = hash_file(f)
    # Same content, different file -> same hash.
    f2 = tmp_path / "y.bin"
    f2.write_bytes(b"hello")
    assert hash_file(f2) == h1
    # Different content -> different hash.
    f.write_bytes(b"hellO")
    assert hash_file(f) != h1
    # Sanity: sha256 hex digests are 64 chars.
    assert len(h1) == 64
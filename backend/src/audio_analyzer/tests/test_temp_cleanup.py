import os
import time

from audio_analyzer.core import io


def test_cleanup_temp_files_removes_only_expired_files(tmp_path):
    old_file = tmp_path / "old.wav"
    fresh_file = tmp_path / "fresh.wav"
    nested_dir = tmp_path / "nested"

    old_file.write_bytes(b"old")
    fresh_file.write_bytes(b"fresh")
    nested_dir.mkdir()

    old_timestamp = time.time() - (3 * 60 * 60)
    os.utime(old_file, (old_timestamp, old_timestamp))

    removed = io.cleanup_temp_files(max_age_hours=1, base_dir=tmp_path)

    assert removed == 1
    assert not old_file.exists()
    assert fresh_file.exists()
    assert nested_dir.exists()


def test_write_temp_file_runs_cleanup_before_writing(tmp_path, monkeypatch):
    old_file = tmp_path / "stale.mp3"
    old_file.write_bytes(b"stale")
    old_timestamp = time.time() - (25 * 60 * 60)
    os.utime(old_file, (old_timestamp, old_timestamp))

    monkeypatch.setattr(io, "TMP_DIR", tmp_path)

    written_path = io.write_temp_file("new.wav", b"new")

    assert not old_file.exists()
    assert (tmp_path / "new.wav").exists()
    assert written_path == str(tmp_path / "new.wav")

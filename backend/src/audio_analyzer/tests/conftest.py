import sys
from pathlib import Path


SRC_ROOT = Path(__file__).resolve().parents[2]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


def pytest_configure(config):
    import tempfile

    tmp_dir = Path(tempfile.gettempdir()) / "audio_analyzer_tests"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    from audio_analyzer.core import io
    from audio_analyzer.api.v1.endpoints import fix, storage

    io.TMP_DIR = tmp_dir
    fix.TMP_DIR = tmp_dir
    storage.TMP_DIR = tmp_dir

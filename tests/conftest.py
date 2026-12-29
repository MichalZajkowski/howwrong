from textwrap import dedent

import pytest


@pytest.fixture
def project(tmp_path, monkeypatch):
    """Writes a small project to an empty folder and makes that folder current."""

    def write(files):
        for name, text in files.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(dedent(text), encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        return tmp_path

    return write

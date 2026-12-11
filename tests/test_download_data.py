"""Unit tests for src.download_data.download_data."""

import pytest
import requests

from src.download_data import download_data


class FakeResponse:
    """Stand-in for requests.Response so unit tests run offline."""

    def __init__(self, content, status_code=200):
        self.content = content
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} Error")


@pytest.fixture
def serve(monkeypatch):
    """Patch requests.get to return predetermined bytes and HTTP status."""

    def _serve(content, status_code=200):
        monkeypatch.setattr(
            requests,
            "get",
            lambda url, timeout: FakeResponse(content, status_code),
        )

    return _serve


# Normal cases


def test_writes_unmodified_bytes_and_returns_path(serve, tmp_path):
    """Download writes exact raw semicolon-separated bytes and returns the Path."""
    raw_csv = b"vote_number;meeting_type;decision\n101;Regular Council;Carried\n"
    serve(raw_csv)
    destination = tmp_path / "council_voting_records.csv"

    saved_path = download_data("https://example.com/votes.csv", destination)

    assert saved_path == destination
    assert destination.read_bytes() == raw_csv


def test_creates_missing_parent_directories(serve, tmp_path):
    """Download automatically creates nested parent folders when missing."""
    raw_csv = b"col1;col2\n1;2\n"
    serve(raw_csv)
    destination = tmp_path / "nested" / "raw" / "votes.csv"

    saved_path = download_data("https://example.com/votes.csv", str(destination))

    assert saved_path == destination
    assert destination.exists()
    assert destination.read_bytes() == raw_csv


# Edge cases


def test_overwrites_existing_file_and_strips_url_whitespace(serve, tmp_path):
    """Download trims surrounding URL whitespace and overwrites an existing file."""
    destination = tmp_path / "votes.csv"
    destination.write_bytes(b"old;data\n")
    updated_csv = b"new;data\n"
    serve(updated_csv)

    saved_path = download_data("  https://example.com/votes.csv  ", destination)

    assert saved_path == destination
    assert destination.read_bytes() == updated_csv


# Error cases


def test_empty_response_raises_value_error_and_leaves_no_file(serve, tmp_path):
    """An empty HTTP body raises ValueError without creating an empty file."""
    serve(b"")
    destination = tmp_path / "empty.csv"

    with pytest.raises(ValueError, match="empty"):
        download_data("https://example.com/empty.csv", destination)

    assert not destination.exists()


@pytest.mark.parametrize("bad_url", ["", "   ", "ftp://example.com/data.csv", None])
def test_invalid_url_raises_value_error(bad_url, tmp_path):
    """Non-HTTP or empty URLs raise ValueError before issuing a request."""
    destination = tmp_path / "votes.csv"

    with pytest.raises(ValueError, match="http:// or https://"):
        download_data(bad_url, destination)

    assert not destination.exists()


def test_http_error_raises_request_exception(serve, tmp_path):
    """HTTP error responses propagate requests.HTTPError and write no file."""
    serve(b"Not Found", status_code=404)
    destination = tmp_path / "missing.csv"

    with pytest.raises(requests.HTTPError, match="404"):
        download_data("https://example.com/missing.csv", destination)

    assert not destination.exists()


def test_directory_output_path_raises_value_error(serve, tmp_path):
    """Passing an existing directory as output_path raises ValueError."""
    serve(b"col1;col2\n1;2\n")

    with pytest.raises(ValueError, match="not a directory"):
        download_data("https://example.com/votes.csv", tmp_path)

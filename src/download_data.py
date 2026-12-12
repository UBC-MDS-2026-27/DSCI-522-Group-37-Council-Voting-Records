"""Reusable utility for downloading raw dataset files over HTTP."""

from pathlib import Path

import requests


def download_data(url, output_path, timeout=120):
    """Download raw bytes from a URL and write them unmodified to disk.

    Parameters
    ----------
    url : str
        Non-empty HTTP or HTTPS URL of the raw dataset to download.
    output_path : str or pathlib.Path
        Destination file path where the downloaded bytes will be written.
        Parent directories are created automatically if they do not exist.
    timeout : int or float, default=120
        Request timeout in seconds passed to ``requests.get``.

    Returns
    -------
    pathlib.Path
        Path to the saved output file.

    Raises
    ------
    ValueError
        If ``url`` is not a non-empty ``http://`` or ``https://`` string,
        if ``output_path`` points to an existing directory, or if the
        downloaded response body is empty.
    requests.RequestException
        If the HTTP request fails or returns an error status code.

    Examples
    --------
    >>> download_data("https://example.com/data.csv", "data/raw/data.csv")
    PosixPath('data/raw/data.csv')
    """
    # Validate URL input before making any network call
    if not isinstance(url, str) or not url.strip().startswith(("http://", "https://")):
        raise ValueError("url must be a non-empty http:// or https:// string.")

    target = Path(output_path)
    if target.exists() and target.is_dir():
        raise ValueError(f"output_path must be a file path, not a directory: {target}")

    # Fetch raw dataset bytes over HTTP
    response = requests.get(url.strip(), timeout=timeout)
    response.raise_for_status()

    # Guard against an unexpectedly empty response body without writing an empty file
    if not response.content:
        raise ValueError("Downloaded dataset is empty.")

    # Ensure parent directories exist and save raw bytes untouched
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(response.content)
    return target

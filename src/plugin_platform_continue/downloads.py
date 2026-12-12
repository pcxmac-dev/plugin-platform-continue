"""One public request per pinned download. machines.download owns the size, digest, deadline and cancellation."""
from __future__ import annotations

from collections.abc import Iterator

from liminal_libs import deployment, egress
from liminal_libs.machines import download, endpoint


def _chunks(raw, url: str) -> Iterator[bytes]:
    # Match the library downloader's cancellation granularity, even on older urllib3 without read1.
    read = getattr(raw, "read1", None)
    pieces = (iter(lambda: read(download.CHUNK, decode_content=False), b"") if callable(read)
              else raw.stream(endpoint.SMALL, decode_content=False))
    while True:
        deployment.check_setting("Continue download address", url)
        piece = next(pieces, b"")
        # A front may have appeared while the read blocked. Do not write or adopt that download.
        deployment.check_setting("Continue download address", url)
        if not piece:
            return
        yield piece


def public_opener(url: str, headers, timeout: float) -> endpoint.Reply:
    """Open a Node.js or VSIX archive. Never hand the downloader a redirect to follow."""
    deployment.check_setting("Continue download address", url)
    response = egress.safe_fetch(url, headers=headers, timeout=timeout, stream=True, allow_redirects=False)
    if 300 <= response.status_code < 400:
        response.close()
        raise download.DownloadError("Continue downloads do not follow redirects")
    return endpoint.Reply(response.status_code, response.headers, _chunks(response.raw, url), response.close)

"""Exercise the real Continue download path with only the HTTP response or the network stood in for."""
from __future__ import annotations

import hashlib
import socket
from unittest.mock import Mock, call

import pytest

from liminal_libs import deployment, egress
from liminal_libs.machines import download, endpoint
from liminal_libs.machines.ai import Outside
from liminal_libs.machines.terminal import Cancelled
from plugin_platform_continue import ContinuePlugin, constants, downloads

NODE = constants.NODE_DIST + constants.NODE_ARCHIVES["windows", "x64"][0]
VSIX = constants.vsix_url("win32-x64")
DATA = b"archive"


def source(url=NODE):
    return download.Source(url, "package.zip", len(DATA), hashlib.sha256(DATA).hexdigest())


@pytest.fixture
def plugin(tmp_path):
    return ContinuePlugin(Outside(home=tmp_path, env={}))


@pytest.fixture
def fetch(monkeypatch):
    send = Mock()
    response = send.return_value
    response.status_code, response.headers = 200, {}
    response.raw.read1.side_effect = [DATA[:2], DATA[2:], b""]
    monkeypatch.setattr(egress, "safe_fetch", send)
    return send


@pytest.mark.parametrize("url", [NODE, VSIX])
def test_default_opener_streams_public_downloads_and_closes(plugin, fetch, url):
    assert plugin.fetch(source(url)).read_bytes() == DATA
    fetch.assert_called_once_with(url, headers={"User-Agent": download.USER_AGENT, "Accept": "*/*",
                                                "Accept-Encoding": "identity"},
                                  timeout=download.READ_S, stream=True, allow_redirects=False)
    assert fetch.return_value.raw.read1.call_args_list == [call(download.CHUNK, decode_content=False)] * 3
    fetch.return_value.close.assert_called_once_with()


def test_resume_preserves_range_and_digest_with_older_reader(plugin, fetch, tmp_path):
    (tmp_path / "package.zip.part").write_bytes(DATA[:2])
    response = fetch.return_value
    response.status_code, response.headers = 206, {"Content-Range": "bytes 2-6/7"}
    response.raw.read1 = None
    response.raw.stream.return_value = iter([DATA[2:]])
    assert plugin.fetch(source(), folder=tmp_path).read_bytes() == DATA
    assert fetch.call_args.kwargs["headers"]["Range"] == "bytes=2-"
    response.raw.stream.assert_called_once_with(endpoint.SMALL, decode_content=False)
    response.close.assert_called_once_with()


def test_no_redirect_even_to_same_host_and_no_read_of_its_body(plugin, fetch):
    response = fetch.return_value
    response.status_code, response.headers = 302, {"Location": "/more"}
    with pytest.raises(download.DownloadError, match="redirect"):
        plugin.fetch(source(VSIX))
    fetch.assert_called_once()
    response.raw.read1.assert_not_called()
    response.close.assert_called_once_with()


@pytest.mark.parametrize("body", [DATA + b"x", DATA[::-1]])
def test_size_and_digest_still_enforced_and_stream_closed(plugin, fetch, body):
    fetch.return_value.raw.read1.side_effect = [body, b""]
    with pytest.raises(download.ChecksumError):
        plugin.fetch(source())
    fetch.return_value.close.assert_called_once_with()


def test_cancel_releases_stream_without_waiting_for_next_chunk(plugin, fetch):
    response = fetch.return_value
    with pytest.raises(Cancelled):
        plugin.fetch(source(), cancel=lambda: response.raw.read1.called)
    response.raw.read1.assert_called_once()
    response.close.assert_called_once_with()


def test_check_current_mode_before_sending_and_resuming_stream(fetch, monkeypatch):
    reply = downloads.public_opener(NODE, {}, 1)
    try:
        assert next(reply.chunks) == DATA[:2]
        monkeypatch.setattr(deployment, "_mode", "hosted")
        with pytest.raises(PermissionError):
            next(reply.chunks)
        fetch.return_value.raw.read1.assert_called_once()
        with pytest.raises(PermissionError):
            downloads.public_opener(VSIX, {}, 1)
        fetch.assert_called_once()
    finally:
        reply.close()


def test_switch_during_read_stops_before_write(plugin, fetch, tmp_path, monkeypatch):
    def receive(*args, **kwargs):
        monkeypatch.setattr(deployment, "_mode", "hosted")
        return DATA

    fetch.return_value.raw.read1.side_effect = receive
    with pytest.raises(download.DownloadError, match="hosted"):
        plugin.fetch(source(), folder=tmp_path)
    assert (tmp_path / "package.zip.part").read_bytes() == b""
    fetch.return_value.close.assert_called_once_with()


def test_public_refusal_has_no_transport_fallback(plugin, fetch, monkeypatch):
    fetch.side_effect = egress.UnsafeURL("refused")
    monkeypatch.setattr(download, "_requests_opener", lambda *args: pytest.fail("ordinary opener reached"))
    with pytest.raises(download.DownloadError, match="refused"):
        plugin.fetch(source())
    fetch.assert_called_once()


def test_mixed_dns_answer_never_connects(plugin, monkeypatch):
    lookup, sock = Mock(), Mock()
    sock.connect.side_effect = OSError("stand-in")
    lookup.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443)) for ip in ("8.8.8.8", "127.0.0.1")]
    monkeypatch.setattr(socket, "getaddrinfo", lookup)
    monkeypatch.setattr(endpoint, "_socket", lambda *args: sock)
    with pytest.raises(download.DownloadError):
        plugin.fetch(source())
    lookup.assert_called_once()
    sock.connect.assert_not_called()

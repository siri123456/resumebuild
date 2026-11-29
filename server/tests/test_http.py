"""Live smoke test: the real streamable-HTTP server, a real MCP client, and the PDF download link."""

import asyncio
import json
import socket
import threading
import time
import urllib.error
import urllib.request

import pytest
import uvicorn
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client

from resumebuild import storage
from resumebuild.server import mcp


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def live_server(tmp_path, monkeypatch):
    port = _free_port()
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setenv("RESUMEBUILD_USER", "smoke")
    monkeypatch.setenv("RESUMEBUILD_PUBLIC_URL", f"http://127.0.0.1:{port}")
    server = uvicorn.Server(uvicorn.Config(mcp.streamable_http_app(), host="127.0.0.1",
                                           port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started:
        assert time.time() < deadline, "server did not start"
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


def _payload(result) -> dict:
    if getattr(result, "structured_content", None):
        sc = result.structured_content
        return sc.get("result", sc) if isinstance(sc, dict) else sc
    return json.loads(result.content[0].text)


async def _session_flow(base: str) -> dict:
    async with streamable_http_client(f"{base}/mcp") as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            names = {t.name for t in (await session.list_tools()).tools}
            assert {"score_resume", "save_resume", "render_resume", "export_pdf"} <= names

            resume = {"contact": {"name": "Asha Rao", "email": "a@example.com"},
                      "experience": [{"title": "Lead SDET", "company": "Acme", "start": "Jan 2022",
                                      "bullets": ["Cut regression time by 70%"]}],
                      "skills": ["Playwright"]}
            saved = _payload(await session.call_tool("save_resume", {"resume": resume}))
            exported = await session.call_tool("export_pdf", {"resume_id": saved["id"]})
            assert not getattr(exported, "is_error", False), exported
            return _payload(exported)


def test_http_end_to_end_pdf_download(live_server):
    out = asyncio.run(_session_flow(live_server))
    assert out["url"].startswith(live_server + "/files/")
    with urllib.request.urlopen(out["url"]) as resp:
        assert resp.headers["Content-Type"] == "application/pdf"
        assert "Asha_Rao_Resume.pdf" in resp.headers["Content-Disposition"]
        assert resp.read().startswith(b"%PDF")

    with pytest.raises(urllib.error.HTTPError) as err:
        urllib.request.urlopen(out["url"][:-3] + "xyz")
    assert err.value.code == 404

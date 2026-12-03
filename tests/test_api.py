from pathlib import Path

from fastapi.testclient import TestClient

from royalty.api import app

client = TestClient(app)
STATEMENTS = Path(__file__).parent.parent / "data" / "statements"


def post(name: str, body: bytes):
    return client.post("/statements", params={"file": name}, content=body)


def test_health():
    assert client.get("/health").json() == {"status": "ok", "works": 40, "llm": None}


def test_processes_a_statement():
    r = post("harbour_2026Q3.csv", (STATEMENTS / "harbour_2026Q3.csv").read_bytes())
    assert r.status_code == 200
    body = r.json()
    assert (body["format"], body["payable"], body["summary"]["lines"]) == ("harbour", False, 14)


def test_excel_bom_is_accepted():
    data = "﻿".encode() + (STATEMENTS / "pacific_2026H1.csv").read_bytes()
    assert post("pacific.csv", data).json()["format"] == "pacific"


def test_unknown_format_is_422():
    r = post("x.csv", b"song;money\nA;1,00\n")
    assert r.status_code == 422
    assert r.json()["detail"] == "unknown statement format"


def test_unreadable_amount_is_422():
    body = b"track_title,performer,isrc,streams,revenue_usd\nSong,P,ZZ,1,lots\n"
    r = post("x.csv", body)
    assert r.status_code == 422
    assert "lots" in r.json()["detail"]


def test_not_utf8_is_415():
    assert post("x.csv", "Café".encode("latin-1")).status_code == 415


def test_file_name_is_required():
    assert client.post("/statements", content=b"x").status_code == 422

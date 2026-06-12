#!/usr/bin/env python3
"""Integration test runner for all microservice APIs (direct ports 8001-8006)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass, field
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = "http://localhost"
PASSWORD = "TestPass123!"
TIMEOUT = 30


@dataclass
class Result:
    name: str
    method: str
    path: str
    port: int
    ok: bool
    status: int | None = None
    detail: str = ""


@dataclass
class State:
    email: str = ""
    user_id: str = ""
    tenant_id: str = ""
    access_token: str = ""
    refresh_token: str = ""
    collection_id: str = ""
    document_id: str = ""
    chat_session_id: str = ""
    notification_id: str = ""
    reset_token: str = ""
    results: list[Result] = field(default_factory=list)


def request(
    method: str,
    port: int,
    path: str,
    *,
    body: dict | None = None,
    headers: dict | None = None,
    expected: set[int] | None = None,
) -> tuple[int, Any]:
    url = f"{BASE}:{port}{path}"
    data = json.dumps(body).encode() if body is not None else None
    hdrs = {"Content-Type": "application/json", **(headers or {})}
    req = Request(url, data=data, headers=hdrs, method=method)
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            raw = resp.read().decode()
            payload = json.loads(raw) if raw else None
            return resp.status, payload
    except HTTPError as exc:
        raw = exc.read().decode()
        try:
            payload = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            payload = raw
        return exc.code, payload


def record(state: State, name: str, method: str, port: int, path: str, ok: bool, status: int | None, detail: str = "") -> None:
    state.results.append(Result(name, method, path, port, ok, status, detail))


def call(
    state: State,
    name: str,
    method: str,
    port: int,
    path: str,
    *,
    body: dict | None = None,
    headers: dict | None = None,
    expected: set[int] | None = None,
) -> tuple[int, Any]:
    expected = expected or {200, 201, 204}
    try:
        status, payload = request(method, port, path, body=body, headers=headers)
        ok = status in expected
        detail = "" if ok else str(payload)[:200]
        record(state, name, method, port, path, ok, status, detail)
        return status, payload
    except URLError as exc:
        record(state, name, method, port, path, False, None, str(exc))
        return 0, None


def ctx_headers(state: State, token: bool = True) -> dict[str, str]:
    hdrs = {
        "X-User-Id": state.user_id,
        "X-Tenant-Id": state.tenant_id,
        "X-Roles": "member",
    }
    if token and state.access_token:
        hdrs["Authorization"] = f"Bearer {state.access_token}"
    return hdrs


def docker_psql(sql: str, db: str = "auth_db") -> str:
    proc = subprocess.run(
        ["docker", "exec", "kb-postgres", "psql", "-U", "postgres", "-d", db, "-tAc", sql],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return (proc.stdout or "").strip()


def fetch_otp_from_logs(email: str, retries: int = 8) -> str:
    pattern = re.compile(r"Your verification code is: (\d{6})")
    for _ in range(retries):
        otp = fetch_otp_from_db(email)
        if otp:
            return otp
        proc = subprocess.run(
            ["docker", "logs", "kb-notification-service", "--tail", "200"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        matches = pattern.findall(proc.stdout or "")
        if matches:
            return matches[-1]
        time.sleep(1.5)
    raise RuntimeError(f"OTP not found for {email}")


def fetch_otp_from_db(email: str) -> str | None:
    proc = subprocess.run(
        [
            "docker",
            "exec",
            "kb-postgres",
            "psql",
            "-U",
            "postgres",
            "-d",
            "notification_db",
            "-tAc",
            f"SELECT body FROM notifications WHERE body LIKE '%{email}%' ORDER BY created_at DESC LIMIT 1",
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    match = re.search(r"Your verification code is: (\d{6})", proc.stdout or "")
    return match.group(1) if match else None


def fetch_reset_token_from_logs(retries: int = 8) -> str:
    pattern = re.compile(r"enter this token manually: ([A-Za-z0-9_-]+)")
    for _ in range(retries):
        proc = subprocess.run(
            [
                "docker",
                "exec",
                "kb-postgres",
                "psql",
                "-U",
                "postgres",
                "-d",
                "notification_db",
                "-tAc",
                "SELECT body FROM notifications WHERE body LIKE '%token manually%' ORDER BY created_at DESC LIMIT 1",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        matches = pattern.findall(proc.stdout or "")
        if matches:
            return matches[-1]
        proc = subprocess.run(
            ["docker", "logs", "kb-notification-service", "--tail", "200"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        matches = pattern.findall(proc.stdout or "")
        if matches:
            return matches[-1]
        time.sleep(1.5)
    raise RuntimeError("Password reset token not found in notification logs")


def test_health(state: State) -> None:
    services = [
        ("auth", 8001),
        ("user", 8002),
        ("document", 8003),
        ("ai", 8004),
        ("chat", 8005),
        ("notification", 8006),
    ]
    for name, port in services:
        call(state, f"{name} /health", "GET", port, "/health", expected={200})
        call(state, f"{name} /ready", "GET", port, "/ready", expected={200, 503})


def test_auth_flow(state: State) -> None:
    state.email = f"apitest_{uuid.uuid4().hex[:10]}@example.com"

    status, payload = call(
        state,
        "auth signup",
        "POST",
        8001,
        "/api/v1/auth/signup",
        body={"name": "API Test User", "email": state.email, "password": PASSWORD},
        expected={201},
    )
    if payload and isinstance(payload, dict):
        state.user_id = str(payload["user_id"])

    time.sleep(3)

    state.tenant_id = docker_psql(
        f"SELECT default_tenant_id FROM users WHERE email='{state.email}'"
    )
    if not state.tenant_id:
        record(state, "auth tenant lookup", "SQL", 0, "postgres", False, None, "tenant_id missing")

    otp = fetch_otp_from_logs(state.email)
    call(
        state,
        "auth verify-otp",
        "POST",
        8001,
        "/api/v1/auth/verify-otp",
        body={"email": state.email, "otp": otp},
        expected={200},
    )

    status, payload = call(
        state,
        "auth login",
        "POST",
        8001,
        "/api/v1/auth/login",
        body={"email": state.email, "password": PASSWORD},
        expected={200},
    )
    if payload:
        state.access_token = payload["access_token"]
        state.refresh_token = payload["refresh_token"]
        state.user_id = str(payload.get("user_id", state.user_id))

    call(state, "auth jwks", "GET", 8001, "/api/v1/auth/.well-known/jwks.json", expected={200})
    call(state, "auth me/roles", "GET", 8001, "/api/v1/auth/me/roles", headers=ctx_headers(state), expected={200})
    call(
        state,
        "auth me/permissions",
        "GET",
        8001,
        "/api/v1/auth/me/permissions",
        headers=ctx_headers(state),
        expected={200},
    )
    call(
        state,
        "auth admin/ping (expect 403)",
        "GET",
        8001,
        "/api/v1/auth/admin/ping",
        headers=ctx_headers(state),
        expected={403},
    )
    call(
        state,
        "auth documents/ping",
        "GET",
        8001,
        "/api/v1/auth/documents/ping",
        headers=ctx_headers(state),
        expected={200},
    )

    status, payload = call(
        state,
        "auth refresh",
        "POST",
        8001,
        "/api/v1/auth/refresh",
        body={"refresh_token": state.refresh_token},
        expected={200},
    )
    if payload:
        state.access_token = payload["access_token"]
        state.refresh_token = payload["refresh_token"]

    call(
        state,
        "auth resend-otp (expect 409 verified)",
        "POST",
        8001,
        "/api/v1/auth/resend-otp",
        body={"email": state.email, "purpose": "signup"},
        expected={409},
    )


def test_user_service(state: State) -> None:
    time.sleep(2)
    call(
        state,
        "user get me",
        "GET",
        8002,
        "/api/v1/users/me",
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    call(
        state,
        "user patch me",
        "PATCH",
        8002,
        "/api/v1/users/me",
        body={"full_name": "API Test Updated"},
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    call(
        state,
        "user get by id",
        "GET",
        8002,
        f"/api/v1/users/{state.user_id}",
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    status, payload = call(
        state,
        "tenant create",
        "POST",
        8002,
        "/api/v1/tenants",
        body={"name": "Test Workspace"},
        headers=ctx_headers(state, token=False),
        expected={201},
    )
    tenant_id = str(payload["id"]) if payload else state.tenant_id
    call(
        state,
        "tenant list",
        "GET",
        8002,
        "/api/v1/tenants",
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    call(
        state,
        "tenant get",
        "GET",
        8002,
        f"/api/v1/tenants/{tenant_id}",
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    call(
        state,
        "tenant patch",
        "PATCH",
        8002,
        f"/api/v1/tenants/{tenant_id}",
        body={"name": "Test Workspace Updated"},
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    call(
        state,
        "tenant members list",
        "GET",
        8002,
        f"/api/v1/tenants/{tenant_id}/members",
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    call(
        state,
        "tenant rbac",
        "GET",
        8002,
        f"/api/v1/tenants/{tenant_id}/rbac",
        headers=ctx_headers(state, token=False),
        expected={200},
    )


def test_document_service(state: State) -> None:
    hdrs = ctx_headers(state, token=False)
    status, payload = call(
        state,
        "collection create",
        "POST",
        8003,
        "/api/v1/collections",
        body={"name": "Test Collection", "description": "API test"},
        headers=hdrs,
        expected={201},
    )
    if payload:
        state.collection_id = str(payload["id"])

    call(state, "collection list", "GET", 8003, "/api/v1/collections", headers=hdrs, expected={200})
    call(
        state,
        "collection get",
        "GET",
        8003,
        f"/api/v1/collections/{state.collection_id}",
        headers=hdrs,
        expected={200},
    )
    call(
        state,
        "collection patch",
        "PATCH",
        8003,
        f"/api/v1/collections/{state.collection_id}",
        body={"description": "Updated"},
        headers=hdrs,
        expected={200},
    )

    status, payload = call(
        state,
        "document upload",
        "POST",
        8003,
        "/api/v1/documents",
        body={
            "title": "Test Doc",
            "filename": "test.pdf",
            "mime_type": "application/pdf",
            "file_size": 1024,
            "collection_id": state.collection_id,
        },
        headers=hdrs,
        expected={201},
    )
    if payload and "document" in payload:
        state.document_id = str(payload["document"]["id"])

    call(state, "document list", "GET", 8003, "/api/v1/documents", headers=hdrs, expected={200})
    call(
        state,
        "document get",
        "GET",
        8003,
        f"/api/v1/documents/{state.document_id}",
        headers=hdrs,
        expected={200},
    )
    call(
        state,
        "document status patch",
        "PATCH",
        8003,
        f"/api/v1/documents/{state.document_id}/status",
        body={"status": "parsed"},
        headers=hdrs,
        expected={200},
    )


def test_ai_service(state: State) -> None:
    chunk_id = str(uuid.uuid4())
    call(
        state,
        "ai embed",
        "POST",
        8004,
        "/api/v1/ai/embed",
        body={
            "text": "Knowledge base integration test chunk.",
            "tenant_id": state.tenant_id,
            "document_id": state.document_id or str(uuid.uuid4()),
            "chunk_id": chunk_id,
        },
        expected={200},
    )
    call(
        state,
        "ai retrieve",
        "POST",
        8004,
        "/api/v1/ai/retrieve",
        body={
            "query": "integration test",
            "tenant_id": state.tenant_id,
            "top_k": 3,
        },
        expected={200},
    )
    call(
        state,
        "ai index",
        "POST",
        8004,
        "/api/v1/ai/index",
        body={
            "document_id": state.document_id or str(uuid.uuid4()),
            "tenant_id": state.tenant_id,
            "chunk_ids": [chunk_id],
        },
        expected={200},
    )


def test_chat_service(state: State) -> None:
    status, payload = call(
        state,
        "chat create session",
        "POST",
        8005,
        "/api/v1/chats",
        body={
            "tenant_id": state.tenant_id,
            "user_id": state.user_id,
            "title": "API Test Chat",
        },
        expected={200},
    )
    if payload:
        state.chat_session_id = str(payload["id"])

    call(
        state,
        "chat list",
        "GET",
        8005,
        f"/api/v1/chats?tenant_id={state.tenant_id}&user_id={state.user_id}",
        expected={200},
    )
    call(
        state,
        "chat history",
        "GET",
        8005,
        f"/api/v1/chats/{state.chat_session_id}?tenant_id={state.tenant_id}",
        expected={200},
    )
    call(
        state,
        "chat send message",
        "POST",
        8005,
        f"/api/v1/chats/{state.chat_session_id}/messages?tenant_id={state.tenant_id}",
        body={"content": "Hello, what is in my knowledge base?", "user_id": state.user_id},
        expected={200},
    )


def test_notification_service(state: State) -> None:
    call(
        state,
        "notification test-email otp",
        "POST",
        8006,
        "/api/v1/notifications/test-email",
        body={"email": state.email, "template": "otp_email"},
        expected={202},
    )
    call(
        state,
        "notification test-email welcome",
        "POST",
        8006,
        "/api/v1/notifications/test-email",
        body={"email": state.email, "template": "welcome_email"},
        expected={202},
    )
    status, payload = call(
        state,
        "notification list",
        "GET",
        8006,
        "/api/v1/notifications",
        headers=ctx_headers(state, token=False),
        expected={200},
    )
    if payload and len(payload) > 0:
        state.notification_id = str(payload[0]["id"])
        call(
            state,
            "notification mark read",
            "PATCH",
            8006,
            f"/api/v1/notifications/{state.notification_id}/read",
            headers=ctx_headers(state, token=False),
            expected={200},
        )


def test_password_and_logout(state: State) -> None:
    call(
        state,
        "auth forgot-password",
        "POST",
        8001,
        "/api/v1/auth/forgot-password",
        body={"email": state.email},
        expected={200},
    )
    time.sleep(2)
    try:
        state.reset_token = fetch_reset_token_from_logs()
        new_password = "NewTestPass456!"
        call(
            state,
            "auth reset-password",
            "POST",
            8001,
            "/api/v1/auth/reset-password",
            body={"token": state.reset_token, "new_password": new_password},
            expected={200},
        )
        status, payload = call(
            state,
            "auth login new password",
            "POST",
            8001,
            "/api/v1/auth/login",
            body={"email": state.email, "password": new_password},
            expected={200},
        )
        if payload:
            state.access_token = payload["access_token"]
    except RuntimeError as exc:
        record(state, "password reset token", "LOG", 0, "notification", False, None, str(exc))

    req = Request(
        f"{BASE}:8001/api/v1/auth/logout",
        headers={
            "Authorization": f"Bearer {state.access_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            record(state, "auth logout", "POST", 8001, "/api/v1/auth/logout", resp.status == 204, resp.status)
    except HTTPError as exc:
        record(state, "auth logout", "POST", 8001, "/api/v1/auth/logout", exc.code == 204, exc.code, exc.read().decode()[:200])

    call(
        state,
        "document delete",
        "DELETE",
        8003,
        f"/api/v1/documents/{state.document_id}",
        headers=ctx_headers(state, token=False),
        expected={204},
    )
    call(
        state,
        "collection delete",
        "DELETE",
        8003,
        f"/api/v1/collections/{state.collection_id}",
        headers=ctx_headers(state, token=False),
        expected={204},
    )


def main() -> int:
    state = State()
    print("=== API Integration Tests ===\n")

    test_health(state)
    test_auth_flow(state)
    test_user_service(state)
    test_document_service(state)
    test_ai_service(state)
    test_chat_service(state)
    test_notification_service(state)
    test_password_and_logout(state)

    passed = sum(1 for r in state.results if r.ok)
    failed = [r for r in state.results if not r.ok]

    print(f"\nResults: {passed}/{len(state.results)} passed\n")
    for r in state.results:
        mark = "PASS" if r.ok else "FAIL"
        print(f"  [{mark}] {r.name} -> {r.status} {r.path}")
        if not r.ok and r.detail:
            print(f"         {r.detail}")

    if failed:
        print(f"\n{len(failed)} failure(s)")
        return 1
    print("\nAll tests passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Synchronous and asyncio Amem clients for Python 3.10+."""
import asyncio
from functools import wraps
import json
import math
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class AmemError(Exception):
    def __init__(self, status: int, code: str, message: str = "Amem request failed"):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


class AmemClient:
    def __init__(self, api_key: str, subject: str, kind: str = "user",
                 base_url: str = "https://alprouter.com/api/v1", *, timeout: float = 150):
        url = urlsplit(base_url)
        if url.scheme != "https" and not (url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1", "::1")):
            raise ValueError("Use HTTPS or a loopback endpoint")
        if not api_key or not re.fullmatch(r"[!-~]{1,128}", subject) or kind not in ("user", "agent", "group"):
            raise ValueError("Provide credentials and a subject of 1–128 visible ASCII characters")
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be positive and finite")
        self._url = base_url.rstrip("/") + "/memory"
        self._auth = {"Authorization": "Bearer " + api_key}
        self._subject = {"x-alprouter-memory-" + kind: subject}
        self._timeout = timeout
        self._http = build_opener(_NoRedirect)

    def _request(self, method, path, body=None, *, project_model=False, agent_tools=False, scoped=True, retry=False):
        data = json.dumps(body).encode() if body is not None else None
        headers = dict(self._auth)
        if scoped:
            headers.update(self._subject)
        if data is not None:
            headers["Content-Type"] = "application/json"
        if agent_tools:
            headers["x-alprouter-amem-audience"] = "agent"
        if project_model:
            headers["x-alprouter-amem-model"] = "project"
        request = Request(self._url + path, data=data, headers=headers, method=method)
        for attempt in range(3):
            try:
                with self._http.open(request, timeout=self._timeout) as response:
                    return None if response.status == 204 else json.load(response)
            except HTTPError as error:
                with error:
                    backoff = 0.1 * 2 ** attempt
                    try:
                        backoff = max(backoff, float(error.headers.get("Retry-After", 0)))
                    except ValueError:
                        pass
                    transient = error.code == 429 or 500 <= error.code <= 599
                    if not (retry and attempt < 2 and transient and backoff <= self._timeout):
                        try:
                            detail = json.load(error)["error"]
                            code = detail.get("code") or "http_error"
                            message = detail.get("message") or "Amem request failed"
                        except (AttributeError, KeyError, ValueError, TypeError):
                            code, message = "http_error", "Amem request failed"
                        raise AmemError(error.code, code, message) from None
                time.sleep(backoff)

    def run(self, operation, *, project_model=False, agent_tools=False):
        action = operation["action"]
        retry = action in ("get", "knowledge", "history", "provenance", "list", "profile", "settings", "traverse", "job")
        retry = retry or (action == "export" and bool(operation.get("asOf")))
        return self._request("POST", "/facts", operation, project_model=project_model, agent_tools=agent_tools, retry=retry)

    def get_preferences(self):
        return self._request("GET", "/preferences", retry=True)

    def put_preferences(self, body):
        return self._request("PUT", "/preferences", body)

    def delete_preferences(self):
        return self._request("DELETE", "/preferences")

    def report_savings(self, body):
        return self._request("POST", "/savings", body, scoped=False)

    def events(self, query=None):
        params = urlencode(query or {})
        return self._request("GET", "/events" + ("?" + params if params else ""), scoped=False, retry=True)

    def withdraw(self):
        return self._request("DELETE", "/facts")

    def withdraw_all(self):
        return self._request("DELETE", "")


class AsyncAmemClient:
    def __init__(self, api_key: str, subject: str, kind: str = "user",
                 base_url: str = "https://alprouter.com/api/v1", *, timeout: float = 150):
        self._client = AmemClient(api_key, subject, kind, base_url, timeout=timeout)


def _fact_method(action, optional):
    def call(self, body, *, project_model=False):
        return self.run({**body, "action": action}, project_model=project_model)

    def with_defaults(self, body=None, *, project_model=False):
        return call(self, {} if body is None else body, project_model=project_model)

    method = with_defaults if optional else call
    method.__name__ = "import_" if action == "import" else action
    return method


def _async_method(method):
    @wraps(method)
    async def call(self, *args, **kwargs):
        return await asyncio.to_thread(method, self._client, *args, **kwargs)
    return call


for _action in ("add", "import", "capture", "extract", "document", "answer", "search", "traverse",
                "get", "knowledge", "retire", "history", "provenance", "list", "configure", "settings", "export", "structured_export", "enqueue",
                "job", "cancel", "summary", "profile", "review", "forget", "feedback", "consolidate"):
    _method = _fact_method(_action, _action in ("list", "settings", "export", "summary", "profile"))
    setattr(AmemClient, _method.__name__, _method)

for _name, _method in vars(AmemClient).items():
    if not _name.startswith("_"):
        setattr(AsyncAmemClient, _name, _async_method(_method))

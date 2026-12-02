"""NetworkOptimizer: makes the suite fast and stable on slow networks.

* blocks third-party telemetry calls the tests do not need (events.backtrace.io)
* keeps SauceDemo's static files (/assets/*.js, *.css, images) in memory after the first
  download, so every new scenario does not download the same JavaScript bundle again.

Cookies, local storage and the cart are NOT shared: each scenario still gets an isolated
browser context. Only immutable static files are reused.
"""
from __future__ import annotations

from playwright.sync_api import BrowserContext, Route


class NetworkOptimizer:
    BLOCKED_HOSTS = ("events.backtrace.io",)

    def __init__(self) -> None:
        self._cache: dict[str, tuple[int, dict, bytes]] = {}

    def apply(self, context: BrowserContext, cache_assets: bool = True) -> None:
        for host in self.BLOCKED_HOSTS:
            context.route(f"**://{host}/**", lambda route: route.abort())
        if cache_assets:
            context.route("**/assets/**", self._serve_from_cache)
            context.route("**/static/media/**", self._serve_from_cache)

    def _serve_from_cache(self, route: Route) -> None:
        url = route.request.url
        if url not in self._cache:
            response = route.fetch()
            if not response.ok:
                route.fulfill(response=response)
                return
            # body() is already decoded, so the original encoding/length headers no longer apply
            headers = {k: v for k, v in response.headers.items()
                       if k.lower() not in ("content-encoding", "content-length", "transfer-encoding")}
            self._cache[url] = (response.status, headers, response.body())
        status, headers, body = self._cache[url]
        route.fulfill(status=status, headers=headers, body=body)

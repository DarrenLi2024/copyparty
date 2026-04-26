"""Compatibility layer for FastAPI in environments where the package is unavailable."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

try:  # pragma: no cover - executed when FastAPI exists
    from fastapi import APIRouter, FastAPI
except Exception:  # pragma: no cover - fallback for this sandbox

    @dataclass
    class _Route:
        method: str
        path: str
        handler_name: str

    class APIRouter:
        def __init__(self, prefix: str = "", tags: Optional[List[str]] = None) -> None:
            self.prefix = prefix
            self.tags = tags or []
            self.routes: List[_Route] = []

        def _register(self, method: str, path: str, func: Callable[..., Any]) -> Callable[..., Any]:
            self.routes.append(_Route(method=method, path=self.prefix + path, handler_name=func.__name__))
            return func

        def post(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
            return lambda func: self._register("POST", path, func)

        def get(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
            return lambda func: self._register("GET", path, func)

    class FastAPI:
        def __init__(self, title: str) -> None:
            self.title = title
            self.routes: List[_Route] = []

        def include_router(self, router: APIRouter) -> None:
            self.routes.extend(router.routes)

        def route_map(self) -> Dict[str, List[str]]:
            out: Dict[str, List[str]] = {}
            for route in self.routes:
                out.setdefault(route.method, []).append(route.path)
            return out

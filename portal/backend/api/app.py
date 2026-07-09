"""FastAPI application for the admin portal."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from agent.state.access_state_manager import AccessStateManager
from portal.backend.api.portal_snapshot import PortalSnapshotStore

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app(
    access_state_manager: AccessStateManager,
    portal_snapshot: PortalSnapshotStore,
) -> FastAPI:
    app = FastAPI(title="WorkspaceAgent Admin Portal", version="0.1.0")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/status")
    def get_status() -> dict:
        access_state = access_state_manager.get_state().value
        return portal_snapshot.get_status_payload(access_state)

    @app.post("/approve")
    def approve() -> dict:
        state = access_state_manager.approve()
        return {"access_state": state.value}

    @app.post("/block")
    def block() -> dict:
        state = access_state_manager.block()
        return {"access_state": state.value}

    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
    return app

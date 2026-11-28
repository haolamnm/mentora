"""Whiteboard v2 elements, legacy ink compatibility and payload bounds."""

from helpers import book, login

PEN = {
    "id": "pen-1",
    "kind": "stroke",
    "tool": "pen",
    "color": "#2346D5",
    "width": 3,
    "points": [{"x": 0.1, "y": 0.2}, {"x": 0.4, "y": 0.5}],
}
HIGHLIGHTER = {
    "id": "hl-1",
    "kind": "stroke",
    "tool": "highlighter",
    "color": "#FFE45C",
    "width": 14,
    "points": [{"x": 0.2, "y": 0.3}, {"x": 0.8, "y": 0.3}],
}
SHAPE = {
    "id": "shape-1",
    "kind": "shape",
    "shape": "arrow",
    "x1": 0.1,
    "y1": 0.1,
    "x2": 0.6,
    "y2": 0.4,
    "color": "#18223B",
    "width": 2,
    "fill": None,
}
TEXT = {
    "id": "text-1",
    "kind": "text",
    "x": 0.05,
    "y": 0.7,
    "text": "Balance factor",
    "color": "#18223B",
    "font_size": 20,
}
STICKY = {
    "id": "note-1",
    "kind": "sticky",
    "x": 0.65,
    "y": 0.6,
    "width": 0.2,
    "height": 0.15,
    "text": "Review rotations",
    "color": "#FFE45C",
}
BOARD = {
    "version": 2,
    "background": "grid",
    "elements": [PEN, HIGHLIGHTER, SHAPE, TEXT, STICKY],
}


def open_workspace(client):
    login(client)
    _, booking_id = book(client)
    response = client.post(f"/api/bookings/{booking_id}/workspace")
    assert response.status_code == 200, response.text
    return response.json()["id"]


def save(client, workspace_id, board, expected=0):
    return client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={
            "expected_version": expected,
            "notes": "Whiteboard contract notes.",
            "whiteboard": board,
        },
    )


def test_v2_elements_roundtrip_and_reload(client):
    workspace_id = open_workspace(client)
    response = save(client, workspace_id, BOARD)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["whiteboard"] == BOARD

    reloaded = client.get(f"/api/workspaces/{workspace_id}").json()
    assert reloaded["whiteboard"] == BOARD
    history = client.get(f"/api/workspaces/{workspace_id}/versions").json()
    assert history["items"][0]["whiteboard_elements"] == 5
    assert history["items"][0]["whiteboard_strokes"] == 0


def test_legacy_strokes_are_converted_without_losing_ink(client):
    workspace_id = open_workspace(client)
    legacy = {
        "strokes": [
            {"points": [{"x": 0.2, "y": 0.3}, {"x": 0.7, "y": 0.6}]},
            {"points": [{"x": 0.1, "y": 0.9}]},
        ]
    }
    response = save(client, workspace_id, legacy)
    assert response.status_code == 200, response.text
    board = response.json()["whiteboard"]
    assert board["version"] == 2
    assert board["background"] == "dots"
    assert [element["kind"] for element in board["elements"]] == ["stroke", "stroke"]
    assert board["elements"][0]["id"] == "legacy-0"
    assert board["elements"][0]["tool"] == "pen"
    assert board["elements"][0]["color"] == "#18223B"
    assert board["elements"][0]["points"] == legacy["strokes"][0]["points"]


def test_invalid_elements_are_rejected_before_storage(client):
    workspace_id = open_workspace(client)
    cases = [
        {**BOARD, "elements": [{**PEN, "color": "blue"}]},
        {**BOARD, "elements": [{**PEN, "tool": "marker"}]},
        {**BOARD, "elements": [{**PEN, "id": "same"}, {**HIGHLIGHTER, "id": "same"}]},
        {**BOARD, "elements": [{**SHAPE, "x2": 2}]},
        {**BOARD, "elements": [{**TEXT, "text": "x" * 2001}]},
        {
            **BOARD,
            "elements": [
                {
                    **PEN,
                    "id": f"pen-{n}",
                    "points": [{"x": 0.1, "y": 0.1}] * 2000,
                }
                for n in range(11)
            ],
        },
        {
            **BOARD,
            "elements": [
                {"id": f"note-{n}", "kind": "sticky", "x": 0.1, "y": 0.1}
                for n in range(201)
            ],
        },
    ]
    for board in cases:
        response = save(client, workspace_id, board)
        assert response.status_code == 422, response.text
    snapshot = client.get(f"/api/workspaces/{workspace_id}").json()
    assert snapshot["current_version"] == 0
    assert snapshot["whiteboard"]["elements"] == []


def test_zoom_is_not_part_of_the_saved_board(client):
    """Viewport state belongs to each user; the contract rejects it as content."""
    workspace_id = open_workspace(client)
    response = save(
        client,
        workspace_id,
        {**BOARD, "zoom": 2, "pan": {"x": 10, "y": 20}},
    )
    assert response.status_code == 422

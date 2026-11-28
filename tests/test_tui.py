import asyncio

from murasaki.tui import MurasakiTUI


def test_reference_tui_has_operational_navigation():
    actions = {action for _, action in MurasakiTUI.MENU}
    assert {"run", "agents", "search", "discover", "filter", "settings", "analytics"} <= actions
    assert len(MurasakiTUI.MENU) == 10


def test_tui_mounts_command_center():
    async def exercise_app():
        app = MurasakiTUI()
        async with app.run_test(size=(120, 42)) as pilot:
            assert app.query_one("#menu-run")
            assert app.query_one("#task-input")
            assert app.query_one("#console")
            await pilot.press("q")

    asyncio.run(exercise_app())

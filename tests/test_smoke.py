from spyfall_cards.cli import main


def test_main_returns_zero_for_help() -> None:
    assert main(["--help"]) == 0

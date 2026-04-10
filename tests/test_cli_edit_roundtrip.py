import json
from pathlib import Path

from spyfall_cards.cli import main


def test_export_spyfall1_edit_writes_plain_text_file(
    tmp_path: Path,
    capsys,
) -> None:
    output_path = tmp_path / "spyfall1-edit.txt"

    exit_code = main(
        [
            "export-spyfall1-edit",
            "--input",
            "tests/fixtures/spyfall_pl_PL.json",
            "--output",
            str(output_path),
        ]
    )

    assert exit_code == 0
    assert output_path.exists()
    exported = output_path.read_text(encoding="utf-8")
    assert "[airplane]" in exported
    assert "[amusement_park]" not in exported
    assert "location: Samolot" in exported
    assert "Spyfall 1 editable export saved" in capsys.readouterr().out


def test_import_spyfall1_edit_merges_edited_text_into_locale_source(
    tmp_path: Path,
    capsys,
) -> None:
    export_path = tmp_path / "spyfall1-edit.txt"
    import_path = tmp_path / "spyfall_pl_PL.updated.json"

    export_exit_code = main(
        [
            "export-spyfall1-edit",
            "--input",
            "tests/fixtures/spyfall_pl_PL.json",
            "--output",
            str(export_path),
        ]
    )

    assert export_exit_code == 0

    edited = export_path.read_text(encoding="utf-8").replace(
        "\n".join(
            [
                "[airplane]",
                "location: Samolot",
                "- Pasażer pierwszej klasy",
                "- Agent ochrony",
                "- Mechanik",
                "- Pasażer klasy ekonomicznej",
                "- Stewardessa",
                "- Pierwszy oficer",
                "- Kapitan",
            ]
        ),
        "\n".join(
            [
                "[airplane]",
                "location: Samolot znajomego",
                "- Rola 1",
                "- Rola 2",
                "- Rola 3",
                "- Rola 4",
                "- Rola 5",
                "- Rola 6",
                "- Rola 7",
            ]
        ),
    )
    export_path.write_text(edited, encoding="utf-8")

    exit_code = main(
        [
            "import-spyfall1-edit",
            "--source",
            "tests/fixtures/spyfall_pl_PL.json",
            "--input",
            str(export_path),
            "--output",
            str(import_path),
        ]
    )

    assert exit_code == 0
    merged = json.loads(import_path.read_text(encoding="utf-8"))
    locale = merged["locale"]
    assert locale["location.airplane"] == "Samolot znajomego"
    assert locale["location.airplane.role7"] == "Rola 7"
    assert locale["location.amusement_park"] == "Park Rozrywki"
    assert "Spyfall 1 editable export imported" in capsys.readouterr().out


def test_import_spyfall1_edit_accepts_expanded_role_lists(
    tmp_path: Path,
) -> None:
    import_path = tmp_path / "spyfall_pl_PL.updated.json"
    edited_path = tmp_path / "edited.txt"
    export_exit_code = main(
        [
            "export-spyfall1-edit",
            "--input",
            "tests/fixtures/spyfall_pl_PL.json",
            "--output",
            str(edited_path),
        ]
    )
    assert export_exit_code == 0

    edited = edited_path.read_text(encoding="utf-8").replace(
        "\n".join(
            [
                "[airplane]",
                "location: Samolot",
                "- Pasażer pierwszej klasy",
                "- Agent ochrony",
                "- Mechanik",
                "- Pasażer klasy ekonomicznej",
                "- Stewardessa",
                "- Pierwszy oficer",
                "- Kapitan",
            ]
        ),
        "\n".join(
            [
                "[airplane]",
                "location: Samolot",
                "- Rola 1",
                "- Rola 2",
                "- Rola 3",
                "- Rola 4",
                "- Rola 5",
                "- Rola 6",
                "- Rola 7",
                "- Rola 8",
                "- Rola 9",
                "- Rola 10",
            ]
        ),
    )
    edited_path.write_text(edited, encoding="utf-8")

    exit_code = main(
        [
            "import-spyfall1-edit",
            "--source",
            "tests/fixtures/spyfall_pl_PL.json",
            "--input",
            str(edited_path),
            "--output",
            str(import_path),
        ]
    )

    assert exit_code == 0
    merged = json.loads(import_path.read_text(encoding="utf-8"))
    locale = merged["locale"]
    assert locale["location.airplane.role10"] == "Rola 10"

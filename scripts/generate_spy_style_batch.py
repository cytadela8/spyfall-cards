"""Generate spy-style square location art in controlled batches."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import cast

STYLE_URL = (
    "https://cloud.inference.sh/app/files/u/3mzwdtq93c8s6gjhtt3bsq2r5m/"
    "01kmkk784630amqavdvgcck9nc.png"
)
APP_ID = "google/gemini-3-1-flash-image-preview"
URL_PATTERN = re.compile(r"https://cloud\.inference\.sh[^\"\s]+\.png")

LOCATION_CUES = {
    "Samolot": "airplane cabin, seats, aisle, overhead bins, crew and passengers",
    "Park Rozrywki": "rides, ticket booth, roller coaster shapes, visitors, midway stalls",
    "Muzeum sztuki": "gallery walls, sculpture or painting cues, curator or visitors",
    "Teatr na Broadway": "stage, curtains, spotlight, backstage or audience cue",
    "Fabryka cukierków": "conveyors, sweets, wrappers, factory floor, candy machinery",
    "Pokaz Kotów": "show platform, cat carriers, judges table, ribbons, handlers",
    "Katedra": "tall nave, stained glass, pews, clergy or visitors",
    "Namiot cyrkowy": "circus ring, striped canopy, props, performer or staff figures",
    "Kopalnia Węgla": "mine tunnel, cart tracks, helmets, lamps, rough industrial setting",
    "Plac Budowlany": "scaffolding, crane cue, hard hats, tools, unfinished structure",
    "Impreza firmowa": "networking area, drinks, badges, corporate lounge or mixer scene",
    "Armia krzyżowców": "medieval camp, shields, banners, armored figures, war camp geometry",
    "Dzień w spa": "robes, towels, massage or relaxation area, candles or steam cues",
    "Ambasada": "security desk, formal lobby, flags, diplomats or visitors",
    "Konwent Gier": "board game tables, dice, hobby booths, players in a convention hall",
    "Stacja paliw": "fuel pumps, car, forecourt, mechanic or customer figures",
    "Przystań": "dock, ropes, small boats, harbor poles, waterside activity",
    "Stadion hokejowy": "rink boards, hockey sticks, bench area, players or official",
    "Więzienie": "cell bars, guard station, locked doors, prisoner or officer figures",
    "Baza wojskowa": "checkpoint, jeep, barracks or hangar, soldiers, base lighting",
    "Studio filmowe": "camera rig, lights, set wall, crew or actor figures",
    "Klub nocny": "dance floor, bar, bouncer, moody club lighting, late-night crowd",
    "Statek rejsowy": "deck rail, loungers, ocean view, ship leisure area",
    "Pociąg pasażerski": "carriage interior, aisle, seats, luggage racks, travelers",
    "Stacja polarna": "snow base, antenna, parkas, equipment crates, icy landscape",
    "Tor wyścigowy": "pit lane, race car, barriers, crew or driver figures",
    "Restauracja": "tables, kitchen pass or dining room, server and guests",
    "Dom spokojnej starości": "common room, elderly residents, caregiver, calm lounge setting",
    "Koncert rockowy": "stage, amps, instruments, performer silhouettes, crowd cue",
    "Szkoła": "classroom, desks, teacher and students, educational setting",
    "Serwis samochodowy": "car lift, tools, open hood, mechanic work area",
    "Autobus krajoznawczy": "tour bus interior, windows, guide or passengers, sightseeing cues",
    "Stadion": "field, stands, sports sideline, athlete or spectator figures",
    "Łódź podwodna": "control room, periscope, pipes, crew in a submarine interior",
    "Super market": "aisles, shopping cart, checkout or produce area, shoppers",
    "O.N.Z.": "assembly hall, formal delegates, flags, international chamber feel",
    "Uniwersytet": "lecture hall, academic interior, students, professor or campus lab",
    "Zoo": "enclosure, animal, visitors, paths, zookeeper or family figures",
}


def load_manifest(path: Path) -> dict[str, dict[str, object]]:
    """Load the location manifest keyed by translated location name."""
    items = json.loads(path.read_text(encoding="utf-8"))
    return {item["location_name"]: item for item in items}


def load_api_key() -> str:
    """Read the inference.sh API key from the local CLI config."""
    config_path = Path.home() / ".inferencesh" / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    api_key = config.get("api_key")
    if not isinstance(api_key, str) or not api_key:
        raise RuntimeError(f"Missing api_key in {config_path}.")
    return api_key


def extract_cloud_url(output_text: str, location_name: str) -> str:
    """Extract the generated cloud file URL from CLI output."""
    if "insufficient balance" in output_text.lower():
        raise RuntimeError(
            "Inference submission failed because the inference.sh account has insufficient "
            f"balance while generating {location_name}."
        )
    url_match = URL_PATTERN.search(output_text)
    if url_match is None:
        raise RuntimeError(f"Could not find image URL for {location_name}.")
    return url_match.group(0)


def load_resumable_url(output_text: str, location_name: str) -> str | None:
    """Return a reusable cloud URL from prior output, or None for stale failed runs."""
    try:
        return extract_cloud_url(output_text, location_name)
    except RuntimeError as error:
        if "insufficient balance" in str(error).lower():
            return None
        raise


def download_cloud_png(url: str, png_path: Path, api_key: str) -> None:
    """Download a cloud-hosted PNG using the authenticated API key."""
    subprocess.run(
        [
            "curl",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--header",
            f"Authorization: Bearer {api_key}",
            "--output",
            str(png_path),
            url,
        ],
        check=True,
    )


def build_prompt(location_name: str, role_count: int, cue: str) -> str:
    """Build the spy-style prompt for one location."""
    return (
        f"Create a standalone square Spyfall location scene for: {location_name}. "
        "Use the provided spy reference image only as a style anchor, not as a composition to "
        "copy. Target style: the same angular retro board-game illustration language as the "
        "approved spy image, flat printed ink look, screenprint-like texture, matte finish, "
        "strong geometric shapes and simplified forms, dark teal, ochre, rust, cream, and muted "
        "blue palette, dramatic but clean light-and-shadow design, thick confident outlines, no "
        "glossy rendering, no photorealism. Scene requirements: show one clear readable "
        f"environment for {location_name}, 2 to 4 cartoon figures maximum, clear props that "
        "instantly identify the place, this location has "
        f"{role_count} roles in the deck so the scene should feel rich but still readable at card "
        "size, use a true 1:1 square composition, make the image continuous edge-to-edge "
        f"artwork. Include {cue}, all rendered in the same moody geometric print language as the "
        "spy reference. Forbidden: no text, no letters, no numbers, no frame, no border, no "
        "ornament, no label area, no caption box, no physical card mockup, no soft pastel "
        "children-book look, no generic cheerful stock-vector style. Keep the final image "
        "readable, graphic, print-ready, and clearly related in style to the approved spy scene."
    )


def generate_location(
    output_dir: Path,
    location_name: str,
    role_count: int,
    cue: str,
    api_key: str,
) -> str:
    """Generate one location image and return its cloud URL."""
    slug = slugify(location_name)
    prompt = build_prompt(location_name, role_count, cue)
    prompt_path = output_dir / f"{slug}.prompt.txt"
    json_path = output_dir / f"{slug}.json"
    png_path = output_dir / f"{slug}.png"
    if png_path.exists() and json_path.exists():
        return extract_cloud_url(json_path.read_text(encoding="utf-8"), location_name)
    if json_path.exists() and not png_path.exists():
        prior_output = json_path.read_text(encoding="utf-8")
        url = load_resumable_url(prior_output, location_name)
        if url is not None:
            download_cloud_png(url, png_path, api_key)
            return url
    prompt_path.write_text(prompt + "\n", encoding="utf-8")
    payload = {
        "prompt": prompt,
        "images": [STYLE_URL],
        "aspect_ratio": "1:1",
        "resolution": "2K",
    }
    result = subprocess.run(
        ["infsh", "app", "run", APP_ID, "--input", json.dumps(payload, ensure_ascii=False)],
        check=True,
        capture_output=True,
        text=True,
    )
    json_path.write_text(result.stdout, encoding="utf-8")
    url = extract_cloud_url(result.stdout, location_name)
    download_cloud_png(url, png_path, api_key)
    return url


def slugify(location_name: str) -> str:
    """Convert a Polish location name into an ASCII-friendly filename stem."""
    replacements = str.maketrans(
        {
            "ą": "a",
            "ć": "c",
            "ę": "e",
            "ł": "l",
            "ń": "n",
            "ó": "o",
            "ś": "s",
            "ź": "z",
            "ż": "z",
            "Ą": "a",
            "Ć": "c",
            "Ę": "e",
            "Ł": "l",
            "Ń": "n",
            "Ó": "o",
            "Ś": "s",
            "Ź": "z",
            "Ż": "z",
        }
    )
    return location_name.translate(replacements).lower().replace(" ", "-")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Generate a spy-style batch of location images.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/generated/location_manifest.json"),
    )
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("locations", nargs="+")
    return parser.parse_args()


def main() -> int:
    """Generate the requested location batch."""
    args = parse_args()
    manifest = load_manifest(args.manifest)
    api_key = load_api_key()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    def _task(location_name: str) -> tuple[str, str]:
        if location_name not in manifest:
            raise KeyError(f"Unknown location in manifest: {location_name}")
        if location_name not in LOCATION_CUES:
            raise KeyError(f"Missing spy-style cue for location: {location_name}")
        item = manifest[location_name]
        cue = LOCATION_CUES[location_name]
        role_count = len(cast(list[str], item["roles"]))
        url = generate_location(args.output_dir, location_name, role_count, cue, api_key)
        return location_name, url

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(_task, args.locations))

    summary = {name: url for name, url in results}
    (args.output_dir / "batch-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

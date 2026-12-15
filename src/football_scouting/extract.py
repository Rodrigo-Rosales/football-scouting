import json
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
BASE_URL = "https://raw.githubusercontent.com/hudl/open-data/refs/heads/master/data"


def download_url_to(url: str, path: Path) -> Path:
    """Download a URL and save it to Path, creating parent folders.

    Args:
        url: URL to the resource
        path: File path for the resource to be stored

    Returns:
        The file path of the saved file.

    Raises:
        requests.HTTPError: If the download fails.
    """

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(response.text, encoding="utf-8")

    return path


def events_path(match_id: int) -> Path:
    """Create the file path for events files."""

    return RAW_DIR / "events" / f"match_{match_id}.json"


def lineups_path(match_id: int) -> Path:
    """Create the file path for lineups files."""

    return RAW_DIR / "lineups" / f"match_{match_id}.json"


def download_matches(competition_id: int, season_id: int) -> Path:
    """Download a competition's match list from StatsBomb open data, unchanged.

    Args:
        competition_id: StatsBomb's competition id (43 is the FIFA World Cup).
        season_id: StatsBomb season id (106 is 2022).

    Returns:
        The file path of the saved file.

    Raises:
        requests.HTTPError: If the download fails.
    """
    url = f"{BASE_URL}/matches/{competition_id}/{season_id}.json"
    path = RAW_DIR / f"matches_{competition_id}_{season_id}.json"

    file_path = download_url_to(url, path)

    return file_path


def download_events(match_id: int) -> Path:
    """Download a match events from StatsBomb, unchanged.

    Args:
        match_id: StatsBomb's match id.

    Returns:
        The path of the saved file.

    Raises:
        requests.HTTPError: If the download fails.
    """

    url = f"{BASE_URL}/events/{match_id}.json"
    path = events_path(match_id)
    file_path = download_url_to(url, path)

    return file_path


def download_lineups(match_id: int) -> Path:
    """Download a match lineups from StatsBomb, unchanged.

    Args:
        match_id: StatsBomb's match id.

    Returns:
        The path of the saved file.

    Raises:
        requests.HTTPError: If the download fails.
    """

    url = f"{BASE_URL}/lineups/{match_id}.json"
    path = lineups_path(match_id)
    file_path = download_url_to(url, path)

    return file_path


def download_all_match_files(match_ids: list[int]) -> tuple[int, int]:
    """Download all match files for a list of matches from StatsBomb

    Args:
        match_ids: List of ids

    Returns:
        The count of downloaded and skipped files

    Raises:
        requests.HTTPError: If the download fails.
    """
    files_downloaded = 0
    files_skipped = 0
    file_kinds = [(events_path, download_events), (lineups_path, download_lineups)]

    for match_id in match_ids:
        for get_path, download_fn in file_kinds:
            path = get_path(match_id)
            if not (path.is_file() and path.stat().st_size > 0):
                download_fn(match_id)
                files_downloaded += 1
            else:
                files_skipped += 1

    return (files_downloaded, files_skipped)


if __name__ == "__main__":
    path = download_matches(43, 106)
    print(path)

    matches = json.loads(path.read_text(encoding="utf-8"))
    print(f"Total Matches {len(matches)}")

    match_ids = [match["match_id"] for match in matches]
    print(f"Total Match ids {len(match_ids)}")

    downloaded, skipped = download_all_match_files(match_ids)
    print(f"Total files downloaded {downloaded}, Total files skipped {skipped}")

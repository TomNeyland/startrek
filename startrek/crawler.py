import re
from dataclasses import dataclass
from pathlib import Path

import httpx
from bs4 import BeautifulSoup


@dataclass
class Series:
    name: str
    slug: str
    base_url: str
    episode_listing: str
    title_prefix: str


SERIES = {
    "tos": Series(
        name="The Original Series",
        slug="tos",
        base_url="https://www.chakoteya.net/StarTrek",
        episode_listing="episodes.htm",
        title_prefix="The Star Trek Transcripts - ",
    ),
    "tng": Series(
        name="The Next Generation",
        slug="tng",
        base_url="https://www.chakoteya.net/NextGen",
        episode_listing="episodes.htm",
        title_prefix="The Next Generation Transcripts - ",
    ),
    "ds9": Series(
        name="Deep Space Nine",
        slug="ds9",
        base_url="https://www.chakoteya.net/DS9",
        episode_listing="episodes.htm",
        title_prefix="The Deep Space Nine Transcripts - ",
    ),
    "voyager": Series(
        name="Voyager",
        slug="voyager",
        base_url="https://www.chakoteya.net/Voyager",
        episode_listing="episode_listing.htm",
        title_prefix="The Voyager Transcripts - ",
    ),
}


def get_episode_links(series: Series) -> list[tuple[str, str]]:
    """Fetch episode listing and return list of (episode_num, url) tuples."""
    resp = httpx.get(f"{series.base_url}/{series.episode_listing}", verify=False)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    episodes = []

    for link in soup.find_all("a", href=True):
        href = link["href"]
        if re.match(r"^\d+\.htm$", href):
            ep_num = href.replace(".htm", "")
            episodes.append((ep_num, f"{series.base_url}/{href}"))

    return episodes


def extract_transcript(html: str, series: Series) -> str:
    """Extract transcript text from episode HTML."""
    soup = BeautifulSoup(html, "lxml")

    # Get title from page title
    title_tag = soup.find("title")
    title = ""
    if title_tag:
        title = title_tag.get_text().replace(series.title_prefix, "").strip()

    # Get stardate/airdate from header paragraph (before the table)
    header_info = ""
    for p in soup.find_all("p", recursive=False):
        text = p.get_text(separator=" ", strip=True)
        if "Stardate" in text:
            header_info = text
            break
    if not header_info:
        body = soup.find("body")
        if body:
            first_p = body.find("p")
            if first_p and "Stardate" in first_p.get_text():
                header_info = first_p.get_text(separator=" ", strip=True)

    # Find the main content table
    table = soup.find("table")
    if not table:
        return ""

    # Replace <br> tags with newlines before extracting text
    for br in table.find_all("br"):
        br.replace_with("\n")

    # Extract text from paragraphs in the table
    lines = []
    if title:
        lines.append(title)
        lines.append("")
    if header_info:
        # Clean up header - remove the title if it's duplicated at the start
        header_info = header_info.replace(title, "").strip()
        if header_info:
            lines.append(header_info)
            lines.append("")

    for p in table.find_all("p"):
        text = p.get_text()
        # Normalize whitespace but preserve intentional newlines
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r" *\n *", "\n", text)
        text = text.strip()
        if text:
            lines.append(text)
            lines.append("")  # blank line between paragraphs

    return "\n".join(lines).strip()


def download_transcript(url: str, series: Series) -> str:
    """Download and parse a single transcript."""
    resp = httpx.get(url, verify=False)
    resp.raise_for_status()
    return extract_transcript(resp.text, series)


def download_all_transcripts(series: Series, output_dir: Path, progress_callback=None) -> None:
    """Download all transcripts for a series to the output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)

    episodes = get_episode_links(series)
    total = len(episodes)

    for i, (ep_num, url) in enumerate(episodes):
        if progress_callback:
            progress_callback(ep_num, i + 1, total)

        output_file = output_dir / f"{ep_num}.txt"
        if output_file.exists():
            continue

        transcript = download_transcript(url, series)
        output_file.write_text(transcript)

import csv
import io
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from pathlib import Path
from getpass import getpass

url = getpass("Paste the Zenodo preview URL: ")

output_dir = Path("data/raw/EAR-EVRPTW")
output_dir.mkdir(parents=True, exist_ok=True)

session = requests.Session()
response = session.get(url, timeout=60)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

csv_links = {}

# Extract unique download links
for link in soup.find_all("a", href=True):
    full_url = urljoin(response.url, link["href"])
    path = urlparse(full_url).path

    if "/files/" in path and path.endswith(".csv"):
        filename = Path(path).name
        csv_links[filename] = full_url

print(f"Found {len(csv_links)} unique CSV files.")

if len(csv_links) != 92:
    raise RuntimeError("Expected 92 CSV files.")

# Download and validate files
for i, (filename, download_url) in enumerate(
    sorted(csv_links.items()), start=1
):
    file_path = output_dir / filename

    file_response = session.get(download_url, timeout=120)
    file_response.raise_for_status()

    content = file_response.content

    header = next(csv.reader(
        io.StringIO(content.decode("utf-8-sig"))
    ))

    if not {"FROM", "TO", "energy_kWh"}.issubset(header):
        raise ValueError(f"Invalid CSV: {filename}")

    file_path.write_bytes(content)

    print(f"[{i}/{len(csv_links)}] Downloaded {filename}")

print("\nAll 92 CSV files downloaded successfully.")
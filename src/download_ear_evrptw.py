import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from getpass import getpass

url = getpass("Paste the Zenodo preview URL: ")

session = requests.Session()
response = session.get(url, timeout=60)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

csv_links = set()

for link in soup.find_all("a", href=True):
    full_url = urljoin(response.url, link["href"])

    if urlparse(full_url).path.endswith(".csv"):
        csv_links.add(full_url)

print(f"CSV download links found: {len(csv_links)}")
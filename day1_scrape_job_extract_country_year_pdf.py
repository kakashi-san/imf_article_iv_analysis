import requests
import pandas as pd
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

CSV_PATH = Path(r"C:\Users\sarve\Desktop\projects\imf_reports_analysis\data\output\imf_article_iv_results.csv")
PDF_DIR = Path(r"C:\Users\sarve\Desktop\projects\imf_reports_analysis\data\output\pdfs")

def download_pdfs_from_page(url: str, folder: Path) -> list[Path]:
    """Download all PDFs from a single webpage."""
    downloaded = []

    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"Failed to fetch page: {url} | {e}")
        return downloaded

    soup = BeautifulSoup(r.text, "html.parser")

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if ".pdf" not in href.lower():
            continue

        pdf_url = urljoin(url, href)
        filename = pdf_url.split("/")[-1].split("?")[0]
        filepath = folder / filename

        if filepath.exists():
            continue

        try:
            resp = requests.get(pdf_url, timeout=20)
            resp.raise_for_status()

            with open(filepath, "wb") as f:
                f.write(resp.content)

            downloaded.append(filepath)

        except requests.RequestException as e:
            print(f"Failed download: {pdf_url} | {e}")

    return downloaded

def run_pipeline_parallel(csv_path: Path, output_dir: Path, max_workers: int = 10):
    """Download PDFs from multiple URLs in parallel."""
    output_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(csv_path)
    urls = df["clickUri"].tolist()
    all_downloaded = []

    # Use ThreadPoolExecutor to hit multiple URLs simultaneously
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(download_pdfs_from_page, url, output_dir): url for url in urls}

        for future in tqdm(as_completed(futures), total=len(futures), desc="Processing URLs"):
            url = futures[future]
            try:
                downloaded = future.result()
                all_downloaded.extend(downloaded)
            except Exception as e:
                print(f"Error processing {url}: {e}")

    print(f"Total PDFs downloaded: {len(all_downloaded)}")
    return all_downloaded

if __name__ == "__main__":
    run_pipeline_parallel(CSV_PATH, PDF_DIR, max_workers=10)
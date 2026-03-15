from pathlib import Path
import time
from tqdm import tqdm
import requests
import pandas as pd
from warnings import filterwarnings
filterwarnings("ignore")
# ---------------- CONFIG ---------------- #
MAX_PAGES = 7299 // 10
RESULTS_PER_PAGE = 10
OUTPUT_FILE = Path(r"C:\Users\sarve\Desktop\projects\imf_reports_analysis\data\output\imf_article_iv_results.csv")

URL = "https://imfproduction561s308u.org.coveo.com/rest/search/v2"

PARAMS = {"organizationId": "imfproduction561s308u"}

HEADERS = {
    "accept": "*/*",
    "accept-language": "en-US,en;q=0.9",
    "authorization": "Bearer xx742a6c66-f427-4f5a-ae1e-770dc7264e8a",
    "content-type": "application/json",
    "origin": "https://www.imf.org",
    "referer": "https://www.imf.org/",
    "user-agent": "Mozilla/5.0"
}

BASE_PAYLOAD = {
    "locale": "en-US",
    "debug": False,
    "tab": "default",
    "referrer": "default",
    "timezone": "Asia/Calcutta",
    "aq": '((@title*="Article-iv-Consultation" NOT @z95xtemplatename==("Bucket","Media folder"))) (@imfdate)',
    "cq": '((((@imflanguage=ENG (@language=English AND @filetype=PDF)) OR (@imflanguage=ENG AND @filetype<>PDF)) OR (NOT @filetype AND @imflanguage=ENG))) '
          '((@source=="IMF-ORG") OR (@source==("IMFORG-ADMINTRIB","IMFORG-AM-VIDEOS","IMFORG-AM-VIDEOS-PREV","IMFORG-FAD","IMFORG-FANDD","IMFORG-MAIN","IMFORG-MAIN-VIDEOS","IMFORG-SELDEC","IMFORG-SM-VIDEOS","IMFORG-SM-VIDEOS-PREV","IMFORG-STAFFPAPERS")))',
    "context": {"applicationExperience": "modern"},
    "searchHub": "default",
    "sortCriteria": "@imfdate descending",
    "numberOfResults": RESULTS_PER_PAGE
}

PATTERN = r'/cr/issues/\d{4}/\d{2}/\d{2}/([a-z\-]+)-(\d{4})-article-iv'


def fetch_page(first_result: int):
    """Fetch one page from IMF search API."""
    payload = BASE_PAYLOAD.copy()
    payload["firstResult"] = first_result

    for attempt in range(3):
        try:
            r = requests.post(URL, params=PARAMS, json=payload, headers=HEADERS, timeout=30)
            if r.status_code == 200:
                return r.json()["results"]
        except Exception:
            time.sleep(2)

    return []


def process_results(results):
    """Convert API results to cleaned dataframe."""
    if not results:
        return pd.DataFrame()

    df = pd.DataFrame(results)

    df = df[df["clickUri"].str.contains(PATTERN, regex=True, na=False)].copy()

    if df.empty:
        return df

    df[["country", "year"]] = df["clickUri"].str.extract(PATTERN)

    df["country"] = (
        df["country"]
        .str.replace("-", " ", regex=False)
        .str.title()
    )

    return df[["title", "clickUri", "country", "year"]]


def append_to_csv(df):
    """Append dataframe to CSV."""
    write_header = not OUTPUT_FILE.exists()
    df.to_csv(OUTPUT_FILE, mode="a", index=False, header=write_header)


def main():
    """Main scraping loop."""
    for page in tqdm(range(MAX_PAGES)):

        first_result = page * RESULTS_PER_PAGE

        print(f"Fetching page {page+1}/{MAX_PAGES}")

        results = fetch_page(first_result)

        if not results:
            continue

        df = process_results(results)

        if not df.empty:
            append_to_csv(df)



if __name__ == "__main__":
    main()
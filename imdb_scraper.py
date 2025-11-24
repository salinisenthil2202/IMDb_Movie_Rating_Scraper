import requests
from bs4 import BeautifulSoup
import pandas as pd
import subprocess
import os
import time
import random

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/129.0 Safari/537.36"
}

def scrape_movies(max_movies=250):
    all_movies = []
    per_page = 50
    start = 1

    while len(all_movies) < max_movies:
        url = f"https://www.imdb.com/search/title/?title_type=feature&count={per_page}&start={start}"

        print(f"Fetching page starting at {start}...")

        r = requests.get(url, headers=HEADERS)
        soup = BeautifulSoup(r.text, "html.parser")

        # NEW IMDb structure (2024–2025)
        items = soup.select("li.ipc-metadata-list-summary-item")

        if not items:
            print("❌ IMDb returned no data — structure changed or blocked.")
            break

        for movie in items:
            title = movie.select_one("h3.ipc-title__text")
            title = title.text.strip() if title else ""

            year = movie.select_one("span.dli-title-metadata-item:nth-of-type(1)")
            year = year.text.strip() if year else ""

            runtime = movie.select_one("span.dli-title-metadata-item:nth-of-type(2)")
            runtime = runtime.text.strip() if runtime else ""

            genre = movie.select_one("span.ipc-chip__text")
            genre = genre.text.strip() if genre else ""

            rating = movie.select_one("span.ipc-rating-star--rating")
            rating = rating.text.strip() if rating else ""

            desc = movie.select_one("div.ipc-html-content-inner-div")
            desc = desc.text.strip() if desc else ""

            all_movies.append({
                "Title": title,
                "Year": year,
                "Runtime": runtime,
                "Genre": genre,
                "Rating": rating,
                "Description": desc
            })

            if len(all_movies) >= max_movies:
                break

        start += per_page
        time.sleep(random.uniform(1.2, 2.0))

    return all_movies


print("Scraping Hollywood movies…")
movies = scrape_movies(250)

df = pd.DataFrame(movies)
filename = "hollywood_movies.xlsx"
df.to_excel(filename, index=False)

print(f"Saved {len(df)} movies → {filename}")

subprocess.Popen(["start", os.path.abspath(filename)], shell=True)
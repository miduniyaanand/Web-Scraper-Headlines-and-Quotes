
import requests
import json
import time
from bs4 import BeautifulSoup
from collections import Counter
from urllib.parse import urljoin

BASE = "https://quotes.toscrape.com/"
HEADERS = {
    "User-Agent": "InternCircle-learning-project (student scraper)"
}


# Function to scrape quotes
def scrape_quotes():

    url = BASE
    quotes = []

    while url:

        try:
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=10
            )

            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            quote_blocks = soup.select("div.quote")

            for q in quote_blocks:

                text_element = q.select_one("span.text")
                author_element = q.select_one("small.author")

                if text_element is None or author_element is None:
                    continue

                tags = [
                    tag.get_text(strip=True)
                    for tag in q.select("a.tag")
                ]

                quote_data = {
                    "text": text_element.get_text(strip=True),
                    "author": author_element.get_text(strip=True),
                    "tags": tags
                }

                quotes.append(quote_data)

            # Find next page
            next_page = soup.select_one("li.next a")

            if next_page:
                url = urljoin(url, next_page["href"])
                time.sleep(1)
            else:
                url = None

        except requests.exceptions.RequestException as e:
            print("Network error:", e)
            break

    return quotes


# Function to save JSON file
def save_json(quotes):

    with open("quotes.json", "w", encoding="utf-8") as file:
        json.dump(
            quotes,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("Quotes saved to quotes.json")


# Function to save text file
def save_text(quotes):

    with open("quotes.txt", "w", encoding="utf-8") as file:

        for i, q in enumerate(quotes, start=1):

            file.write(f"Quote {i}\n")
            file.write(q["text"] + "\n")
            file.write("Author: " + q["author"] + "\n")
            file.write("Tags: " + ", ".join(q["tags"]) + "\n")
            file.write("-" * 50 + "\n")

    print("Quotes saved to quotes.txt")


# Function to display summary
def show_summary(quotes):

    if not quotes:
        print("No quotes were collected.")
        return

    authors = Counter(q["author"] for q in quotes)

    all_tags = []

    for q in quotes:
        all_tags.extend(q["tags"])

    tags = Counter(all_tags)

    print("\n===== SCRAPING SUMMARY =====")

    print("Total quotes:", len(quotes))

    if authors:
        print("Most quoted author:", authors.most_common(1)[0][0])

    if tags:
        print("Most common tag:", tags.most_common(1)[0][0])
    else:
        print("No tags found.")


# Main program
if __name__ == "__main__":

    print("===== WEB SCRAPER =====")

    print("Fetching quotes...")

    data = scrape_quotes()

    if data:

        save_json(data)
        save_text(data)

        show_summary(data)

        print("\nScraping completed successfully!")

    else:
        print("No quotes collected. Please try again.")

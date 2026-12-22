
# AMAZON PRODUCT COMPARISON TOOL
# Python + Requests + BeautifulSoup + Pandas + SQL-ready analytics

import re
import csv
import time
import requests
import pandas as pd

from bs4 import BeautifulSoup
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich import box

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


console = Console()

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-IN,en;q=0.9"
}


# --------------------------------------------------
# TERMINAL INTRODUCTION
# --------------------------------------------------

def display_intro():

    console.print(
        Panel(
            "[bold cyan]AMAZON PRODUCT INTELLIGENCE SYSTEM[/bold cyan]\n"
            "[dim]Multi-product extraction and comparative analytics[/dim]\n\n"
            "[green]Python | BeautifulSoup | Pandas | Scikit-learn[/green]",
            border_style="cyan",
            box=box.DOUBLE
        )
    )


# --------------------------------------------------
# SAFE TEXT EXTRACTION
# --------------------------------------------------

def extract_text(element):

    if element:
        return element.get_text(" ", strip=True)

    return "Not available"


# --------------------------------------------------
# PRICE EXTRACTION
# --------------------------------------------------

def extract_price(soup):

    price_element = soup.select_one(".a-price .a-offscreen")

    if price_element:

        price_text = price_element.get_text(strip=True)

    else:

        whole = soup.select_one(".a-price-whole")
        fraction = soup.select_one(".a-price-fraction")

        if not whole:
            return None, "Not available"

        price_text = whole.get_text(strip=True)

        if fraction:
            price_text += "." + fraction.get_text(strip=True)

    cleaned = price_text.replace(",", "")

    match = re.search(r"\d+(?:\.\d+)?", cleaned)

    if match:

        return float(match.group()), price_text

    return None, "Not available"


# --------------------------------------------------
# RATING EXTRACTION
# --------------------------------------------------

def extract_rating(soup):

    rating_element = soup.find(
        "span",
        id="acrPopover"
    )

    rating_text = ""

    if rating_element:

        rating_text = (
            rating_element.get("title")
            or rating_element.get_text(" ", strip=True)
        )

    else:

        rating_element = soup.select_one(
            "span[data-hook='rating-out-of-text']"
        )

        rating_text = extract_text(rating_element)

    match = re.search(
        r"([0-5](?:\.\d+)?)",
        rating_text
    )

    if match:

        rating = float(match.group(1))

        if 0 <= rating <= 5:
            return rating

    return None


# --------------------------------------------------
# REVIEW COUNT
# --------------------------------------------------

def extract_review_count(soup):

    element = soup.find(
        "span",
        id="acrCustomerReviewText"
    )

    text = extract_text(element)

    match = re.search(r"[\d,]+", text)

    if match:
        return int(match.group().replace(",", ""))

    return None


# --------------------------------------------------
# PRODUCT FEATURES
# --------------------------------------------------

def extract_features(soup):

    elements = soup.select(
        "#feature-bullets li span.a-list-item"
    )

    features = []

    for element in elements:

        text = element.get_text(" ", strip=True)

        if text and len(text) > 10:
            features.append(text)

    return features


# --------------------------------------------------
# PRODUCT DESCRIPTION
# --------------------------------------------------

def extract_description(soup):

    description = soup.find(
        "div",
        id="productDescription"
    )

    if description:
        return extract_text(description)

    aplus = soup.find(
        "div",
        id="aplus"
    )

    return extract_text(aplus)


# --------------------------------------------------
# URL VALIDATION
# --------------------------------------------------

def validate_url(url):

    from urllib.parse import urlparse

    parsed = urlparse(url)

    allowed_domains = {
        "amazon.in",
        "amazon.com",
        "amazon.co.uk",
        "amazon.de",
        "amazon.ca",
        "amazon.co.jp"
    }

    hostname = (parsed.hostname or "").lower()

    valid_domain = any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in allowed_domains
    )

    valid_product = re.search(
        r"/(?:dp|gp/product)/[A-Z0-9]{10}",
        parsed.path,
        re.I
    )

    return (
        parsed.scheme in ("http", "https")
        and valid_domain
        and bool(valid_product)
    )


# --------------------------------------------------
# SCRAPE ONE PRODUCT
# --------------------------------------------------

def scrape_product(url):

    console.print("\n[cyan]Fetching product data...[/cyan]")

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=20
        )

        console.print(
            f"[dim]HTTP Status: {response.status_code}[/dim]"
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.content,
            "html.parser"
        )

        page_text = soup.get_text(" ", strip=True).lower()

        if (
            "robot check" in page_text
            or "captcha" in page_text
            or "enter the characters you see below" in page_text
        ):

            console.print(
                "[yellow]Amazon returned a verification page. "
                "Skipping this product.[/yellow]"
            )

            return None

        title = extract_text(
            soup.find("span", id="productTitle")
        )

        if title == "Not available":

            console.print(
                "[yellow]Product information was not found.[/yellow]"
            )

            return None

        price_numeric, price_display = extract_price(soup)

        rating = extract_rating(soup)

        review_count = extract_review_count(soup)

        features = extract_features(soup)

        description = extract_description(soup)

        asin_match = re.search(
            r"/(?:dp|gp/product)/([A-Z0-9]{10})",
            response.url,
            re.I
        )

        asin = (
            asin_match.group(1)
            if asin_match
            else "Not available"
        )

        product = {

            "ASIN": asin,
            "Product Name": title,
            "Price": price_display,
            "Price Numeric": price_numeric,
            "Rating": rating,
            "Review Count": review_count,
            "Features": features,
            "Description": description,
            "Product URL": url

        }

        console.print(
            "[green]Product information extracted successfully![/green]"
        )

        return product

    except requests.RequestException as error:

        console.print(
            f"[red]Request error: {error}[/red]"
        )

        return None

    except Exception as error:

        console.print(
            f"[red]Unexpected error: {error}[/red]"
        )

        return None


# --------------------------------------------------
# FEATURE SIMILARITY
# --------------------------------------------------

def calculate_similarity(products):

    documents = []

    for product in products:

        features = product["Features"]

        description = product["Description"]

        if not isinstance(description, str):
            description = ""

        documents.append(
            " ".join(features) + " " + description
        )

    if not any(documents):
        return None

    try:

        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=500
        )

        matrix = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(matrix) * 100

        return similarity.round(1)

    except ValueError:

        return None


# --------------------------------------------------
# COMPARISON ANALYTICS
# --------------------------------------------------

def analyse_products(products):

    df = pd.DataFrame(products)

    valid_prices = df["Price Numeric"].dropna()

    if not valid_prices.empty:

        cheapest_price = valid_prices.min()

        df["Price Difference"] = (
            df["Price Numeric"] - cheapest_price
        )

        df["Price Difference %"] = (
            df["Price Difference"] / cheapest_price * 100
        )

        df["Price Rank"] = (
            df["Price Numeric"]
            .rank(method="min", ascending=True)
        )

    else:

        df["Price Difference"] = None
        df["Price Difference %"] = None
        df["Price Rank"] = None

    df["Rating Rank"] = (
        df["Rating"]
        .rank(method="min", ascending=False)
    )

    df["Review Rank"] = (
        df["Review Count"]
        .rank(method="min", ascending=False)
    )

    # Review popularity normalisation
    valid_reviews = df["Review Count"].dropna()

    if not valid_reviews.empty:

        maximum = valid_reviews.max()

        if maximum > 0:

            import math

            df["Review Popularity"] = df["Review Count"].apply(
                lambda x: (
                    100 * math.log1p(x) / math.log1p(maximum)
                    if pd.notna(x) else None
                )
            )

        else:

            df["Review Popularity"] = None

    else:

        df["Review Popularity"] = None

    # Rating per 1000 currency units
    df["Rating per 1000"] = df.apply(

        lambda row: (
            row["Rating"] / (row["Price Numeric"] / 1000)
            if pd.notna(row["Rating"])
            and pd.notna(row["Price Numeric"])
            and row["Price Numeric"] > 0
            else None
        ),

        axis=1
    )

    # Weighted value score
    def calculate_value(row):

        scores = []

        if pd.notna(row["Price Numeric"]) and row["Price Numeric"] > 0:

            affordability = (
                valid_prices.min() / row["Price Numeric"] * 100
            )

            scores.append((affordability, 0.40))

        if pd.notna(row["Rating"]):

            scores.append((row["Rating"] / 5 * 100, 0.40))

        if pd.notna(row["Review Popularity"]):

            scores.append((row["Review Popularity"], 0.20))

        if not scores:
            return None

        total_weight = sum(weight for _, weight in scores)

        return round(
            sum(score * weight for score, weight in scores)
            / total_weight,
            2
        )

    df["Value Score"] = df.apply(
        calculate_value,
        axis=1
    )

    df["Value Rank"] = (
        df["Value Score"]
        .rank(method="min", ascending=False)
    )

    return df


# --------------------------------------------------
# DISPLAY COMPARISON TABLE
# --------------------------------------------------

def display_comparison(df):

    table = Table(
        title="PRODUCT COMPARISON RESULTS",
        box=box.ROUNDED,
        show_lines=True
    )

    table.add_column("Metric", style="cyan")

    for index in range(len(df)):

        table.add_column(
            f"Product {index + 1}",
            style="white",
            max_width=25
        )

    columns = [
        ("Product Name", "Product Name"),
        ("Price", "Price"),
        ("Rating", "Rating"),
        ("Reviews", "Review Count"),
        ("Price Rank", "Price Rank"),
        ("Rating Rank", "Rating Rank"),
        ("Review Rank", "Review Rank"),
        ("Price Difference", "Price Difference"),
        ("Price Difference %", "Price Difference %"),
        ("Rating per 1000", "Rating per 1000"),
        ("Value Score", "Value Score"),
        ("Value Rank", "Value Rank")
    ]

    for label, column in columns:

        values = []

        for _, row in df.iterrows():

            value = row[column]

            if pd.isna(value):
                value = "N/A"

            elif isinstance(value, float):
                value = round(value, 2)

            values.append(str(value))

        table.add_row(label, *values)

    console.print(table)


# --------------------------------------------------
# FEATURE SIMILARITY DISPLAY
# --------------------------------------------------

def display_similarity(products):

    similarity = calculate_similarity(products)

    if similarity is None:

        console.print(
            "[yellow]Not enough feature or description text "
            "for similarity analysis.[/yellow]"
        )

        return

    names = [
        f"Product {i + 1}"
        for i in range(len(products))
    ]

    table = Table(
        title="PRODUCT FEATURE SIMILARITY (%)",
        box=box.SIMPLE
    )

    table.add_column("Product", style="cyan")

    for name in names:
        table.add_column(name)

    for i, name in enumerate(names):

        table.add_row(
            name,
            *[f"{value}%" for value in similarity[i]]
        )

    console.print(table)


# --------------------------------------------------
# PRODUCT HIGHLIGHTS
# --------------------------------------------------

def display_highlights(df):

    console.print(
        Panel(
            "[bold cyan]ANALYSIS HIGHLIGHTS[/bold cyan]",
            border_style="cyan"
        )
    )

    prices = df.dropna(subset=["Price Numeric"])

    if not prices.empty:

        cheapest = prices.loc[
            prices["Price Numeric"].idxmin()
        ]

        console.print(
            f"[green]Lowest price:[/green] "
            f"{cheapest['Product Name']} - {cheapest['Price']}"
        )

    ratings = df.dropna(subset=["Rating"])

    if not ratings.empty:

        highest = ratings.loc[
            ratings["Rating"].idxmax()
        ]

        console.print(
            f"[green]Highest rating:[/green] "
            f"{highest['Product Name']} - {highest['Rating']}/5"
        )

    scores = df.dropna(subset=["Value Score"])

    if not scores.empty:

        best = scores.loc[
            scores["Value Score"].idxmax()
        ]

        console.print(
            f"[green]Highest value score:[/green] "
            f"{best['Product Name']} - {best['Value Score']}/100"
        )


# --------------------------------------------------
# SAVE CSV REPORT
# --------------------------------------------------

def save_report(df):

    export_df = df.copy()

    export_df["Features"] = export_df["Features"].apply(
        lambda x: " | ".join(x) if isinstance(x, list) else ""
    )

    filename = "amazon_comparison.csv"

    export_df.to_csv(
        filename,
        index=False,
        encoding="utf-8-sig"
    )

    console.print(
        f"\n[green]Comparison report saved: {filename}[/green]"
    )


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    display_intro()

    count = IntPrompt.ask(
        "\nHow many products would you like to compare?",
        default=2
    )

    if count < 2 or count > 5:

        console.print(
            "[red]Please choose between 2 and 5 products.[/red]"
        )

        return

    products = []
    seen_urls = set()

    console.print(
        "\n[bold cyan]ENTER PRODUCT URLS[/bold cyan]"
    )

    for index in range(count):

        while True:

            url = Prompt.ask(
                f"Product {index + 1} URL"
            ).strip()

            if not validate_url(url):

                console.print(
                    "[red]Invalid Amazon product URL. "
                    "Please enter a supported product URL.[/red]"
                )

                continue

            if url in seen_urls:

                console.print(
                    "[yellow]This URL has already been entered.[/yellow]"
                )

                continue

            seen_urls.add(url)

            break

        product = scrape_product(url)

        if product:
            products.append(product)

        if index < count - 1:
            time.sleep(2)

    if len(products) < 2:

        console.print(
            "[red]At least two products must be extracted "
            "successfully for comparison.[/red]"
        )

        return

    df = analyse_products(products)

    console.print("\n")

    display_comparison(df)

    console.print("\n")

    display_highlights(df)

    console.print("\n")

    display_similarity(products)

    save_report(df)

    console.print(
        Panel(
            "[bold green]PRODUCT ANALYSIS COMPLETED[/bold green]\n"
            "[dim]Thank you for using Product Intelligence System.[/dim]",
            border_style="green"
        )
    )


if __name__ == "__main__":
    main()

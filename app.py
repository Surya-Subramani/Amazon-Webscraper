
# Amazon Product Scraper
# BeautifulSoup + Requests + CSV

from bs4 import BeautifulSoup
import requests
import csv

# Product URL
url = "https://www.amazon.in/dp/B0DGJ7S59D"

# Request headers
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "en-IN,en;q=0.9"
}

# Fetch webpage
try:
    page = requests.get(url, headers=headers, timeout=20)

    print("Status Code:", page.status_code)
    print("Page URL:", page.url)

    page.raise_for_status()

except requests.RequestException as e:
    print("Error fetching Amazon page:", e)
    raise SystemExit

# Parse HTML
soup = BeautifulSoup(page.content, "html.parser")

print("Page Title:",
      soup.title.get_text(strip=True) if soup.title else "No title")

# Check for robot verification
if "robot check" in soup.get_text().lower():
    print("Amazon returned a robot verification page.")
    raise SystemExit

# Safe extraction function
def extract_text(element):
    if element:
        return element.get_text(" ", strip=True)
    return "Not available"


# Product title
product_title = extract_text(
    soup.find("span", id="productTitle")
)

# Product price
product_price = extract_text(
    soup.find("span", class_="a-price-whole")
)

# Product rating
product_rating = extract_text(
    soup.find("span", id="acrPopover")
)

# Product bullet points
bullet_points = soup.find(
    "ul",
    id="feature-bullets"
)

product_bp = extract_text(bullet_points)

# Product description
description = soup.find(
    "div",
    id="productDescription"
)

product_description = extract_text(description)

# Customer reviews
review_section = soup.find(
    "ul",
    id="cm-cr-dp-review-list"
)

if review_section:
    reviews = extract_text(review_section)
else:
    reviews = "Reviews not available in downloaded HTML"

# Display extracted information
print("\n----- AMAZON PRODUCT DETAILS -----")

print("Product:", product_title)
print("Price:", product_price)
print("Rating:", product_rating)
print("Bullet Points:", product_bp)
print("Description:", product_description)
print("Reviews:", reviews)

# Save data to CSV
filename = "amazon_airpods.csv"

with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Product Title",
        "Product Price",
        "Product Rating",
        "Product Bullet Points",
        "Product Description",
        "Customer Reviews"
    ])

    writer.writerow([
        product_title,
        product_price,
        product_rating,
        product_bp,
        product_description,
        reviews
    ])

print("\nData saved successfully!")
print("File:", filename)

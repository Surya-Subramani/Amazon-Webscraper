# Amazon Product Web Scraper

A Python-based web scraping tool designed to extract product information from Amazon product pages and convert unstructured web data into structured, reusable datasets.

## Project Overview

The Amazon Product Web Scraper automates the process of collecting product information directly from Amazon product URLs. Instead of manually browsing product pages and recording information, the tool uses web scraping techniques to retrieve relevant product details and organize them into a structured format.

Built using Python, Requests, and BeautifulSoup, the project demonstrates practical applications of web scraping, HTML parsing, data extraction, and file handling.

The primary objective is to simplify product research and demonstrate how automated data collection can be applied to real-world business use cases.

## Features

- Extracts product information directly from Amazon product URLs.
- Collects essential details such as product name, price, and customer rating.
- Uses HTML parsing to identify and retrieve relevant product information.
- Exports extracted information into CSV format for further analysis.
- Runs directly through the terminal without requiring a graphical interface.
- Uses a lightweight Python implementation with minimal dependencies.

## Technologies Used

**Python:** Core programming language used to develop the scraper and manage the extraction process.

**Requests:** Handles HTTP requests to retrieve the HTML content of Amazon product pages.

**BeautifulSoup (BS4):** Parses HTML content and extracts relevant product information using HTML elements and selectors.

**CSV:** Python's built-in CSV module is used to store extracted product information in a structured, spreadsheet-compatible format.

## Project Structure

```text
Amazon-Web-Scraper/
│
├── app.py          # Main web scraping script
├── products.csv    # Exported product information
└── README.md       # Project documentation
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Surya-Subramani/Amazon-Web-Scraper.git
```

### 2. Navigate to the Project Directory

```bash
cd Amazon-Web-Scraper
```

### 3. Install Dependencies

Install the required Python libraries:

```bash
pip install requests beautifulsoup4
```

### 4. Run the Scraper

Execute the Python script through your terminal:

```bash
python app.py
```

Provide the Amazon product URL as configured in the script and execute the scraping process.

## How It Works

**Step 1: URL Input**

The scraper uses an Amazon product URL as its input to identify the product page from which information needs to be collected.

**Step 2: HTTP Request**

The Requests library sends an HTTP request to retrieve the webpage's HTML content. Appropriate request headers are configured to identify the request.

**Step 3: HTML Parsing**

BeautifulSoup processes the retrieved HTML document and identifies the elements containing the required product information.

**Step 4: Data Extraction**

Relevant product attributes, including the product title, price, and rating, are extracted from the webpage.

**Step 5: Data Storage**

The extracted information is organized and exported into a CSV file, making it accessible for further processing and analysis.

## Potential Applications

The project demonstrates how web scraping can support practical business operations, including:

- Product price monitoring and research.
- Competitor product analysis.
- E-commerce data collection.
- Structured dataset creation.
- Preparation of product information for exploratory data analysis.

## Limitations

Amazon may restrict automated requests through anti-bot mechanisms, CAPTCHA verification, or request throttling. Additionally, webpage structures and HTML selectors can change, potentially affecting extraction accuracy.

The scraper's functionality therefore depends on webpage accessibility and the availability of the expected HTML elements.

## Future Improvements

Potential enhancements include:

- Automated extraction from multiple product URLs.
- Product price comparison across different listings.
- Historical price tracking.
- Improved error handling and request management.
- Additional product attributes and data validation.

## Disclaimer

This project was developed for educational purposes to demonstrate Python programming and web scraping techniques. Users should respect Amazon's Terms of Service, robots.txt directives, and applicable data collection regulations when using or modifying this project.

## Author

**Surya Subramani**

Data Science Student | Python | SQL | Data Analytics

[GitHub](https://github.com/Surya-Subramani) | [LinkedIn](https://www.linkedin.com/in/surya-subramani08)

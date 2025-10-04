import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, quote
import time
import xml.etree.ElementTree as ET
from datetime import datetime
import argparse

def clean_url(url):
    """
    Cleans and normalizes a URL.
    - Removes double slashes.
    - URL-encodes spaces and other special characters.
    - Removes query parameters and fragments.
    """
    # Scheme and netloc are case-insensitive, but path, query, etc., are case-sensitive.
    # We will rely on the server to handle canonical paths.
    parsed = urlparse(url)

    # URL-encode the path to handle spaces and other special characters
    path = quote(parsed.path)

    # Reconstruct the URL, removing double slashes in the path
    path = path.replace('//', '/')

    # Rebuild the URL without query and fragment
    clean = parsed._replace(path=path, query='', fragment='').geturl()

    return clean

def get_internal_links(url, domain_name):
    """
    Crawls a single page and returns all internal links.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, timeout=10, headers=headers)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return set()

    soup = BeautifulSoup(response.content, 'html.parser')
    internal_links = set()

    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']

        if href.startswith(('mailto:', 'tel:', 'javascript:')):
            continue

        full_url = urljoin(url, href)

        if urlparse(full_url).netloc == domain_name and urlparse(full_url).scheme in ['http', 'https']:
            cleaned_url = clean_url(full_url)
            internal_links.add(cleaned_url)

    return internal_links

def crawl_website(base_url, limit=None):
    """
    Crawls the website starting from the base_url.
    An optional limit can be set to restrict the number of pages crawled.
    """
    domain_name = urlparse(base_url).netloc
    urls_to_visit = {clean_url(base_url)}
    visited_urls = set()

    print("Starting website crawl...")
    while urls_to_visit:
        if limit and len(visited_urls) >= limit:
            print(f"Crawl limit of {limit} reached.")
            break

        url = urls_to_visit.pop()
        if url in visited_urls:
            continue

        print(f"[{len(visited_urls) + 1}] Crawling: {url}")
        visited_urls.add(url)

        try:
            new_links = get_internal_links(url, domain_name)
            urls_to_visit.update(new_links - visited_urls)
        except Exception as e:
            print(f"Failed to process {url}: {e}")

        time.sleep(0.1)

    return visited_urls

def generate_sitemap(urls, filename="sitemap.xml"):
    """
    Generates a sitemap.xml file from a set of URLs.
    """
    urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")

    today = datetime.now().strftime('%Y-%m-%d')

    for url in sorted(list(urls)):
        url_element = ET.SubElement(urlset, "url")

        loc = ET.SubElement(url_element, "loc")
        loc.text = url

        lastmod = ET.SubElement(url_element, "lastmod")
        lastmod.text = today

        changefreq = ET.SubElement(url_element, "changefreq")
        changefreq.text = "daily"

        priority = ET.SubElement(url_element, "priority")
        priority.text = "0.8"

    tree = ET.ElementTree(urlset)
    ET.indent(tree, space="  ", level=0)
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f"\nSitemap generated and saved as {filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="A simple website crawler to generate a sitemap.xml.")
    parser.add_argument("url", help="The base URL of the website to crawl.")
    parser.add_argument("--limit", type=int, help="Limit the number of pages to crawl.", default=None)
    parser.add_argument("--output", help="Output filename for the sitemap.", default="sitemap.xml")

    args = parser.parse_args()

    crawled_urls = crawl_website(args.url, limit=args.limit)

    print("\n--- Crawling Complete ---")
    print(f"Found {len(crawled_urls)} unique URLs.")

    generate_sitemap(crawled_urls, filename=args.output)
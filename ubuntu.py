import requests
import os
from urllib.parse import urlparse

def fetch_image(url, max_size_mb=5):
    """Fetches an image from the given URL and saves it to Fetched_Images directory with safety checks."""
    try:
        # Validate URL scheme
        parsed_url = urlparse(url)
        if parsed_url.scheme not in ("http", "https"):
            print(f"✗ Skipping invalid URL (not http/https): {url}")
            return

        os.makedirs("Fetched_Images", exist_ok=True)

        filename = os.path.basename(parsed_url.path) or "downloaded_image.jpg"
        filepath = os.path.join("Fetched_Images", filename)

        # Check for duplicate file
        if os.path.exists(filepath):
            print(f"✗ Duplicate detected: {filename} already exists. Skipping download.")
            return

        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()

        # Check Content-Type header
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipping non-image content: {content_type}")
            return

        # Check Content-Length header (if present)
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > max_size_mb * 1024 * 1024:
            print(f"✗ Skipping file (too large: {int(content_length)//1024//1024} MB)")
            return

        # Check Content-Disposition header for filename
        content_disp = response.headers.get("Content-Disposition", "")
        if "filename=" in content_disp:
            import re
            match = re.search(r'filename="?([^"]+)"?', content_disp)
            if match:
                filename = match.group(1)
                filepath = os.path.join("Fetched_Images", filename)
                # Check for duplicate file again with new filename
                if os.path.exists(filepath):
                    print(f"✗ Duplicate detected: {filename} already exists. Skipping download.")
                    return

        # Limit download size even if Content-Length is missing
        total_downloaded = 0
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(1024 * 1024):  # 1MB chunks
                total_downloaded += len(chunk)
                if total_downloaded > max_size_mb * 1024 * 1024:
                    print(f"✗ Download aborted: file exceeds {max_size_mb} MB")
                    f.close()
                    os.remove(filepath)
                    return
                f.write(chunk)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        print("\nConnection strengthened. Community enriched.")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    urls = input("Please enter image URLs (separated by commas): ").strip()
    url_list = [url.strip() for url in urls.split(",") if url.strip()]
    #.strip() ensures that each URL is clean and doesn't have extra spaces, which could cause errors when making the HTTP request.

    for url in url_list:
        fetch_image(url)

if __name__ == "__main__":
    main()
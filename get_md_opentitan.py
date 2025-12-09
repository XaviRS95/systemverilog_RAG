import requests
import os
import base64
import sys
import time

# --- Configuration ---
GITHUB_API_BASE = "https://api.github.com/repos"
OWNER = "lowRISC"
REPO = "opentitan"
TARGET_PATH = "hw/ip"
OUTPUT_ROOT = "scraped_docs"  # Main directory to store all results


# --- Setup and Utility Functions ---

def get_api_url(path):
    """Constructs the full GitHub API URL for a given repository path."""
    return f"{GITHUB_API_BASE}/{OWNER}/{REPO}/contents/{path}"


def fetch_dir_contents(path):
    """Fetches the list of files and directories at a given path using the GitHub API."""
    url = get_api_url(path)
    print(f"-> Fetching contents from: {url}")
    try:
        HEADERS = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            # Optional: If you use a PAT for higher rate limits, add it here:
            # 'Authorization': 'token YOUR_PERSONAL_ACCESS_TOKEN'
        }

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching directory contents for {path}: {e}", file=sys.stderr)
        return None


def fetch_and_save_file(file_info, ip_name_folder):
    """Fetches the content of a single file and saves it locally."""

    # The 'content' field in the API response is base64-encoded
    if file_info.get('content'):
        try:
            # Decode the base64 content
            file_content = base64.b64decode(file_info['content']).decode('utf-8')

            # Construct the local path
            file_name = file_info['name']
            local_file_path = os.path.join(ip_name_folder, file_name)

            # Save the file
            with open(local_file_path, 'w', encoding='utf-8') as f:
                f.write(file_content)

            print(f"   ✓ Saved file: {file_name}")

        except (ValueError, TypeError, UnicodeDecodeError) as e:
            print(f"   ✗ Error decoding or saving file {file_info['name']}: {e}", file=sys.stderr)

    else:
        # If content field is not present (e.g., for very large files), fetch via download_url
        download_url = file_info.get('download_url')
        if download_url:
            print(f"   - Falling back to download_url for {file_info['name']}...")
            try:
                content_response = requests.get(download_url, timeout=10)
                content_response.raise_for_status()

                local_file_path = os.path.join(ip_name_folder, file_info['name'])
                with open(local_file_path, 'w', encoding='utf-8') as f:
                    f.write(content_response.text)
                print(f"   ✓ Saved file via download URL: {file_info['name']}")

            except requests.exceptions.RequestException as e:
                print(f"   ✗ Error fetching file from download URL: {e}", file=sys.stderr)
        else:
            print(f"   ✗ Could not get content for file {file_info['name']}. Skipping.", file=sys.stderr)


# --- Main Execution Logic ---

def scrape_github_docs():
    """Main function to orchestrate the scraping process."""

    # 1. Ensure the root output directory exists
    os.makedirs(OUTPUT_ROOT, exist_ok=True)
    print(f"Output directory initialized: **{OUTPUT_ROOT}/**")

    # 2. Get the list of IP folders (directories) from the target path
    ip_contents = fetch_dir_contents(TARGET_PATH)
    if not ip_contents:
        print("Failed to retrieve contents of the main IP directory. Exiting.", file=sys.stderr)
        return

    # Filter to get only directories (IP blocks)
    ip_folders = [item for item in ip_contents if item['type'] == 'dir']

    if not ip_folders:
        print("No IP folders found in the target directory.", file=sys.stderr)
        return

    print(f"Found **{len(ip_folders)}** IP blocks.")
    print("-" * 30)

    # 3. Iterate through each IP block
    for ip_folder in ip_folders:
        ip_name = ip_folder['name']
        doc_subpath = f"{TARGET_PATH}/{ip_name}/doc"

        print(f"\nProcessing IP: **{ip_name}**")

        # 4. Get the contents of the /doc folder
        doc_contents = fetch_dir_contents(doc_subpath)

        if not doc_contents:
            print(f"  - No `/doc` subfolder or error accessing it for {ip_name}. Skipping.")
            continue

        # Filter for relevant markdown files
        md_files_to_fetch = [
            item for item in doc_contents
            if item['type'] == 'file' and item['name'].endswith('.md') and item['name'] != 'checklist.md'
        ]

        if not md_files_to_fetch:
            print(f"  - No relevant `.md` files found in `{ip_name}/doc`. Skipping.")
            continue

        print(f"  - Found {len(md_files_to_fetch)} `.md` file(s) to download.")

        # 5. Create the local output folder for the IP block
        ip_name_folder = os.path.join(OUTPUT_ROOT, ip_name, 'md_docu')
        os.makedirs(ip_name_folder, exist_ok=True)
        print(f"  - Created local folder: **{ip_name_folder}/**")

        # 6. Create folder to store original .md files
        md_name_folder = os.path.join(ip_name_folder, 'md_docu')
        os.makedirs(md_name_folder, exist_ok=True)
        # 7. Fetch and save each file
        for file_info in md_files_to_fetch:
            fetch_and_save_file(file_info, md_name_folder)

        print("-" * 30)

        time.sleep(5)


if __name__ == "__main__":
    scrape_github_docs()
    print("\n✅ Scraping complete.")
    print(f"All files saved in the **{OUTPUT_ROOT}/** directory.")
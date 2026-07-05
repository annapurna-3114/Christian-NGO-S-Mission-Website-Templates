import os
import re
import urllib.request
import hashlib
import zipfile
from pathlib import Path
from urllib.parse import urlparse

# Set paths
root_dir = Path(__file__).resolve().parents[2]
images_dir = root_dir / 'assets' / 'images'
templates_dir = root_dir / 'templates'

# Ensure images directory exists
images_dir.mkdir(parents=True, exist_ok=True)

# Regex to find urls inside src="..." and url(...)
src_pattern = re.compile(r'src=["\'](https?://[^"\']+)["\']')
style_url_pattern = re.compile(r'url\([&"\']?(https?://[^&"\')\s]+)[&"\']?\)')

# List of domains or keywords to ignore (libraries, fonts, etc.)
ignored_domains = [
    'cdn.tailwindcss.com',
    'cdnjs.cloudflare.com',
    'fonts.googleapis.com',
    'fonts.gstatic.com',
    'threejs.org'
]

def is_image_url(url):
    parsed = urlparse(url)
    # Ignore libraries
    if any(domain in parsed.netloc for domain in ignored_domains):
        return False
    # Check common extensions or domains
    if any(ext in parsed.path.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp']):
        return True
    if 'unsplash.com' in parsed.netloc or 'picsum.photos' in parsed.netloc:
        return True
    return False

def get_file_extension(url, headers):
    # Try from path
    parsed = urlparse(url)
    ext = Path(parsed.path).suffix.lower()
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp']:
        if ext == '.jpeg':
            return '.jpg'
        return ext
    
    # Try from content-type header
    content_type = headers.get('Content-Type', '').lower() if headers else ''
    if 'image/jpeg' in content_type:
        return '.jpg'
    elif 'image/png' in content_type:
        return '.png'
    elif 'image/gif' in content_type:
        return '.gif'
    elif 'image/svg' in content_type:
        return '.svg'
    elif 'image/webp' in content_type:
        return '.webp'
    
    return '.jpg' # default fallback

def get_existing_file(md5_hash):
    # Search for an existing file with any common image extension
    for ext in ['.jpg', '.png', '.gif', '.svg', '.webp']:
        path = images_dir / f"{md5_hash}{ext}"
        if path.exists():
            return path
    return None

def download_image(url):
    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()
    
    # Check if already downloaded
    existing = get_existing_file(url_hash)
    if existing:
        print(f"  [Found Local] {url_hash}{existing.suffix} for {url[:50]}...")
        return existing.name

    print(f"  [Downloading] {url[:60]}...")
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            headers = response.info()
            ext = get_file_extension(url, headers)
            filename = f"{url_hash}{ext}"
            filepath = images_dir / filename
            
            with open(filepath, 'wb') as f:
                f.write(response.read())
            
            print(f"    -> Saved as {filename}")
            return filename
    except Exception as e:
        print(f"    -> Failed to download: {e}")
        # Return fallback placeholder if download fails
        return 'ngo-placeholder.svg'

def process_html_file(file_path):
    print(f"\nProcessing {file_path.name}...")
    content = file_path.read_text(encoding='utf-8')
    
    # Determine the relative path prefix to images directory from the HTML file's location
    if file_path.parent == root_dir:
        prefix = 'assets/images/'
    else:
        prefix = '../assets/images/'
        
    replacements = {}
    
    # Find all http/https links
    urls = []
    urls.extend(src_pattern.findall(content))
    urls.extend(style_url_pattern.findall(content))
    
    # Unique image URLs
    image_urls = sorted(list(set([u for u in urls if is_image_url(u)])))
    
    if not image_urls:
        print("  No remote images found.")
        return
        
    for url in image_urls:
        local_filename = download_image(url)
        replacements[url] = f"{prefix}{local_filename}"
        
    # Replace in file content
    updated_content = content
    for remote_url, local_path in replacements.items():
        # Replace occurrences in src="..."
        updated_content = updated_content.replace(remote_url, local_path)
        
    if updated_content != content:
        file_path.write_text(updated_content, encoding='utf-8')
        print(f"  Successfully updated references in {file_path.name}")
    else:
        print(f"  No updates needed for {file_path.name}")

def create_zip_archive():
    zip_path = root_dir / 'images.zip'
    print(f"\nCreating zip archive of all images at {zip_path.name}...")
    try:
        image_files = list(images_dir.glob('*'))
        if not image_files:
            print("  No image files found to zip.")
            return
            
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in image_files:
                if file.is_file() and file.name != 'images.zip':
                    zipf.write(file, arcname=file.name)
        print(f"  Successfully created zip archive with {len(image_files)} images.")
    except Exception as e:
        print(f"  Failed to create zip archive: {e}")

def main():
    # Process index.html at root
    index_path = root_dir / 'index.html'
    if index_path.exists():
        process_html_file(index_path)
        
    # Process templates
    if templates_dir.exists():
        for path in templates_dir.glob('template-*.html'):
            process_html_file(path)
            
    # Create the single zip file containing all local images
    create_zip_archive()
            
    print("\nAll done! You can now commit and push the updated templates, assets/images, and images.zip to GitHub.")

if __name__ == '__main__':
    main()

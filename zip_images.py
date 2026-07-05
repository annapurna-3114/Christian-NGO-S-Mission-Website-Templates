import zipfile
from pathlib import Path

root_dir = Path(__file__).resolve().parents[2]
images_dir = root_dir / 'assets' / 'images'
zip_path = root_dir / 'images.zip'

def main():
    print(f"Creating zip archive of all images at {zip_path.name}...")
    try:
        image_files = list(images_dir.glob('*'))
        if not image_files:
            print("No image files found to zip.")
            return
            
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in image_files:
                if file.is_file() and file.name != 'images.zip':
                    zipf.write(file, arcname=file.name)
        print(f"Successfully created zip archive with {len(image_files)} images.")
    except Exception as e:
        print(f"Failed to create zip archive: {e}")

if __name__ == '__main__':
    main()

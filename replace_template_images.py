from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
templates_dir = root / 'templates'
placeholder_rel = '../assets/images/ngo-placeholder.svg'

for html_path in templates_dir.glob('template-*.html'):
    text = html_path.read_text(encoding='utf-8')
    updated = re.sub(r'https://[^"\'\s)]+', placeholder_rel, text)
    html_path.write_text(updated, encoding='utf-8')
    print(f'updated {html_path.name}')

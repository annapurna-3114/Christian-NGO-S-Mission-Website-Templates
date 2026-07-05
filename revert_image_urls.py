from pathlib import Path
import re

root = Path(__file__).resolve().parents[1] / 'templates'
for path in root.glob('template-*.html'):
    text = path.read_text(encoding='utf-8')
    text = re.sub(r'https://images\.unsplash\.com[^"\'\s)]+', '', text)
    text = re.sub(r'https://picsum\.photos[^"\'\s)]+', '', text)
    path.write_text(text, encoding='utf-8')
    print(f'updated {path.name}')

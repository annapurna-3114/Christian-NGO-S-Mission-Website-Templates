from pathlib import Path
import re

root = Path(__file__).resolve().parents[1] / 'templates'
pattern = re.compile(r'\.\./assets/images/[^"\'\s)]+')
count = 0
for path in root.glob('template-*.html'):
    text = path.read_text(encoding='utf-8')

    def repl(match):
        global count
        count += 1
        return f'https://picsum.photos/seed/christian-{count}/1600/900'

    updated = pattern.sub(repl, text)
    path.write_text(updated, encoding='utf-8')
    print(f'updated {path.name}')

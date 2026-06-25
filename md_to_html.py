import sys
import os
import argparse
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

try:
    import markdown
except ImportError:
    print("Установите markdown: pip install markdown")
    sys.exit(1)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; line-height: 1.6; color: #333; }}
        h1, h2, h3, h4 {{ color: #1a1a1a; margin-top: 1.5em; }}
        table {{ border-collapse: collapse; width: 100%; margin: 1em 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
        th {{ background: #f5f5f5; }}
        code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-size: 0.9em; }}
        pre {{ background: #f4f4f4; padding: 16px; border-radius: 6px; overflow-x: auto; }}
        pre code {{ background: none; padding: 0; }}
        blockquote {{ border-left: 4px solid #ddd; margin: 1em 0; padding: 0.5em 1em; color: #666; }}
        a {{ color: #0066cc; }}
        img {{ max-width: 100%; }}
    </style>
</head>
<body>
{body}
</body>
</html>"""


def convert_md_to_html(md_path: Path, output_dir: Path):
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "codehilite", "toc", "attr_list"])
    title = md_path.stem
    html = HTML_TEMPLATE.format(title=title, body=body)
    out_file = output_dir / (md_path.stem + ".html")
    out_file.write_text(html, encoding="utf-8")
    print(f"  {md_path.name} -> {out_file.name}")


def main():
    parser = argparse.ArgumentParser(description="Конвертация .md в .html")
    parser.add_argument("input", help="Путь к .md файлу или папке с .md файлами")
    parser.add_argument("-o", "--output", help="Папка/файл назначения (по умолчанию: *_html)")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Путь не найден: {input_path}")
        sys.exit(1)

    files = []
    if input_path.is_file():
        if not input_path.suffix.lower() == ".md":
            print(f"Файл не .md: {input_path}")
            sys.exit(1)
        files = [input_path]
        if args.output:
            output_dir = Path(args.output).resolve()
            output_dir.mkdir(parents=True, exist_ok=True)
        else:
            output_dir = input_path.parent / (input_path.stem + "_html")
            output_dir.mkdir(exist_ok=True)
    else:
        files = sorted(input_path.rglob("*.md"))
        if not files:
            print(f"Нет .md файлов в {input_path}")
            sys.exit(1)
        if args.output:
            output_dir = Path(args.output).resolve()
        else:
            output_dir = input_path.parent / (input_path.name + "_html")
        output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Конвертация {len(files)} файл(ов)...")
    for f in files:
        if input_path.is_dir():
            rel = f.relative_to(input_path)
            sub = output_dir / rel.parent
            sub.mkdir(parents=True, exist_ok=True)
        else:
            sub = output_dir
        convert_md_to_html(f, sub)

    print(f"Готово! Результаты в: {output_dir}")


if __name__ == "__main__":
    main()

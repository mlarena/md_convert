import sys
import os
import re
import argparse
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
except ImportError:
    print("Установите python-docx: pip install python-docx")
    sys.exit(1)


def parse_md_line(line: str):
    """Parse a single markdown line and return (level, text, style)."""
    # Headings
    m = re.match(r'^(#{1,6})\s+(.*)', line)
    if m:
        return ('heading', len(m.group(1)), m.group(2).strip())

    # Table row
    if line.strip().startswith('|') and line.strip().endswith('|'):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if all(re.match(r'^[-:]+$', c) for c in cells):
            return ('table_separator', 0, '')
        return ('table_row', 0, cells)

    # Blockquote
    m = re.match(r'^>\s*(.*)', line)
    if m:
        return ('blockquote', 0, m.group(1))

    # Unordered list
    m = re.match(r'^(\s*)([-*+])\s+(.*)', line)
    if m:
        indent = len(m.group(1))
        return ('ul', indent // 2, m.group(3))

    # Ordered list
    m = re.match(r'^(\s*)\d+[.)]\s+(.*)', line)
    if m:
        indent = len(m.group(1))
        return ('ol', indent // 2, m.group(2))

    # Code block
    if line.strip().startswith('```'):
        return ('code_fence', 0, line.strip().strip('`'))

    # Horizontal rule
    if re.match(r'^[-*_]{3,}\s*$', line.strip()):
        return ('hr', 0, '')

    # Empty line
    if not line.strip():
        return ('empty', 0, '')

    return ('text', 0, line)


def add_formatted_text(paragraph, text):
    """Add text with basic inline formatting (bold, italic, code)."""
    parts = re.split(r'(\*\*.*?\*\*|`[^`]+`|_[^_]+_)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('`') and part.endswith('`'):
            run = paragraph.add_run(part[1:-1])
            run.font.name = 'Courier New'
            run.font.size = Pt(9)
        elif part.startswith('_') and part.endswith('_'):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            paragraph.add_run(part)


def add_table(doc, rows):
    """Add a table from parsed rows."""
    if not rows:
        return
    num_cols = max(len(r) for r in rows if isinstance(r, list))
    table = doc.add_table(rows=len(rows), cols=num_cols)
    table.style = 'Table Grid'
    for i, row_data in enumerate(rows):
        if not isinstance(row_data, list):
            continue
        for j, cell_text in enumerate(row_data):
            if j < num_cols:
                cell = table.cell(i, j)
                cell.text = ''
                p = cell.paragraphs[0]
                add_formatted_text(p, cell_text)
                if i == 0:
                    for run in p.runs:
                        run.bold = True


def convert_md_to_docx(md_path: Path, output_dir: Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()

    style = doc.styles['Normal']
    style.font.size = Pt(11)
    style.font.name = 'Times New Roman'

    i = 0
    table_rows = []
    in_code = False
    code_lines = []

    while i < len(lines):
        line = lines[i]
        parsed = parse_md_line(line)

        if parsed[0] == 'code_fence':
            if in_code:
                # End code block
                if code_lines:
                    p = doc.add_paragraph()
                    run = p.add_run('\n'.join(code_lines))
                    run.font.name = 'Courier New'
                    run.font.size = Pt(9)
                    code_lines = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        if parsed[0] == 'heading':
            level = min(parsed[1], 4)
            doc.add_heading(parsed[2], level=level)

        elif parsed[0] == 'table_row':
            table_rows.append(parsed[2])

        elif parsed[0] == 'table_separator':
            pass

        elif parsed[0] == 'blockquote':
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.5)
            run = p.add_run(parsed[2])
            run.italic = True
            run.font.color.rgb = RGBColor(100, 100, 100)

        elif parsed[0] == 'ul':
            indent = parsed[1]
            p = doc.add_paragraph(style='List Bullet')
            p.clear()
            p.paragraph_format.left_indent = Inches(0.25 + indent * 0.25)
            add_formatted_text(p, parsed[2])

        elif parsed[0] == 'ol':
            indent = parsed[1]
            p = doc.add_paragraph(style='List Number')
            p.clear()
            p.paragraph_format.left_indent = Inches(0.25 + indent * 0.25)
            add_formatted_text(p, parsed[2])

        elif parsed[0] == 'hr':
            doc.add_paragraph('─' * 60)

        elif parsed[0] == 'text':
            if table_rows:
                add_table(doc, table_rows)
                table_rows = []
            p = doc.add_paragraph()
            add_formatted_text(p, parsed[2])

        elif parsed[0] == 'empty':
            if table_rows:
                add_table(doc, table_rows)
                table_rows = []

        i += 1

    if table_rows:
        add_table(doc, table_rows)

    out_file = output_dir / (md_path.stem + ".docx")
    doc.save(str(out_file))
    print(f"  {md_path.name} -> {out_file.name}")


def main():
    parser = argparse.ArgumentParser(description="Конвертация .md в .docx (Word)")
    parser.add_argument("input", help="Путь к .md файлу или папке с .md файлами")
    parser.add_argument("-o", "--output", help="Папка/файл назначения (по умолчанию: *_docx)")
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
            output_dir = input_path.parent / (input_path.stem + "_docx")
            output_dir.mkdir(exist_ok=True)
    else:
        files = sorted(input_path.rglob("*.md"))
        if not files:
            print(f"Нет .md файлов в {input_path}")
            sys.exit(1)
        if args.output:
            output_dir = Path(args.output).resolve()
        else:
            output_dir = input_path.parent / (input_path.name + "_docx")
        output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Конвертация {len(files)} файл(ов)...")
    for f in files:
        if input_path.is_dir():
            rel = f.relative_to(input_path)
            sub = output_dir / rel.parent
            sub.mkdir(parents=True, exist_ok=True)
        else:
            sub = output_dir
        convert_md_to_docx(f, sub)

    print(f"Готово! Результаты в: {output_dir}")


if __name__ == "__main__":
    main()

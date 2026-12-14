from __future__ import annotations
import json, re, sys, zipfile
from pathlib import Path
from tkinter import Tk, filedialog, messagebox
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / 'assets' / 'insignias'
DATA = ROOT / 'data' / 'catalogo.json'
DOWNLOADS = ROOT / 'descargas'
TYPE_CODES = {'Actividad 1': 'A1', 'Actividad 2': 'A2', 'Proyecto modular e integrador': 'PMI'}

def norm(s):
    return re.sub(r'\s+', ' ', str(s or '').strip()).casefold()

def choose_workbook():
    root = Tk(); root.withdraw(); root.attributes('-topmost', True)
    path = filedialog.askopenfilename(title='Selecciona el Excel maestro de insignias', filetypes=[('Excel', '*.xlsx')])
    root.destroy()
    return Path(path) if path else None

def main():
    workbook = Path(sys.argv[1]) if len(sys.argv) > 1 else choose_workbook()
    if not workbook or not workbook.exists():
        print('No se seleccionó un Excel válido.'); return 2
    if not IMAGES.exists():
        print(f'No existe la carpeta de imágenes: {IMAGES}'); return 2
    wb = load_workbook(workbook, data_only=True)
    if not {'Materias', 'Insignias'}.issubset(wb.sheetnames):
        raise ValueError('El Excel debe incluir las hojas Materias e Insignias.')
    ws_m, ws_i = wb['Materias'], wb['Insignias']
    mh = {str(c.value).strip(): i for i,c in enumerate(ws_m[1])}
    ih = {str(c.value).strip(): i for i,c in enumerate(ws_i[1])}
    required_m = ['ID materia', 'Nombre de materia', 'Estado']
    required_i = ['ID materia', 'Nombre de materia', 'Tipo de insignia', 'Título', 'Descripción para copiar', 'Nombre exacto del archivo en Drive']
    for h in required_m:
        if h not in mh: raise ValueError(f'Falta la columna en Materias: {h}')
    for h in required_i:
        if h not in ih: raise ValueError(f'Falta la columna en Insignias: {h}')
    files = {p.name.casefold(): p for p in IMAGES.glob('*.png')}
    badges_by_subject = {}
    for row in ws_i.iter_rows(min_row=2, values_only=True):
        subject_id = str(row[ih['ID materia']] or '').strip()
        if not subject_id: continue
        item = {
            'id': str(row[ih.get('ID insignia', 0)] or '').strip(),
            'type': str(row[ih['Tipo de insignia']] or '').strip(),
            'title': str(row[ih['Título']] or '').strip(),
            'description': str(row[ih['Descripción para copiar']] or '').strip(),
            'filename': str(row[ih['Nombre exacto del archivo en Drive']] or '').strip(),
        }
        if item['type'] not in TYPE_CODES:
            raise ValueError(f"Tipo de insignia desconocido: {item['type']} ({subject_id})")
        match = files.get(item['filename'].casefold()) if item['filename'] else None
        item['file'] = match
        badges_by_subject.setdefault(subject_id, []).append(item)
    catalog = []
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    for p in DOWNLOADS.glob('*.zip'): p.unlink()
    missing = []
    for row in ws_m.iter_rows(min_row=2, values_only=True):
        sid = str(row[mh['ID materia']] or '').strip()
        if not sid: continue
        name = str(row[mh['Nombre de materia']] or '').strip()
        status = str(row[mh['Estado']] or 'Activa').strip()
        num = int(re.search(r'(\d+)$', sid).group(1))
        code = f'I-{num:02d}'
        subject_badges = badges_by_subject.get(sid, [])
        subject_badges.sort(key=lambda b: list(TYPE_CODES).index(b['type']))
        out_badges = []
        zip_path = DOWNLOADS / f'{code}.zip'
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for b in subject_badges:
                img = b['file']
                image_path = f"assets/insignias/{img.name}" if img else None
                if img:
                    zf.write(img, arcname=img.name)
                else:
                    missing.append(f"{code} · {b['type']} · {name}")
                out_badges.append({
                    'id': b['id'], 'type': b['type'], 'title': b['title'],
                    'description': b['description'], 'image': image_path,
                    'status': 'Disponible' if img else ('En elaboración' if status == 'En elaboración' else 'Imagen pendiente')
                })
        if not subject_badges: zip_path.unlink(missing_ok=True)
        catalog.append({'id': sid, 'code': code, 'name': name, 'category': str(row[mh.get('Categoría', 0)] or '').strip(),
                        'status': status, 'badges': out_badges})
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Catálogo generado: {len(catalog)} materias')
    print(f'Imágenes disponibles: {sum(bool(b["image"]) for s in catalog for b in s["badges"])}')
    print(f'Insignias sin imagen: {len(missing)}')
    for x in missing: print(' -', x)
    print(f'Archivo actualizado: {DATA}')
    return 0

if __name__ == '__main__':
    try:
        code = main()
        if code == 0:
            try:
                root = Tk(); root.withdraw(); messagebox.showinfo('Catálogo actualizado', 'El catálogo JSON y los ZIP por materia se actualizaron correctamente.\n\nAhora revisa los cambios y súbelos a GitHub.'); root.destroy()
            except Exception: pass
        raise SystemExit(code)
    except Exception as e:
        print('ERROR:', e)
        try:
            root = Tk(); root.withdraw(); messagebox.showerror('No se pudo actualizar', str(e)); root.destroy()
        except Exception: pass
        raise SystemExit(1)

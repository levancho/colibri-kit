"""Build reproducible, self-contained agent-skill downloads from the release source."""
from pathlib import Path
import json
from zipfile import ZipFile, ZipInfo, ZIP_STORED

root = Path(__file__).resolve().parents[1]
version = json.loads((root / 'package.json').read_text())['version']
dest = root / 'site/dist/downloads'
dest.mkdir(parents=True, exist_ok=True)
for name in ('colibri-kit', 'colibri-ui'):
    source = root / 'skills' / name
    if not (source / 'SKILL.md').is_file():
        raise SystemExit(f'Missing skill entrypoint: {name}')
    with ZipFile(dest / f'{name}-skill-{version}.zip', 'w', compression=ZIP_STORED) as archive:
        for path in sorted(source.rglob('*')):
            if not path.is_file() or path.name.startswith('.'):
                continue
            info = ZipInfo(str(path.relative_to(source.parent)), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_STORED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    print(f'Included {name} skill download {version}')

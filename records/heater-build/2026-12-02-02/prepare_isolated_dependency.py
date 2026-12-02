"""Restore only missing TMCStepper files from the exact cached source archive."""
from pathlib import Path
import hashlib
import zipfile
from platformio.package.manager.library import LibraryPackageManager
from platformio.package.meta import PackageItem, PackageSpec

root = Path(__file__).resolve().parents[3]
cache = Path.home() / '.platformio/.cache/downloads'
target = root / '.pio-solenoid/libdeps/STM32H743Vx_spc/TMCStepper'
uri = 'https://github.com/MarlinFirmware/TMCStepper/archive/marlin-2.1.3.x.zip'
archives = []
for candidate in cache.iterdir():
    if candidate.is_file() and zipfile.is_zipfile(candidate):
        with zipfile.ZipFile(candidate) as z:
            if z.namelist()[0] == 'TMCStepper-marlin-2.1.3.x/':
                archives.append(candidate)
assert len(archives) == 1, archives
source = archives[0]
print('Source archive:', source)
print('Archive SHA256:', hashlib.sha256(source.read_bytes()).hexdigest())
restored = checked = 0
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    for item in z.infolist():
        if item.is_dir():
            continue
        relative = Path(*Path(item.filename).parts[1:])
        if relative.parts[0] in ('docs', 'examples'):
            continue
        destination = (target / relative).resolve()
        assert destination.is_relative_to(target.resolve())
        expected = z.read(item)
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(expected)
            restored += 1
        assert destination.read_bytes() == expected, relative
        checked += 1
manager = LibraryPackageManager(str(target.parent))
metadata = manager.build_metadata(str(target), PackageSpec(uri))
assert metadata.name == 'TMCStepper' and str(metadata.version) == '0.8.8'
PackageItem(str(target), metadata).dump_meta()
assert PackageItem(str(target)).metadata is not None
print(f'PASS: {checked} archive files verified; {restored} missing files restored')
print('PASS: PlatformIO metadata regenerated from actual library manifest and source URI')


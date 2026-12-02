"""Download pinned Android CLI tooling into the workspace; verify ZIP hashes."""
from pathlib import Path
import hashlib
import json
import shutil
import urllib.request
import zipfile

root = Path(__file__).resolve().parents[2]
tools = root / 'tools/android'
downloads = tools / 'downloads'
downloads.mkdir(parents=True, exist_ok=True)
records = root / 'records/pwlink-android/2026-12-02-01'
records.mkdir(parents=True, exist_ok=True)
manifest = []

def download(url, name, expected):
    target = downloads / name
    if not target.exists():
        print('Downloading', url, flush=True)
        urllib.request.urlretrieve(url, target)
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual != expected:
        raise RuntimeError(f'SHA256 mismatch: {target}; expected {expected}; got {actual}')
    manifest.append({'url': url, 'path': str(target.relative_to(root)), 'sha256': actual})
    print('Verified', name, flush=True)
    return target

def extract(archive, destination):
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as source:
        for member in source.infolist():
            if not (destination / member.filename).resolve().is_relative_to(destination.resolve()):
                raise RuntimeError('Archive path escapes destination')
        source.extractall(destination)

sdk_name = 'commandlinetools-win-15859902_latest.zip'
sdk = download('https://dl.google.com/android/repository/' + sdk_name, sdk_name,
               '90ae805d20434428bffcb699c290860f19bb5f66a67e6b330067e3de801fb04a')
sdk_home = tools / 'sdk'
sdk_cli = sdk_home / 'cmdline-tools/22.0'
if not (sdk_cli / 'bin/sdkmanager.bat').exists():
    staging = tools / 'commandline-extracted'
    extract(sdk, staging)
    (sdk_home / 'cmdline-tools').mkdir(parents=True, exist_ok=True)
    shutil.copytree(staging / 'cmdline-tools', sdk_cli, dirs_exist_ok=True)

gradle_name = 'gradle-8.7-bin.zip'
gradle_url = 'https://services.gradle.org/distributions/' + gradle_name
with urllib.request.urlopen(gradle_url + '.sha256') as response:
    gradle_hash = response.read().decode('ascii').strip()
gradle = download(gradle_url, gradle_name, gradle_hash)
if not (tools / 'gradle-8.7/bin/gradle.bat').exists():
    extract(gradle, tools)

# Android's JDK image transform needs jlink, which trimmed IDE runtimes may omit.
jdk_metadata = {
    'release': 'jdk-21.0.13.1+2',
    'source': 'https://api.adoptium.net/v3/assets/latest/21/hotspot?architecture=x64&image_type=jdk&os=windows',
    'package': {
        'name': 'OpenJDK21U-jdk_x64_windows_hotspot_21.0.13.1_2.zip',
        'link': 'https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_windows_hotspot_21.0.13.1_2.zip',
        'checksum': 'bbebea1469996b276683c9299c227b294f85c847039c82633218186a4ad4fbf2',
    },
}
jdk_package = jdk_metadata['package']
(records / 'jdk-download-metadata.json').write_text(json.dumps(jdk_metadata, indent=2), encoding='utf-8')
jdk_zip = download(jdk_package['link'], jdk_package['name'], jdk_package['checksum'])
if not (tools / 'jdk/bin/jlink.exe').exists():
    destination = tools / 'jdk'
    with zipfile.ZipFile(jdk_zip) as source:
        for member in source.infolist():
            parts = Path(member.filename).parts[1:]
            if not parts:
                continue
            target = destination.joinpath(*parts).resolve()
            if not target.is_relative_to(destination.resolve()):
                raise RuntimeError('JDK archive path escapes destination')
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read(member))
(records / 'tool-downloads.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print('Tool downloads ready. Install SDK platforms;android-35 and build-tools;35.0.0 next.', flush=True)

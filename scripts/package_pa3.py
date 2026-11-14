#!/usr/bin/env python3
"""Package the PA3 submission with an explicit allowlist and evidence audit."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = 'PA3-Group09'
EXCLUDED_PARTS = {'.git', 'node_modules', '.next', '.venv', 'venv', 'env', '__pycache__', '.pytest_cache', '.ruff_cache', '.mypy_cache', '.cache', 'build', 'dist', '.DS_Store', '__MACOSX', '.idea', '.vscode'}
EXCLUDED_SUFFIXES = {'.pyc', '.pyo', '.log', '.tmp', '.pem', '.key', '.p12', '.pfx', '.sqlite', '.sqlite3', '.db', '.aiff', '.webm'}
SOURCE_DIRS = ['backend', 'ui-prototype', 'src']
DOC_DIRS = ['docs/requirements', 'docs/analysis-and-design', 'docs/test', 'docs/management/weekly_reports', 'docs/pa3-submission', 'docs/assets']
MANAGEMENT_NAMES = ['project_plan', 'weekly_reports', 'ai_usage_appendix', 'team_contract']
REQUIRED = [
    'README.md', 'Changes.md', 'Changes.pdf',
    'docs/management/project_plan.md', 'docs/management/project_plan.pdf',
    'docs/requirements/vision_document.md', 'docs/requirements/vision_document.pdf',
    'docs/requirements/use_cases.md', 'docs/requirements/use_cases.pdf',
    'docs/management/weekly_reports.md', 'docs/management/weekly_reports.pdf',
    'docs/management/ai_usage_appendix.md', 'docs/management/ai_usage_appendix.pdf',
    'docs/pa3-submission/README.md', 'docs/pa3-submission/requirements-audit.md',
    'docs/pa3-submission/process-evidence.md', 'docs/pa3-submission/verification.md',
    'backend/app.py', 'backend/schema.sql', 'backend/pyproject.toml', 'backend/uv.lock',
    'ui-prototype/package.json', 'ui-prototype/bun.lock', 'ui-prototype/src/app/booking/page.tsx',
    'src/specs/001-session-booking/spec.md', 'src/specs/001-session-booking/plan.md',
    'src/specs/001-session-booking/tasks.md', 'scripts/start_pa3.sh',
]


def permitted(path: Path) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    rel = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in rel.parts):
        return False
    if path.name.startswith('.env') and path.name != '.env.example':
        return False
    if path.name in {'.account', '.envrc', '.netrc', 'tsconfig.tsbuildinfo'}:
        return False
    return path.suffix.lower() not in EXCLUDED_SUFFIXES


def collect_files(include_video: bool = False) -> list[Path]:
    result: set[Path] = set()
    for directory in SOURCE_DIRS + DOC_DIRS:
        location = ROOT / directory
        if location.exists():
            result.update(p for p in location.rglob('*') if permitted(p))
    for name in MANAGEMENT_NAMES:
        for suffix in ['.md', '.pdf']:
            p = ROOT / 'docs' / 'management' / (name + suffix)
            if permitted(p):
                result.add(p)
    for name in ['README.md', 'README.pdf', 'Changes.md', 'Changes.pdf', '.gitignore', '.env.example']:
        p = ROOT / name
        if permitted(p):
            result.add(p)
    for p in (ROOT / 'scripts').rglob('*'):
        if permitted(p) and p.suffix in {'.py', '.sh', '.ps1', '.md'}:
            result.add(p)
    for name in ['narration.txt', 'captions.srt', 'video-result.json', 'browser-result.json', 'demo-calendar.ics']:
        artifact = ROOT / 'deliverables/pa3-demo' / name
        if permitted(artifact):
            result.add(artifact)
    if include_video:
        video = ROOT / 'deliverables/pa3-demo/mentora-pa3-demo.mp4'
        if permitted(video):
            result.add(video)
    return sorted(result, key=lambda p: p.relative_to(ROOT).as_posix())


def evidence_gaps(files: list[Path]) -> list[str]:
    gaps = [f'Missing required file: {name}' for name in REQUIRED if not (ROOT / name).is_file()]
    youtube = ROOT / 'docs/pa3-submission/youtube-url.txt'
    url = youtube.read_text().strip() if youtube.exists() else ''
    if not re.fullmatch(r'https://(?:www\.)?(?:youtube\.com/watch\?v=[A-Za-z0-9_-]{11}(?:&[^\s]*)?|youtu\.be/[A-Za-z0-9_-]{11}(?:\?[^\s]*)?)', url):
        gaps.append('Actual YouTube watch URL missing or invalid in docs/pa3-submission/youtube-url.txt')
    if not (ROOT / 'docs/assets/jira-pa3.png').is_file():
        gaps.append('Current PA3 Jira screenshot missing: docs/assets/jira-pa3.png')
    # Every included authored Markdown document should have its matching PDF.
    for path in files:
        rel = path.relative_to(ROOT)
        if path.suffix == '.md' and (rel.parts[0] == 'docs' or rel.as_posix().startswith('src/specs/')):
            if not path.with_suffix('.pdf').is_file():
                gaps.append(f'Matching PDF not included yet: {rel.with_suffix(".pdf").as_posix()}')
    # Check relative local image links in Markdown; ignore remote/data/anchor links.
    for path in files:
        if path.suffix != '.md':
            continue
        for target in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', path.read_text(errors='replace')):
            target = target.split(' "', 1)[0].strip('<>')
            if re.match(r'^(https?://|data:|#)', target):
                continue
            if not (path.parent / target).exists():
                gaps.append(f'Broken screenshot reference in {path.relative_to(ROOT)}: {target}')
    return gaps


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict', action='store_true', help='Refuse packaging while any evidence gap remains')
    parser.add_argument('--check-only', action='store_true', help='Report files/gaps without writing an archive')
    parser.add_argument('--include-video', action='store_true', help='Create a separate archive with the standalone MP4; default uses the required YouTube link')
    args = parser.parse_args()
    files = collect_files(include_video=args.include_video)
    gaps = evidence_gaps(files)
    if args.include_video and not (ROOT / 'deliverables/pa3-demo/mentora-pa3-demo.mp4').is_file():
        gaps.append('Requested standalone MP4 is missing')
    print(f'Allowlisted files: {len(files)}')
    for gap in gaps:
        print(f'OPEN: {gap}')
    if args.check_only or (args.strict and gaps):
        return 2 if gaps else 0
    git_log = subprocess.run(['git', '-C', str(ROOT), 'log', '--graph', '--date=iso-strict', '--pretty=format:%h %an <%ae> %ad %s'], check=True, capture_output=True, text=True).stdout + '\n'
    revision = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], check=True, capture_output=True, text=True).stdout.strip()
    audit = ['# PA3 package audit', 'Author: packaging script | Reviewer: pending team review | Editor: packaging script', '', f'Created UTC: {datetime.now(timezone.utc).isoformat()}', f'Git HEAD: {revision}', f'Allowlisted repository files: {len(files)}', '', '## File and link checks', 'Author: packaging script | Reviewer: pending team review | Editor: packaging script', '', 'This archive is not a claim of complete course readiness.']
    audit.extend(f'- {gap}' for gap in gaps)
    audit.extend(['', '## Manual evidence checks', 'Author: packaging script | Reviewer: pending team review | Editor: packaging script', '', '- Verify the actual YouTube URL is accessible and Unlisted/Public; URL syntax alone does not establish this.', '- Verify authentic PA3 planning/Scrum/review minutes, actual TA feedback and completed human review; old reports do not establish these facts.', '', 'The exported Git log is generated for this archive; pre-existing working-tree git_log.txt files are not modified.', 'Dependency folders, build output, caches, real environment files and unrelated deliverables are excluded.'])
    dist = ROOT / 'dist'
    dist.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dist, prefix='.pa3-', suffix='.zip', delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(temp_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in files:
                archive.write(path, f'{PACKAGE}/{path.relative_to(ROOT).as_posix()}')
            archive.writestr(f'{PACKAGE}/git_log.txt', git_log)
            archive.writestr(f'{PACKAGE}/PACKAGE-AUDIT.md', '\n'.join(audit) + '\n')
        with zipfile.ZipFile(temp_path) as archive:
            if archive.testzip() is not None:
                raise RuntimeError('Archive CRC verification failed')
            if any(not name.startswith(PACKAGE + '/') for name in archive.namelist()):
                raise RuntimeError('Unexpected archive root')
        if not args.include_video and temp_path.stat().st_size >= 20_000_000:
            raise RuntimeError('Submission archive exceeds 20,000,000 bytes; existing archive preserved')
        filename = f'{PACKAGE}-with-video.zip' if args.include_video else f'{PACKAGE}.zip'
        destination = dist / filename
        temp_path.replace(destination)
    finally:
        if temp_path.exists():
            temp_path.unlink()
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    print(f'Created: {destination}')
    print(f'Size: {destination.stat().st_size / 1024 / 1024:.2f} MiB')
    print(f'SHA256: {digest}')
    print(f'File/link check gaps: {len(gaps)}. Rubric readiness still requires the manual checks in PACKAGE-AUDIT.md.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

"""Compact explicitly selected tool logs before they reach a model. Local CLI only."""
import argparse
from contextlib import closing
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import stat
import sys
import time


MAX_INPUT = 4 * 1024 * 1024
MAX_STORED = 64 * 1024 * 1024
TTL = 24 * 3600
SGR = re.compile(r"\x1b\[[0-9;]*m")
TEST_PATH = r"[\w@./\-]+\.(?:[cm]?[jt]sx?|py)"
PASS = re.compile(
    rf"(?: *✓ {TEST_PATH} \(\d+ tests?\) +[\d.]+m?s"
    rf"| *PASS +{TEST_PATH}"
    rf"|[\w./\-]+\.py(?:::[\w.\-]+)+ +PASSED(?: +\[ *\d{{1,3}}%\])?)"
)
ROUTE = re.compile(r"[├└┌] [○ƒ●] /[\w./@%()\[\]~+\-]*")
SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY, project TEXT NOT NULL, expires INTEGER NOT NULL,
    inputs INTEGER DEFAULT 0, original INTEGER DEFAULT 0, delivered INTEGER DEFAULT 0,
    reads INTEGER DEFAULT 0, reread INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS spans (
    session TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    ref TEXT NOT NULL, first INTEGER NOT NULL, last INTEGER NOT NULL, body BLOB NOT NULL,
    PRIMARY KEY (session, ref, first)
);
"""


def compact(data, kind, ref):
    if b'\x00' in data or data.count(b'\n') >= 80_000:
        return data, []
    try:
        rows = data.decode('utf-8').split('\n')
    except UnicodeDecodeError:
        return data, []
    # A patch can contain lines that look exactly like a successful test result.
    if any(line.startswith(('diff --git ', '@@ ', '+++ ', '--- ')) for line in rows):
        return data, []
    rendered = bytearray()
    spans = []
    block = bytearray()
    first = 0
    in_routes = False

    def flush(last):
        if not block:
            return
        count = last - first + 1
        label = 'passing test' if kind == 'tests' else 'route'
        marker = f'[Amem: {count} {label} lines | amem-output read {ref} {first} {last}]\n'.encode()
        if count >= 3 and len(marker) < len(block):
            spans.append((first, last, bytes(block)))
            rendered.extend(marker)
        else:
            rendered.extend(block)
        block.clear()

    for index, row in enumerate(rows, 1):
        line = SGR.sub('', row).rstrip(' \t\r')
        raw = row.encode() + (b'\n' if index < len(rows) else b'')
        match = PASS.fullmatch(line) if kind == 'tests' else in_routes and ROUTE.fullmatch(line)
        if match:
            if not block:
                first = index
            block.extend(raw)
        else:
            flush(index - 1)
            rendered.extend(raw)
        if kind == 'next-build':
            if re.fullmatch(r'Route \((?:app|pages)\)(?:\s+Size\s+First Load JS)?', line):
                in_routes = True
            elif not line.startswith(('├', '└', '┌', '│')):
                in_routes = False
    flush(len(rows))
    return bytes(rendered), spans


def connect():
    if os.name != 'posix':
        raise ValueError('The local output CLI requires macOS or Linux')
    folder = Path.home() / '.alprouter-amem-output'
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_mode & 0o077 or info.st_uid != os.getuid():
        raise ValueError('Amem needs a private cache directory owned by the current user')
    path = folder / 'sessions.sqlite3'
    fd = os.open(path, os.O_NOFOLLOW | os.O_RDWR | os.O_CREAT, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or info.st_uid != os.getuid() or info.st_nlink != 1:
            raise ValueError('Amem needs a private cache file owned by the current user')
    finally:
        os.close(fd)
    db = sqlite3.connect(path, timeout=2, isolation_level=None)
    try:
        db.execute('PRAGMA foreign_keys = ON')
        db.execute('PRAGMA secure_delete = ON')
        db.executescript(SCHEMA)
        db.execute('DELETE FROM sessions WHERE expires <= ?', (int(time.time()),))
        db.execute('BEGIN IMMEDIATE')
    except BaseException:
        db.close()
        raise
    return db


def action(db, args, data=b''):
    project = hashlib.sha256(os.fsencode(Path.cwd().resolve())).hexdigest()
    if args.command == 'start':
        if db.execute('SELECT COUNT(*) FROM sessions').fetchone()[0] >= 2048:
            raise ValueError('Local session limit reached')
        session = secrets.token_hex(16)
        db.execute('INSERT INTO sessions (id, project, expires) VALUES (?, ?, ?)',
                   (session, project, int(time.time()) + TTL))
        return (session + '\n').encode()
    session = os.environ.get('AMEM_OUTPUT_SESSION', '')
    row = db.execute('SELECT inputs, original, delivered, reads, reread FROM sessions WHERE id=? AND project=? AND expires>?',
                     (session, project, int(time.time()))).fetchone()
    if row is None:
        raise ValueError('Start a session in this working directory and export AMEM_OUTPUT_SESSION')
    if args.command == 'clear':
        db.execute('DELETE FROM sessions WHERE id=?', (session,))
        return b''
    if args.command == 'pack':
        ref = secrets.token_hex(8)
        output, spans = compact(data, args.kind, ref)
        if spans:
            used = db.execute('SELECT COUNT(*), COALESCE(SUM(length(body)), 0) FROM spans').fetchone()
            if used[0] + len(spans) > 16384 or used[1] + sum(len(s[2]) for s in spans) > MAX_STORED:
                output = data
            else:
                db.executemany('INSERT INTO spans VALUES (?, ?, ?, ?, ?)',
                               ((session, ref, *span) for span in spans))
        db.execute('UPDATE sessions SET inputs=inputs+1, original=original+?, delivered=delivered+? WHERE id=?',
                   (len(data), len(output), session))
        return output
    if args.command == 'read':
        if not (1 <= args.first <= args.last <= 80_000):
            raise ValueError('Use a valid inclusive line range from one Amem marker')
        span = db.execute('SELECT first, body FROM spans WHERE session=? AND ref=? AND first<=? AND last>=?',
                          (session, args.ref, args.first, args.last)).fetchone()
        if span is None:
            raise ValueError('Range unavailable in this session')
        lines = span[1].split(b'\n')
        begin = args.first - span[0]
        end = args.last - span[0] + 1
        output = b'\n'.join(lines[begin:end]) + (b'\n' if end < len(lines) else b'')
        db.execute('UPDATE sessions SET reads=reads+1, reread=reread+? WHERE id=?', (len(output), session))
        return output
    inputs, original, delivered, reads, reread = row

    def tokens(size):
        return (size + 3) // 4

    net = tokens(original) - tokens(delivered) - tokens(reread) - args.extra_input_tokens
    report = dict(outputs=inputs, original_bytes=original, delivered_bytes=delivered, rereads=reads,
                  reread_bytes=reread, original_tokens_est=tokens(original), delivered_tokens_est=tokens(delivered),
                  reread_tokens_est=tokens(reread), extra_input_tokens=args.extra_input_tokens, net_tokens_est=net)
    if args.input_rate is not None:
        rate = args.input_rate * (1 - args.cached_fraction) + (args.cached_rate or 0) * args.cached_fraction
        report['net_usd_est'] = round(net * rate / 1_000_000, 9)
    return (json.dumps(report, indent=2) + '\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('start', help='create a local 24-hour session in this working directory')
    sub.add_parser('pack', help='filter a UTF-8 log on stdin').add_argument('kind', choices=['tests', 'next-build'])
    read = sub.add_parser('read', help='retrieve an omitted range from a printed marker')
    read.add_argument('ref')
    read.add_argument('first', type=int)
    read.add_argument('last', type=int)
    sub.add_parser('clear', help='erase this session and its omitted output')
    usage = sub.add_parser('usage', help='local estimates using four UTF-8 bytes per token')
    usage.add_argument('--input-rate', type=float, help='USD per million uncached input tokens')
    usage.add_argument('--cached-rate', type=float, help='USD per million cached input tokens')
    usage.add_argument('--cached-fraction', type=float, default=0, help='assumed cache share for both scenarios')
    usage.add_argument('--extra-input-tokens', type=int, default=0, help='extra input for retries and follow-ups')
    args = parser.parse_args()
    if args.command == 'usage':
        rates = [rate for rate in (args.input_rate, args.cached_rate) if rate is not None]
        if (not all(math.isfinite(rate) and rate >= 0 for rate in rates) or not 0 <= args.cached_fraction <= 1
                or args.extra_input_tokens < 0 or (args.cached_fraction and None in (args.cached_rate, args.input_rate))):
            parser.error('Supply valid nonnegative rates, token counts and cache share, and both rates for a cached estimate')
    data = b''
    if args.command == 'pack':
        data = sys.stdin.buffer.read(MAX_INPUT + 1)
        if len(data) > MAX_INPUT:
            sys.stdout.buffer.write(data)
            shutil.copyfileobj(sys.stdin.buffer, sys.stdout.buffer)
            return 0
    try:
        with closing(connect()) as db, db:
            output = action(db, args, data)
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f'Amem: {exc}', file=sys.stderr)
        if args.command != 'pack':
            return 1
        output = data
    sys.stdout.buffer.write(output)
    return 0


if __name__ == '__main__':
    sys.exit(main())

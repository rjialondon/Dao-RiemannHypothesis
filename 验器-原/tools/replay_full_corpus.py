#!/usr/bin/env python3
"""Run two pinned reference checkers over the complete published proof export.

This is orchestration, hashing and reporting, not a proof checker. Inputs remain
in --work (or an explicit local input directory); --out contains small evidence.
Requires Python 3.9+, curl and zstd on POSIX. No DaoCode/Sifang tool is involved.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import signal
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
TIMEOUT = 40 * 60
RSS_LIMIT = 12 * 1024**3
SOLUTION = 'readable-solution.ndjson'
CHALLENGE = 'challenge.ndjson'
TARGETS = ['riemannHypothesis', 'riemannZeta_eq_zero_re',
           'LFunction_ne_zero_of_half_lt_re', 'LFunction_eq_zero_re',
           'LFunction_eq_zero_re_of_isPrimitive']
AXIOMS = ['propext', 'Quot.sound', 'Classical.choice']


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    partial = path.with_name(path.name + '.tmp')
    partial.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    partial.replace(path)


def hash_file(path):
    digest = hashlib.sha256()
    size = 0
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
            size += len(chunk)
    return {'bytes': size, 'sha256': digest.hexdigest()}


def verify_file(path, expected):
    observed = hash_file(path)
    if any(observed[key] != expected[key] for key in ('bytes', 'sha256')):
        raise ValueError(f'file identity mismatch: {path.name}: {observed}')
    return observed


def load_locks(repo):
    publication = json.loads((repo / '证明正文/发布索引.json').read_text())
    source = json.loads((repo / '证明正文/来源锁.json').read_text())
    tools = json.loads((repo / '验器-原/upstream/lock.json').read_text())
    expected_names = {SOLUTION + '.zst', CHALLENGE + '.zst'}
    if len(publication['exports']) != 2 or {r['name'] for r in publication['exports']} != expected_names:
        raise ValueError('expected exactly the readable solution and challenge exports')
    if source['targets'] != TARGETS or source['permitted_axioms'] != AXIOMS:
        raise ValueError('unexpected target names or axiom policy')
    for row in publication['exports']:
        original = next(r for r in source['exports'] if Path(r['path']).name == row['name'])
        for field in ('bytes', 'sha256', 'uncompressed'):
            if row[field] != original[field]:
                raise ValueError('publication/source lock disagreement: ' + row['name'])
        wanted = ('https://github.com/rjialondon/Dao-RiemannHypothesis/releases/download/'
                  + publication['release_tag'] + '/' + row['name'])
        if row['download_url'] != wanted or not re.fullmatch(r'[a-zA-Z0-9_.-]+', publication['release_tag']):
            raise ValueError('unexpected Release download location')
    return publication, source, tools


def prepare_inputs(publication, work, out, local_dir=None):
    records = []
    paths = {}
    if local_dir is None:
        required = sum(r['bytes'] + r['uncompressed']['bytes'] for r in publication['exports']) + 512 * 1024**2
        free = shutil.disk_usage(work).free
        if free < required:
            raise ValueError(f'insufficient disk for compressed and expanded inputs: free={free}, need={required}')
    for row in publication['exports']:
        name = row['name'].removesuffix('.zst')
        if local_dir is not None:
            path = (local_dir / name).resolve(strict=True)
            if not path.is_file() or path.parent != local_dir:
                raise ValueError('local input must be a regular file directly inside --local-input-dir')
            identity = verify_file(path, row['uncompressed'])
            records.append({'file': name, 'mode': 'local_uncompressed_rehashed',
                            'compressed_verification': 'not performed in local-input mode', **identity})
        else:
            compressed = work / row['name']
            partial = compressed.with_suffix(compressed.suffix + '.part')
            print('Downloading ' + row['name'], flush=True)
            with (out / (row['name'] + '.download.log')).open('xb') as log:
                subprocess.run(['curl', '--fail', '--location', '--silent', '--show-error',
                                '--proto', '=https', '--proto-redir', '=https',
                                '--connect-timeout', '30', '--max-time', '180', '--retry', '2',
                                row['download_url'], '-o', str(partial)],
                               stdin=subprocess.DEVNULL, stdout=log, stderr=log, check=True, timeout=600)
            compressed_identity = verify_file(partial, row)
            partial.replace(compressed)
            path = work / name
            expanded_partial = work / (name + '.part')
            digest = hashlib.sha256()
            size = 0
            print('Expanding and hashing ' + row['name'], flush=True)
            with (out / (row['name'] + '.zstd.log')).open('xb') as log:
                decoder = subprocess.Popen(['zstd', '-d', '-c', '--', str(compressed)],
                                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log)
                try:
                    with expanded_partial.open('xb') as output:
                        for chunk in iter(lambda: decoder.stdout.read(4 * 1024 * 1024), b''):
                            size += len(chunk)
                            if size > row['uncompressed']['bytes']:
                                raise ValueError('expanded input exceeds locked size: ' + name)
                            digest.update(chunk)
                            output.write(chunk)
                    code = decoder.wait()
                finally:
                    decoder.stdout.close()
                    if decoder.poll() is None:
                        decoder.kill()
                        decoder.wait()
            identity = {'bytes': size, 'sha256': digest.hexdigest()}
            if code != 0 or identity != row['uncompressed']:
                raise ValueError('zstd decode or expanded input identity failed: ' + name)
            expanded_partial.replace(path)
            records.append({'file': name, 'mode': 'release_download', 'url': row['download_url'],
                            'compressed': compressed_identity, **identity})
        paths[name] = path
        write_json(out / 'inputs.json', records)
    return paths, records


def cgroup_snapshot():
    """Record cgroup v2 limits/events if visible; absence is explicit, not zero."""
    if sys.platform != 'linux':
        return {'available': False, 'reason': 'non-Linux host'}
    try:
        entry = next(line.split('::', 1)[1] for line in Path('/proc/self/cgroup').read_text().splitlines()
                     if line.startswith('0::'))
        roots = [Path('/sys/fs/cgroup') / entry.lstrip('/'), Path('/sys/fs/cgroup')]
        root = next(r for r in roots if (r / 'memory.events').is_file())
        data = {'available': True, 'path': str(root)}
        for filename in ['memory.events', 'memory.max', 'memory.current', 'memory.peak']:
            path = root / filename
            if path.is_file():
                content = path.read_text().strip()
                data[filename] = dict((k, int(v)) for k, v in (line.split() for line in content.splitlines())) if filename == 'memory.events' else content
        return data
    except (OSError, StopIteration, ValueError):
        return {'available': False, 'reason': 'cgroup v2 memory files not visible'}


def cgroup_oom_delta(before, after):
    if not before.get('available') or not after.get('available') or before.get('path') != after.get('path'):
        return None
    return max(0, after.get('memory.events', {}).get('oom_kill', 0)
               - before.get('memory.events', {}).get('oom_kill', 0))


def rss_bytes(pid):
    if sys.platform == 'linux':
        try:
            content = Path(f'/proc/{pid}/status').read_text()
        except FileNotFoundError:
            return None
        match = re.search(r'^VmRSS:\s+(\d+)\s+kB$', content, re.M)
        return int(match.group(1)) * 1024 if match else None
    command = subprocess.run(['ps', '-o', 'rss=', '-p', str(pid)], capture_output=True, text=True)
    return int(command.stdout.strip()) * 1024 if command.returncode == 0 and command.stdout.strip() else None


def diagnostic_checks(engine, stdout, stderr):
    checks = {}
    if engine == 'lean':
        checks['full_counts_and_verified_mode'] = bool(re.search(
            r'^con-leche: accepted 52173 declarations, 5 axioms justified by the solution .+ '
            r'\(216571 declarations accepted\) \(--verified\)$', stdout, re.M))
        names = re.findall(r'^con-leche: theorem (\S+) justified by the solution$', stdout, re.M)
        checks['all_five_targets_compared'] = len(names) == 5 and set(names) == set(TARGETS)
        checks['no_negative_diagnostics'] = not re.search(
            r'^con-leche: (?:invalid|not implemented yet|error):', stderr, re.M)
    else:
        checks['full_environment_count'] = bool(re.search(r'^Checked 222121 declarations with no errors$', stdout, re.M))
        names = re.findall(r'^theorem (\S+)\s*:', stdout, re.M)
        checks['all_five_targets_present'] = len(names) == 5 and set(names) == set(TARGETS)
        axioms = [name.rstrip('.') for name in re.findall(r'^axiom ([A-Za-z_][A-Za-z0-9_.]*)(?=[\s{])', stdout, re.M)]
        checks['exact_three_axioms_printed'] = len(axioms) == 3 and set(axioms) == set(AXIOMS)
        checks['no_skipped_axioms_or_printer_errors'] = not re.search(r'skipp?ed|skipping|pretty printer errors|unable to print', stdout + '\n' + stderr, re.I)
        checks['no_fatal_diagnostics'] = not re.search(r'^Error:|panicked at|assertion .*failed', stderr, re.M)
    return checks


def classify(engine, code, stdout, stderr, stopped_reason=None, oom_delta=None):
    checks = diagnostic_checks(engine, stdout, stderr)
    if stopped_reason == 'timeout':
        status = 'timed_out'
    elif stopped_reason == 'rss_limit':
        status = 'resource_exhausted'
    elif stopped_reason:
        status = 'execution_error'
    elif (oom_delta or 0) > 0 and code == -signal.SIGKILL:
        # cgroup counters may include other processes. Treat only this child's
        # matching kill signal as supporting evidence, never overwrite invalid.
        status = 'resource_exhausted'
    elif re.search(r'out of memory|memory allocation .*failed|cannot allocate memory', stderr, re.I):
        status = 'resource_exhausted'
    elif code == 0:
        status = 'accepted' if all(checks.values()) else 'diagnostic_mismatch'
    elif engine == 'lean' and code == 2:
        status = 'unsupported'
    elif engine == 'lean' and code == 1 and 'con-leche: invalid:' in stderr:
        status = 'rejected'
    elif engine == 'rust' and 'unpermitted axiom' in stderr:
        status = 'policy_rejected'
    else:
        # A Rust panic/101 or unexplained signal is NOT itself a mathematical verdict.
        status = 'execution_error'
    return {'status': status, 'matches_expected': status == 'accepted', 'diagnostic_checks': checks}


def run_checker(engine, command, cwd, out, policy, binaries, input_records):
    folder = out / engine
    folder.mkdir()
    started = time.monotonic()
    before = cgroup_snapshot()
    report = {'engine': engine, 'started_utc': utc_now(), 'command': command,
              'binary': binaries[engine], 'policy': policy,
              'consumed_inputs': [SOLUTION, CHALLENGE] if engine == 'lean' else [SOLUTION],
              'prepared_input_identities': input_records, 'cgroup_before': before,
              'stopped_reason': None, 'launch_error': None, 'exit_code': None}
    env = {**os.environ, 'LEAN_NUM_THREADS': '1', 'TMPDIR': str(cwd)}
    observed_peak = 0
    usage = None
    process = None
    with (folder / 'stdout.log').open('xb') as stdout, (folder / 'stderr.log').open('xb') as stderr, (folder / 'resources.jsonl').open('x') as samples:
        try:
            process = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                       stdout=stdout, stderr=stderr, start_new_session=True)
        except OSError as error:
            report['launch_error'] = str(error)
            report['stopped_reason'] = 'launch_error'
        else:
            last_notice = 0.0
            stop_at = None
            try:
                while True:
                    pid, status, child_usage = os.wait4(process.pid, os.WNOHANG)
                    if pid:
                        process.returncode = os.waitstatus_to_exitcode(status)
                        report['exit_code'] = process.returncode
                        usage = child_usage
                        break
                    elapsed = time.monotonic() - started
                    rss = rss_bytes(process.pid)
                    observed_peak = max(observed_peak, rss or 0)
                    samples.write(json.dumps({'utc': utc_now(), 'elapsed_seconds': round(elapsed, 3), 'rss_bytes': rss}) + '\n')
                    samples.flush()
                    if elapsed - last_notice >= 30:
                        print(f'{engine}: running {elapsed:.0f}s, RSS={rss}', flush=True)
                        last_notice = elapsed
                    reason = 'timeout' if elapsed >= TIMEOUT else ('rss_limit' if rss is not None and rss > policy['rss_stop_bytes'] else None)
                    if reason and report['stopped_reason'] is None:
                        report['stopped_reason'] = reason
                        stop_at = elapsed
                        try:
                            os.killpg(process.pid, signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                    if stop_at is not None and elapsed - stop_at >= 5:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        stop_at = float('inf')
                    time.sleep(1)
            except BaseException:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                raise
    after = cgroup_snapshot()
    stdout_path, stderr_path = folder / 'stdout.log', folder / 'stderr.log'
    stdout_text = stdout_path.read_text(errors='replace')
    stderr_text = stderr_path.read_text(errors='replace')
    report.update(ended_utc=utc_now(), elapsed_seconds=round(time.monotonic() - started, 3),
                  observed_peak_rss_bytes=observed_peak,
                  peak_rss_bytes=int(usage.ru_maxrss) * (1 if sys.platform == 'darwin' else 1024) if usage else None,
                  cpu_user_seconds=usage.ru_utime if usage else None,
                  cpu_system_seconds=usage.ru_stime if usage else None,
                  cgroup_after=after, cgroup_oom_kill_delta=cgroup_oom_delta(before, after),
                  stdout_path=f'{engine}/stdout.log', stderr_path=f'{engine}/stderr.log',
                  stdout_sha256=hash_file(stdout_path)['sha256'], stderr_sha256=hash_file(stderr_path)['sha256'])
    report.update(classify(engine, report['exit_code'], stdout_text, stderr_text,
                           report['stopped_reason'], report['cgroup_oom_kill_delta']))
    write_json(folder / 'result.json', report)
    print(f'{engine}: {report["status"]}, exit={report["exit_code"]}, {report["elapsed_seconds"]:.1f}s', flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nanoda', required=True, type=Path)
    parser.add_argument('--con-leche', required=True, type=Path)
    parser.add_argument('--work', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--repo', type=Path, default=REPO)
    parser.add_argument('--local-input-dir', type=Path, help='use existing full uncompressed inputs; rehash both before running')
    args = parser.parse_args()
    out, work, repo = args.out.resolve(), args.work.resolve(), args.repo.resolve()
    if out == work or out.is_relative_to(work) or work.is_relative_to(out):
        parser.error('--work and --out must be separate, non-nested directories')
    out.mkdir(parents=True, exist_ok=False)
    report = {'schema_version': 1, 'started_utc': utc_now(), 'completed': False,
              'all_accepted': False, 'all_expected': False, 'setup_error': None,
              'scope': 'complete published proof exports checked by frozen original reference checkers',
              'daocode_full_proof_checked': False, 'lean_proof_source_rebuilt': False,
              'platform': platform.platform(), 'python': platform.python_version(), 'results': []}
    write_json(out / 'results.json', report)
    try:
        work.mkdir(parents=True, exist_ok=False)
        publication, source, tool_lock = load_locks(repo)
        for relative in ['验器-原/upstream/lock.json', '证明正文/发布索引.json', '证明正文/来源锁.json']:
            shutil.copy2(repo / relative, out / Path(relative).name)
        binaries = {}
        paths = {'rust': args.nanoda.resolve(strict=True), 'lean': args.con_leche.resolve(strict=True)}
        for engine, path in paths.items():
            if not path.is_file() or not os.access(path, os.X_OK):
                raise ValueError('not an executable file: ' + str(path))
            binaries[engine] = {'path': str(path), **hash_file(path), 'source_commit': tool_lock[engine]['commit']}
        local_dir = args.local_input_dir.resolve(strict=True) if args.local_input_dir else None
        if local_dir and (local_dir.is_relative_to(out) or out.is_relative_to(local_dir)):
            raise ValueError('local input directory must not overlap evidence directory')
        inputs, identities = prepare_inputs(publication, work, out, local_dir)
        group = cgroup_snapshot()
        limit = RSS_LIMIT
        if group.get('available') and group.get('memory.max', 'max') != 'max':
            limit = min(limit, max(1, int(group['memory.max']) - 1024**3))
        policy = {'sequential': True, 'workers': 1, 'timeout_seconds_per_checker': TIMEOUT,
                  'rss_stop_bytes': limit, 'rss_limit_note': 'min(12 GiB, visible cgroup v2 max minus 1 GiB)',
                  'core_dump_limit': 0, 'permitted_axioms': AXIOMS,
                  'unsafe_permit_all_axioms': False, 'nat_extension': True, 'string_extension': True}
        config = {'export_file_path': str(inputs[SOLUTION]), 'use_stdin': False,
                  'permitted_axioms': AXIOMS, 'unpermitted_axiom_hard_error': True,
                  'unsafe_permit_all_axioms': False, 'num_threads': 1, 'stack_size_bytes': 33554432,
                  'nat_extension': True, 'string_extension': True, 'pp_declars': TARGETS,
                  'unknown_pp_declar_hard_error': True, 'pp_to_stdout': True,
                  'print_success_message': True, 'print_axioms': True}
        write_json(work / 'nanoda-config.json', config)
        shutil.copy2(work / 'nanoda-config.json', out / 'nanoda-config.json')
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        report.update(inputs=identities, binaries=binaries, policy=policy,
                      corpus_source_commit=publication['source_commit'])
        write_json(out / 'results.json', report)
        commands = {'lean': [str(paths['lean']), '--verified', '--jobs=1', '--progress=10s',
                             '--compare', str(inputs[CHALLENGE]), str(inputs[SOLUTION])],
                    'rust': [str(paths['rust']), str(work / 'nanoda-config.json')]}
        for engine in ('lean', 'rust'):
            try:
                result = run_checker(engine, commands[engine], work, out, policy, binaries, identities)
            except Exception as error:
                result = {'engine': engine, 'status': 'execution_error', 'exit_code': None,
                          'elapsed_seconds': None, 'matches_expected': False,
                          'orchestrator_error': str(error)}
            report['results'].append(result)
            write_json(out / 'results.json', report)
        # A checker must not have silently replaced its input while running.
        report['post_run_inputs'] = [{'file': name, **verify_file(path, next(
            row['uncompressed'] for row in publication['exports'] if row['name'] == name + '.zst'))}
            for name, path in inputs.items()]
        report['completed'] = True
        report['all_accepted'] = report['all_expected'] = len(report['results']) == 2 and all(r['matches_expected'] for r in report['results'])
        report['ended_utc'] = utc_now()
        write_json(out / 'results.json', report)
        return 0 if report['all_accepted'] else 1
    except KeyboardInterrupt:
        report['setup_error'] = 'interrupted; incomplete'
        write_json(out / 'results.json', report)
        return 130
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        report['setup_error'] = str(error)
        report['ended_utc'] = utc_now()
        write_json(out / 'results.json', report)
        print('Full-corpus setup/identity check failed: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())

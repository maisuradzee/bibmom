from __future__ import annotations
import argparse, csv, hashlib, json, os, platform, re, shutil, statistics, subprocess, tempfile, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'run82_openmp.c'
PATTERN = (1.0e16, 1.0, -1.0e16, 1.0)
EXPECTED_N = 33_554_432
EXPECTED_REPS = 5

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def input_sha256(n: int) -> str:
    import struct
    if sys.byteorder != 'little':
        raise RuntimeError('Run82 frozen input hash is defined for little-endian hosts only')
    block = struct.pack('<4d', *PATTERN) * 65536
    h = hashlib.sha256()
    remaining = n // 4
    per = 65536
    while remaining >= per:
        h.update(block)
        remaining -= per
    if remaining:
        h.update(struct.pack('<4d', *PATTERN) * remaining)
    return h.hexdigest()

def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None

def cgroup_snapshot() -> dict:
    out = {}
    for key, path in [('cpu_max','/sys/fs/cgroup/cpu.max'),('cpuset','/sys/fs/cgroup/cpuset.cpus.effective'),('memory_max','/sys/fs/cgroup/memory.max'),('cpu_stat','/sys/fs/cgroup/cpu.stat')]:
        value = read_text(path)
        if value is not None:
            out[key] = value
    return out

def parse_cpu_max(value: str | None):
    if not value:
        return None
    parts = value.split()
    if len(parts) != 2 or parts[1] == 'max':
        return None
    try:
        return int(parts[0]) / int(parts[1])
    except (ValueError, ZeroDivisionError):
        return None

def environment() -> dict:
    lscpu = subprocess.run(['lscpu'], capture_output=True, text=True, check=False).stdout
    def match(pattern):
        found = re.search(pattern, lscpu, re.M)
        return found.group(1).strip() if found else None
    cpu = cgroup_snapshot()
    return {
        'platform': platform.platform(),
        'machine': platform.machine(),
        'byteorder': sys.byteorder,
        'cpu_model': match(r'^Model name:\s*(.+)$'),
        'numa_nodes': int(match(r'^NUMA node\(s\):\s*(\d+)$')) if match(r'^NUMA node\(s\):\s*(\d+)$') else None,
        'visible_cpus': os.cpu_count(),
        'virtualization': 'KVM' if 'hypervisor' in Path('/proc/cpuinfo').read_text(errors='ignore').lower() else 'unknown',
        'cgroup': cpu,
        'cpu_quota_equivalents': parse_cpu_max(cpu.get('cpu_max')),
        'memory_limit_bytes': int(cpu['memory_max']) if cpu.get('memory_max','').isdigit() else None,
        'compiler': subprocess.run(['gcc','--version'], capture_output=True, text=True, check=False).stdout.splitlines()[0] if shutil.which('gcc') else None,
        'openmp': 'enabled via -fopenmp',
        'omp_environment': {key: os.environ.get(key) for key in ('OMP_DYNAMIC','OMP_PROC_BIND','OMP_PLACES')},
        'hardware_dram_counters': 'not available',
        'physical_host_replication': False,
    }

def compile_source(binary: Path, extra_flags: list[str] | None = None):
    compiler = shutil.which('gcc')
    if not compiler:
        raise RuntimeError('GCC is required')
    flags = extra_flags or ['-std=c11','-O3','-fopenmp','-march=native','-fno-fast-math','-ffp-contract=off','-Wall','-Wextra','-Werror']
    command = [compiler, *flags, str(SOURCE), '-lm', '-o', str(binary)]
    subprocess.run(command, check=True, capture_output=True, text=True)
    return command

def run_benchmark(n: int, repetitions: int, output_dir: Path, extra_flags: list[str] | None = None) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='noema005-run82-') as tmp:
        binary = Path(tmp) / 'run82'
        compile_command = compile_source(binary, extra_flags)
        os.environ.update({'OMP_DYNAMIC':'FALSE','OMP_PROC_BIND':'close','OMP_PLACES':'cores'})
        env = os.environ.copy()
        before = cgroup_snapshot()
        proc = subprocess.run([str(binary), str(n), str(repetitions)], check=True, capture_output=True, text=True, env=env)
        after = cgroup_snapshot()
        raw = proc.stdout
        raw_path = output_dir / 'run82-openmp-raw.csv'
        raw_path.write_text(raw, encoding='utf-8', newline='')
        rows = []
        for row in csv.DictReader(raw.splitlines()):
            rows.append({
                'algorithm': row['algorithm'],
                'requested_threads': int(row['requested_threads']),
                'actual_team': int(row['actual_team']),
                'phase': 'warmup' if int(row['rep']) == 0 else 'measured',
                'rep': int(row['rep']),
                'seconds': float(row['seconds']),
                'effective_scan_GBps': float(row['effective_GBps']),
                'result': float(row['result']),
                'maxrss_kib': int(row['maxrss_kib']),
            })
        measured = [row for row in rows if row['phase'] == 'measured']
        expected = 2 * (n // 4)
        cells = []
        for algorithm in ('naive','kahan','neumaier_serial','neumaier_tree'):
            for threads in (1,2,4):
                cell = [row for row in measured if row['algorithm'] == algorithm and row['requested_threads'] == threads]
                times = [row['seconds'] for row in cell]
                rates = [row['effective_scan_GBps'] for row in cell]
                results = [row['result'] for row in cell]
                cells.append({
                    'algorithm': algorithm,
                    'requested_threads': threads,
                    'actual_team_counts': sorted({row['actual_team'] for row in cell}),
                    'repetitions': len(cell),
                    'median_seconds': statistics.median(times),
                    'min_seconds': min(times),
                    'max_seconds': max(times),
                    'median_effective_scan_GBps': statistics.median(rates),
                    'results': results,
                    'exact_runs': sum(value == expected for value in results),
                    'maxrss_kib': max(row['maxrss_kib'] for row in cell),
                })
        raw_bytes = raw_path.read_bytes()
        source_bytes = SOURCE.read_bytes()
        envinfo = environment()
        before_throttle = re.search(r'nr_throttled (\d+)', before.get('cpu_stat',''))
        after_throttle = re.search(r'nr_throttled (\d+)', after.get('cpu_stat',''))
        before_usec = re.search(r'throttled_usec (\d+)', before.get('cpu_stat',''))
        after_usec = re.search(r'throttled_usec (\d+)', after.get('cpu_stat',''))
        report = {
            'schema_version': 1,
            'study_id': 'NOEMA-2026-005',
            'run_id': 'NOEMA-005-RUN82-MEMORY-SCAN',
            'date': '2026-11-29',
            'evidence_status': 'REPRODUCED_RESULT',
            'input': {
                'generator': 'deterministic repeating IEEE-754 binary64 pattern [1e16, 1, -1e16, 1]',
                'n_values': n,
                'bytes': n * 8,
                'pattern_values': list(PATTERN),
                'groups': n // 4,
                'exact_sum': expected,
                'sha256': input_sha256(n),
                'endianness': 'little',
            },
            'protocol': {
                'warmups_per_cell': 1,
                'measured_repetitions_per_cell': repetitions,
                'requested_threads': [1,2,4],
                'algorithms': ['naive','kahan','neumaier_serial','neumaier_tree'],
                'scheduling': 'contiguous static chunk per OpenMP worker',
                'compiler_command': [compile_command[0], *compile_command[1:compile_command.index(str(SOURCE))], 'scripts/noema005/run82_openmp.c', '-lm', '-o', '<temporary-binary>'],
                'command': ['<compiled-binary>', str(n), str(repetitions)],
                'environment_variables': {'OMP_DYNAMIC':'FALSE','OMP_PROC_BIND':'close','OMP_PLACES':'cores'},
            },
            'environment': envinfo,
            'cgroup_before': before,
            'cgroup_after': after,
            'cgroup_delta': {
                'nr_throttled': int(after_throttle.group(1)) - int(before_throttle.group(1)) if before_throttle and after_throttle else None,
                'throttled_usec': int(after_usec.group(1)) - int(before_usec.group(1)) if before_usec and after_usec else None,
            },
            'counts': {
                'rows_total': len(rows),
                'warmup_rows': sum(row['phase'] == 'warmup' for row in rows),
                'measured_rows': len(measured),
                'cells': len(cells),
            },
            'summary': {
                'expected_exact_result': expected,
                'cells': cells,
                'measured_exact_runs': sum(cell['exact_runs'] for cell in cells),
                'measured_runs': len(measured),
            },
            'raw_artifact': {'path': raw_path.name, 'sha256': sha256_bytes(raw_bytes), 'bytes': len(raw_bytes)},
            'source': {'path': 'scripts/noema005/run82_openmp.c', 'sha256': sha256_bytes(source_bytes)},
            'runner': {'path': 'scripts/noema005/run82.py', 'sha256': sha256_bytes(Path(__file__).read_bytes())},
            'limitations': [
                'One managed KVM x86-64 container only; this is not a physical-host or independent-host replication.',
                'The cgroup CPU quota is four CPU-equivalents; four workers do not establish scaling beyond the quota.',
                'effective_scan_GBps is input bytes divided by wall time, not a hardware DRAM-bandwidth counter.',
                'The synthetic cancellation pattern is not representative of every scientific workload.',
                'Only five measured repetitions per cell; timings are descriptive, without confidence intervals.',
                'No hardware DRAM/cache counters or controlled CPU-frequency measurements were available.',
            ],
        }
        manifest_path = output_dir / 'run82-openmp-manifest.json'
        manifest_path.write_text(json.dumps(report, ensure_ascii=False, separators=(',',':')) + '\n', encoding='utf-8')
        return {'report': report, 'manifest': report, 'stderr': proc.stderr}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=EXPECTED_N)
    parser.add_argument('--repetitions', type=int, default=EXPECTED_REPS)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    result = run_benchmark(args.n, args.repetitions, args.output_dir)
    print(json.dumps({'manifest': result['manifest'], 'summary': result['report']['summary'], 'environment': result['report']['environment'], 'stderr': result['stderr']}, ensure_ascii=False, indent=2))

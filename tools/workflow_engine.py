"""Công cụ toolkit 0.2.0; xem hướng dẫn sử dụng trong docs/."""
from __future__ import annotations
import hashlib
import difflib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
try:
    from .agent_exchange import cli_command, execute, prepare_prompt, safe_file, stop_tree
    from .common import reject_symlinks
    from .task_config import PROTECTED, allowed
    from .cli_defaults import load_defaults, resolve_argv
except ImportError:
    from agent_exchange import cli_command, execute, prepare_prompt, safe_file, stop_tree
    from common import reject_symlinks
    from task_config import PROTECTED, allowed
    from cli_defaults import load_defaults, resolve_argv

def snapshot(root: Path) -> dict[str, str]:
    """Lấy dấu vân tay tệp; không đọc nội dung bí mật."""
    state: dict[str, str] = {}
    for directory, dirs, names in os.walk(root, followlinks=False):
        parent = Path(directory)
        dirs[:] = [d for d in dirs if d not in {'.git', '.runs', '.agent-runs', '.workspace-rollout', '.venv', 'node_modules', '__pycache__', '.pytest_cache', '.ruff_cache', '.agents', '.audit'}]
        for d in dirs:
            reject_symlinks(parent / d)
        for name in names:
            path = parent / name
            reject_symlinks(path)
            relative = path.relative_to(root).as_posix()
            private = any((p.casefold() in PROTECTED for p in path.relative_to(root).parts)) or name.lower().startswith('.env') or name.lower() == 'auth.json' or (path.suffix.lower() in {'.key', '.pem', '.p12', '.pfx'})
            if private:
                stat = path.stat()
                state[relative] = f'private:{stat.st_size}:{stat.st_mtime_ns}'
            else:
                state[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return state

def changed(before: dict[str, str], after: dict[str, str]) -> list[str]:
    return sorted((k for k in before.keys() | after.keys() if before.get(k) != after.get(k)))

def review_decision(response: str) -> bool:
    """Kiểm reviewer trả JSON chấp thuận hợp lệ."""
    try:
        data = json.loads(response)
    except json.JSONDecodeError:
        return False
    return isinstance(data, dict) and data.get('decision') == 'approved' and (data.get('findings') == [])

def run_checks(root: Path, checks: list[list[str]], run: Path, timeout: int) -> bool:
    """Chạy argv đã được duyệt, không qua shell."""
    passed = True
    for index, original in enumerate(checks):
        argv = [sys.executable if original[0] == 'python' else original[0], *original[1:]]
        argv = resolve_argv(argv)
        with (run / f'check-{index}.stdout.log').open('w', encoding='utf-8') as out, (run / f'check-{index}.stderr.log').open('w', encoding='utf-8') as err:
            environment = os.environ.copy()
            environment['AGENT_WORKFLOW_ACTIVE'] = '1'
            environment['PYTHONIOENCODING'] = 'utf-8'
            proc = subprocess.Popen(argv, cwd=root, env=environment, stdout=out, stderr=err,
                                    stdin=subprocess.DEVNULL, shell=False)
            try:
                code = proc.wait(timeout=timeout)
            except KeyboardInterrupt:
                stop_tree(proc)
                raise
            except subprocess.TimeoutExpired:
                stop_tree(proc)
                code = -1
        (run / f'check-{index}.json').write_text(json.dumps({'argv': original, 'cwd': str(root), 'exit_code': code}), encoding='utf-8')
        passed = passed and code == 0
    return passed

def agent_turn(root: Path, task: dict[str, Any], run: Path, phase: str, contexts: list[str], round_number: int) -> tuple[bool, Path]:
    agent = 'antigravity' if phase == 'implement' else 'codex'
    turn = run / f'{round_number}-{phase}'
    command = cli_command(agent, phase, root, turn, task['timeout'])
    prompt = prepare_prompt(root, task['task'], contexts, phase, task.get('profile'))
    prompt += '\nPhạm vi được sửa: ' + json.dumps(task['write_paths'], ensure_ascii=False)
    prompt += '\nLệnh kiểm tra được duyệt: ' + json.dumps(task['checks'], ensure_ascii=False)
    prompt += '\nThư mục chạy checks: ' + task.get('check_cwd', '.') + '; bộ điều phối tự chạy, agent không chạy lệnh.'
    if phase == 'review':
        prompt += '\nChỉ trả JSON {"decision":"approved","findings":[]} nếu đạt; nếu còn lỗi, decision="changes_requested", findings là danh sách lỗi. Đánh giá code và bằng chứng đính kèm; không tự chạy lệnh.'
    result = execute(root, command, prompt, agent, turn, task['timeout'])
    response = turn / 'response.md'
    return (bool(result['ok']), response)

def run_workflow(root: Path, task: dict[str, Any], run: Path) -> dict[str, Any]:
    """Điều phối có giới hạn vòng và các cổng kiểm tra."""
    run.mkdir(parents=True, exist_ok=False)
    result: dict[str, Any] = {'task_id': task['id'], 'state': 'PLANNING', 'verified': False,
                              'rounds': 0, 'models': load_defaults()}
    baseline = snapshot(root)
    original_text = {}
    for name in baseline:
        if allowed(name, task['write_paths']):
            path = safe_file(root, name)
            original_text[name] = path.read_text(encoding='utf-8', errors='replace')
    contexts: list[str] = []

    def persist() -> None:
        (run / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    persist()
    try:
        ok, plan = agent_turn(root, task, run, 'plan', contexts, 0)
        if not ok:
            result['state'] = 'BLOCKED'
            return result
        if changed(baseline, snapshot(root)):
            result['state'] = 'SCOPE_VIOLATION'
            return result
        contexts = [plan.relative_to(root).as_posix()]
        for round_number in range(1, task['max_rounds'] + 1):
            result.update(state='IMPLEMENTING', rounds=round_number)
            persist()
            ok, response = agent_turn(root, task, run, 'implement', contexts, round_number)
            changes = changed(baseline, snapshot(root))
            result['changed_files'] = changes
            if any((not allowed(p, task['write_paths']) for p in changes)):
                result['state'] = 'SCOPE_VIOLATION'
                break
            if not ok:
                result['state'] = 'BLOCKED'
                break
            result['state'] = 'VERIFYING'
            persist()
            check_dir = run / f'{round_number}-checks'
            check_dir.mkdir()
            passed = run_checks(root / task.get('check_cwd', '.'), task['checks'], check_dir, task['timeout'])
            if any((not allowed(p, task['write_paths']) for p in changed(baseline, snapshot(root)))):
                result['state'] = 'SCOPE_VIOLATION'
                break
            if not passed:
                result['state'] = 'CHECKS_FAILED'
                break
            evidence = run / f'{round_number}-evidence.md'
            differences = []
            for name in changes:
                current = (root / name).read_text(encoding='utf-8', errors='replace') if (root / name).is_file() else ''
                differences.extend(difflib.unified_diff(original_text.get(name, '').splitlines(keepends=True), current.splitlines(keepends=True), fromfile='before/' + name, tofile='after/' + name))
            evidence.write_text('Các lệnh kiểm tra khai báo đều trả exit 0.\n' + json.dumps(task['checks'], ensure_ascii=False) + '\n' + ''.join(differences), encoding='utf-8')
            contents = [safe_file(root, p) for p in changes if (root / p).is_file()]
            if not contents:
                result['state'] = 'NO_ARTIFACT'
                break
            review_context = [evidence.relative_to(root).as_posix(), *[p.relative_to(root).as_posix() for p in contents]]
            result['state'] = 'REVIEWING'
            persist()
            review_before = snapshot(root)
            ok, review = agent_turn(root, task, run, 'review', review_context, round_number)
            if changed(review_before, snapshot(root)):
                result['state'] = 'SCOPE_VIOLATION'
                break
            if ok and review_decision(review.read_text(encoding='utf-8')):
                result.update(state='DONE', verified=True)
                break
            result['state'] = 'NEEDS_REVIEW'
            if not ok:
                break
            contexts = [plan.relative_to(root).as_posix(), review.relative_to(root).as_posix(), response.relative_to(root).as_posix()]
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        result.update(state='BLOCKED', error=str(exc))
    finally:
        persist()
    return result

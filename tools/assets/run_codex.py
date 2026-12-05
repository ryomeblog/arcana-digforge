"""_work/jobs.json の画像生成ジョブを codex で並列実行する。

- 出力: _work/raw/<name>.png（既にあるものはスキップ＝再開可能）
- ref 付きジョブは参照画像が出来てから、その画像を -i で添付して実行（同一キャラの別ポーズ）
- 失敗は最大2回リトライ。進捗は _work/progress.log

実行: python tools/assets/run_codex.py [--parallel 8] [--only <prefix>]
"""
from __future__ import annotations

import argparse
import json
import re
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "_work"
RAW = WORK / "raw"
LOGS = WORK / "logs"
STYLE = (Path(__file__).parent / "style.md").read_text(encoding="utf-8")
FIRST_JOBS = (
    "ui_check_badge", "ui_frame_selected", "icon_P01", "icon_O01", "nav_mole",
    "nav_mine", "nav_team", "nav_stage", "nav_settings", "ui_frame_window", "ui_slot_frame",
    "fx_dig_dust_f1", "fx_spawn_f1", "golem_G01_cast_f1", "golem_G01_hit_f1",
)
lock = threading.RLock()  # log() は lock 保持中にも呼ばれるため再入可能に


def log(msg: str) -> None:
    line = time.strftime("%H:%M:%S ") + msg
    with lock:
        print(line, flush=True)
        with (WORK / "progress.log").open("a", encoding="utf-8") as f:
            f.write(line + "\n")


def valid_png(path: Path) -> bool:
    try:
        with Image.open(path) as im:
            if im.format != "PNG":
                return False
            im.load()
            return True
    except (OSError, ValueError):
        return False


def find_codex() -> str | None:
    if os.name != "nt":
        return shutil.which("codex")
    executable = shutil.which("codex.exe")
    if executable:
        return executable
    shim = shutil.which("codex.cmd")
    if not shim:
        return None
    arch = "arm64" if platform.machine().lower() == "arm64" else "x64"
    package = Path(shim).parent / f"node_modules/@openai/codex/node_modules/@openai/codex-win32-{arch}/vendor"
    native = next(package.glob("*/bin/codex.exe"), None)
    return str(native) if native else shim


_resume_at = 0.0  # codex の利用上限中は、この時刻（epoch 秒）まで全ワーカーが待つ


def _limit_wait(log_path: Path) -> float:
    """ログに利用上限のメッセージがあれば、解除時刻までの待ち秒数を返す（なければ 0）。"""
    import datetime
    text = log_path.read_text(encoding="utf-8", errors="replace")[-4000:]
    m = re.findall(r'resets_in_seconds\W*(\d+)', text)  # 画像生成側の上限（HTTP 429）
    if m:
        return float(int(m[-1]) + 60)
    if "usage limit" not in text:
        return 0.0
    # 週単位の上限は日付つき（例 "try again at Dec 10th, 2026 10:36 PM"）
    md = re.findall(r"try again at ([A-Z][a-z]{2}) (\d{1,2})(?:st|nd|rd|th)?, (\d{4}) (\d{1,2}):(\d{2})\s*(AM|PM)", text)
    if md:
        mon, day, year, hh, mm, ap = md[-1]
        months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
        h = int(hh) % 12 + (12 if ap == "PM" else 0)
        t = datetime.datetime(int(year), months.index(mon) + 1, int(day), h, int(mm))
        return max(60.0, (t - datetime.datetime.now()).total_seconds() + 60)
    m = re.findall(r"try again at (\d{1,2}):(\d{2})\s*(AM|PM)", text)
    now = datetime.datetime.now()
    if not m:
        return 1800.0
    h, mi, ap = m[-1]
    h = int(h) % 12 + (12 if ap == "PM" else 0)
    t = now.replace(hour=h, minute=int(mi), second=0, microsecond=0)
    if t <= now:
        t += datetime.timedelta(days=1)
    return (t - now).total_seconds() + 120


def _wait_if_limited() -> None:
    while time.time() < _resume_at:
        time.sleep(min(300, _resume_at - time.time() + 1))


def run(job: dict, codex: str) -> bool:
    global _resume_at
    out = RAW / f"{job['name']}.png"
    if valid_png(out):
        return True
    if job["ref"]:
        ref = RAW / f"{job['ref']}.png"
        for _ in range(240):  # 参照画像の完成待ち（最大60分）
            if valid_png(ref):
                break
            time.sleep(15)
        else:
            log(f"SKIP {job['name']} (ref missing)")
            return False
    prompt = f"{STYLE}\n\nIMAGE TO MAKE: {job['prompt']}\nSave the final PNG to ./{job['name']}.png (in the current directory)."
    cmd = [codex, "exec", "--skip-git-repo-check", "-s", "workspace-write"]
    if job["ref"]:
        cmd += ["-i", str(RAW / f"{job['ref']}.png")]
    cmd += ["-"]
    attempt = 0
    while attempt < 3:
        _wait_if_limited()
        with (LOGS / f"{job['name']}.log").open("ab") as output:
            output.write(f"\n--- attempt {attempt + 1} ---\n".encode("utf-8"))
            output.flush()
            try:
                subprocess.run(cmd, input=prompt.encode("utf-8"), cwd=RAW, stdout=output,
                               stderr=subprocess.STDOUT, timeout=900)
            except (OSError, subprocess.TimeoutExpired) as exc:
                output.write(f"\n{exc}\n".encode("utf-8"))
        if valid_png(out):
            log(f"ok   {job['name']}")
            return True
        wait = _limit_wait(LOGS / f"{job['name']}.log")
        if wait > 0:
            with lock:
                if time.time() + wait > _resume_at:
                    _resume_at = time.time() + wait
                    log(f"codex の利用上限：{int(wait // 60)} 分待って再開します")
            text = (LOGS / f"{job['name']}.log").read_text(encoding="utf-8", errors="replace")
            (WORK / "limit_last.txt").write_text(text[-3000:], encoding="utf-8")  # 原因の確認用に最後の上限メッセージを残す
            (LOGS / f"{job['name']}.log").write_text("", encoding="utf-8")  # 上限メッセージを消して判定をやり直せるように
            continue  # 上限による失敗は試行回数に数えない
        attempt += 1
        log(f"retry{attempt} {job['name']}")
    log(f"FAIL {job['name']}")
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--only", default="")
    ap.add_argument("--base-only", action="store_true", help="参照なし（基準画像）のジョブだけ実行")
    ap.add_argument("--codex", help="Codex CLI の実行ファイルのパス")
    ap.add_argument("--skip", action="append", default=[], help="ジョブ名がこの正規表現に一致するものを除外（複数可）")
    a = ap.parse_args()
    codex = a.codex or find_codex()
    if not codex:
        ap.error("Codex CLI が見つかりません。--codex で実行ファイルを指定してください。")
    codex = str(Path(codex).resolve())
    if a.parallel < 1:
        ap.error("--parallel は1以上を指定してください。")
    if not Path(codex).is_file():
        ap.error(f"Codex CLI が見つかりません: {codex}")
    RAW.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    jobs = [j for j in json.loads((WORK / "jobs.json").read_text(encoding="utf-8")) if j["name"].startswith(a.only) and not (a.base_only and j["ref"]) and not any(re.search(p, j["name"]) for p in a.skip)]
    # 参照なし（基準画像）を先に投入し、派生はその後ろに並べる
    priority = {name: index for index, name in enumerate(FIRST_JOBS)}
    jobs.sort(key=lambda j: (j["ref"] is not None, priority.get(j["name"], len(priority))))
    todo = [j for j in jobs if not valid_png(RAW / f"{j['name']}.png")]
    log(f"start: {len(todo)} / {len(jobs)} jobs, parallel {a.parallel}")
    with ThreadPoolExecutor(a.parallel) as ex:
        results = list(ex.map(lambda job: run(job, codex), todo))
    log(f"done: ok {sum(results)} / fail {len(results) - sum(results)}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

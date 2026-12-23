#!/usr/bin/env python3
"""
collect_prompts.py

Read-only collector that extracts ONLY user-authored prompts from local
Antigravity and Codex conversation histories, filters out all subagents and
IDE wrapper boilerplate, and archives them by project and conversation.

Requires Python 3.14+ (uses stdlib `sqlite3` and `compression.zstd`).
"""

from __future__ import annotations

import argparse
import collections
import compression.zstd as zstd
import datetime as dt
import json
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

LOCAL_TZ = dt.timezone(dt.timedelta(hours=8))  # Asia/Shanghai (+08:00)

INVALID_FILENAME_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')
WHITESPACE_RE = re.compile(r"\s+")
USER_REQUEST_RE = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.DOTALL)
METADATA_STRIP_RE = re.compile(
    r"<(?:ADDITIONAL_METADATA|SYSTEM_MESSAGE|USER_SETTINGS_CHANGE)>.*?</(?:ADDITIONAL_METADATA|SYSTEM_MESSAGE|USER_SETTINGS_CHANGE)>",
    re.DOTALL,
)


def safe_filename(text: str, max_len: int = 48, fallback: str = "untitled") -> str:
    cleaned = INVALID_FILENAME_RE.sub("_", text or "").strip(" ._")
    cleaned = WHITESPACE_RE.sub("_", cleaned)
    if not cleaned:
        return fallback
    return cleaned[:max_len].rstrip(" ._") or fallback


def normalize_win_path(raw: str | None) -> str:
    if not raw:
        return ""
    p = raw.strip()
    if p.startswith("\\\\?\\"):
        p = p[4:]
    if p.startswith("file:///"):
        parsed = urlparse(p)
        p = unquote(parsed.path)
        if re.match(r"^/[A-Za-z]:", p):
            p = p[1:]
    p = p.replace("/", "\\").rstrip("\\")
    return p


def path_key(p: str) -> str:
    return normalize_win_path(p).lower()


def ts_ms_to_iso(ts_ms: int | float | None) -> str:
    if not ts_ms:
        return ""
    try:
        sec = float(ts_ms) / 1000.0 if float(ts_ms) > 1e11 else float(ts_ms)
        return dt.datetime.fromtimestamp(sec, tz=LOCAL_TZ).isoformat(timespec="seconds")
    except Exception:
        return ""


def iso_to_local_iso(iso_str: str | None) -> str:
    if not iso_str:
        return ""
    try:
        s = iso_str.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        d = dt.datetime.fromisoformat(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return d.astimezone(LOCAL_TZ).isoformat(timespec="seconds")
    except Exception:
        return iso_str or ""


def iso_to_epoch(iso_str: str) -> float:
    if not iso_str:
        return 0.0
    try:
        s = iso_str.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return dt.datetime.fromisoformat(s).timestamp()
    except Exception:
        return 0.0


def date_prefix(iso_str: str) -> str:
    if len(iso_str) >= 10 and iso_str[4:5] == "-" and iso_str[7:8] == "-":
        return iso_str[:10]
    return "unknown-date"


# ---------------------------------------------------------------------------
# Codex extraction
# ---------------------------------------------------------------------------

def parse_codex_user_text(raw_text: str) -> tuple[str, dict[str, Any]]:
    """
    Separate Codex's IDE/file wrapper sections from what the user actually typed.
    Returns (clean_user_prompt, context_meta).
    """
    meta: dict[str, Any] = {
        "has_ide_context": False,
        "has_mentioned_files": False,
        "has_pasted_files": False,
        "mentioned_files": [],
    }
    if not raw_text:
        return "", meta

    text = raw_text.replace("\r\n", "\n")

    if "# Context from my IDE setup:" in text:
        meta["has_ide_context"] = True
    if "# Files mentioned by the user:" in text:
        meta["has_mentioned_files"] = True
    if "# Files pasted by the user:" in text:
        meta["has_pasted_files"] = True

    # Extract file names from mentioned/pasted headers if present
    for m in re.finditer(r"^##\s+(?:Active file:\s*)?(.+?)\s*$", text, re.MULTILINE):
        header = m.group(1).strip()
        if header.lower() in ("open tabs:", "my request:", "my request for codex:"):
            continue
        if meta["has_mentioned_files"] or meta["has_pasted_files"] or meta["has_ide_context"]:
            if header not in meta["mentioned_files"] and len(meta["mentioned_files"]) < 20:
                meta["mentioned_files"].append(header[:120])

    # Split on explicit user request marker when wrapper headers exist
    marker_patterns = [
        r"\n##\s+My request for Codex:\s*\n",
        r"\n##\s+My request:\s*\n",
        r"^##\s+My request for Codex:\s*\n",
        r"^##\s+My request:\s*\n",
    ]
    clean = text
    for pat in marker_patterns:
        matches = list(re.finditer(pat, text))
        if matches:
            clean = text[matches[-1].end():]
            break

    return clean.strip(), meta


def scan_codex_rollout_meta(sessions_dir: Path, target_ids: set[str]) -> dict[str, dict[str, Any]]:
    """Read session_meta (line 1) from rollout .jsonl / .zst files for given thread IDs."""
    result: dict[str, dict[str, Any]] = {}
    if not target_ids or not sessions_dir.exists():
        return result

    for root, _, files in os.walk(sessions_dir):
        for fn in files:
            matched_id = None
            for tid in target_ids:
                if tid in fn:
                    matched_id = tid
                    break
            if not matched_id:
                continue
            fp = Path(root) / fn
            try:
                if fn.endswith(".zst"):
                    raw_bytes = zstd.decompress(fp.read_bytes())
                    first_line = raw_bytes.decode("utf-8", errors="replace").split("\n", 1)[0]
                else:
                    with fp.open("r", encoding="utf-8", errors="replace") as f:
                        first_line = f.readline()
                obj = json.loads(first_line)
                if obj.get("type") == "session_meta" and isinstance(obj.get("payload"), dict):
                    result[matched_id] = obj["payload"]
            except Exception:
                continue
    return result


def is_codex_subagent_source(source_val: Any) -> bool:
    if source_val is None:
        return False
    if isinstance(source_val, dict):
        return "subagent" in source_val
    if isinstance(source_val, str):
        s = source_val.strip()
        if s.startswith("{") and "subagent" in s:
            return True
    return False


def collect_codex(user_home: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    codex_dir = user_home / ".codex"
    state_db = codex_dir / "state_5.sqlite"
    hist_db = codex_dir / "thread_history_1.sqlite"
    stats = {
        "codex_threads_total": 0,
        "codex_threads_kept": 0,
        "codex_subagents_skipped": 0,
        "codex_prompts_kept": 0,
    }
    if not state_db.exists() or not hist_db.exists():
        return [], [], stats

    s_con = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True)
    h_con = sqlite3.connect(f"file:{hist_db}?mode=ro", uri=True)

    # Project name & root path maps
    project_name_by_id: dict[str, str] = {}
    for pid, name in s_con.execute("SELECT id, name FROM projects").fetchall():
        if pid and name:
            project_name_by_id[pid] = name.strip()

    project_name_by_root: dict[str, str] = {}
    for pid, root_path in s_con.execute("SELECT project_id, path FROM project_roots").fetchall():
        if pid in project_name_by_id and root_path:
            project_name_by_root[path_key(root_path)] = project_name_by_id[pid]

    spawned_children = {
        r[0] for r in s_con.execute("SELECT child_thread_id FROM thread_spawn_edges").fetchall()
    }

    state_threads: dict[str, dict[str, Any]] = {}
    for row in s_con.execute(
        """
        SELECT id, source, project_id, cwd, title, created_at, updated_at,
               model, reasoning_effort, tokens_used, archived, agent_role, agent_nickname
        FROM threads
        """
    ).fetchall():
        tid = row[0]
        state_threads[tid] = {
            "id": tid,
            "source": row[1],
            "project_id": row[2],
            "cwd": normalize_win_path(row[3]),
            "title": (row[4] or "").strip(),
            "created_at": ts_ms_to_iso(row[5]),
            "updated_at": ts_ms_to_iso(row[6]),
            "model": row[7] or "",
            "reasoning_effort": row[8] or "",
            "tokens_used": row[9] or 0,
            "archived": bool(row[10]),
            "agent_role": row[11],
            "agent_nickname": row[12],
        }

    # All threads with at least one userMessage in thread_history_1
    hist_user_threads = {
        r[0]
        for r in h_con.execute(
            "SELECT DISTINCT thread_id FROM thread_items WHERE item_type = 'userMessage'"
        ).fetchall()
    }

    extra_ids = hist_user_threads - set(state_threads.keys())
    extra_meta = scan_codex_rollout_meta(codex_dir / "sessions", extra_ids)

    # Load turn stats from thread_turns & thread_items for outcome signals
    turn_stats: dict[tuple[str, str], dict[str, Any]] = {}
    for tid, turn_id, status, dur_ms in h_con.execute(
        "SELECT thread_id, turn_id, status, duration_ms FROM thread_turns"
    ).fetchall():
        turn_stats[(tid, turn_id)] = {
            "turn_status": status or "",
            "turn_duration_ms": dur_ms,
            "command_count": 0,
            "file_change_count": 0,
            "mcp_tool_count": 0,
            "web_search_count": 0,
        }

    for tid, turn_id, itype, cnt in h_con.execute(
        """
        SELECT thread_id, turn_id, item_type, COUNT(*)
        FROM thread_items
        WHERE item_type IN ('commandExecution', 'fileChange', 'mcpToolCall', 'webSearch')
        GROUP BY thread_id, turn_id, item_type
        """
    ).fetchall():
        st = turn_stats.get((tid, turn_id))
        if not st:
            continue
        if itype == "commandExecution":
            st["command_count"] = cnt
        elif itype == "fileChange":
            st["file_change_count"] = cnt
        elif itype == "mcpToolCall":
            st["mcp_tool_count"] = cnt
        elif itype == "webSearch":
            st["web_search_count"] = cnt

    # Determine kept user threads
    all_candidate_ids = set(state_threads.keys()) | hist_user_threads
    stats["codex_threads_total"] = len(all_candidate_ids)

    kept_threads: dict[str, dict[str, Any]] = {}
    for tid in sorted(all_candidate_ids):
        if tid in spawned_children:
            stats["codex_subagents_skipped"] += 1
            continue

        if tid in state_threads:
            info = state_threads[tid]
            if is_codex_subagent_source(info["source"]) or info["agent_role"] or info["agent_nickname"]:
                stats["codex_subagents_skipped"] += 1
                continue
            kept_threads[tid] = info
        else:
            meta = extra_meta.get(tid)
            if not meta:
                stats["codex_subagents_skipped"] += 1
                continue
            if is_codex_subagent_source(meta.get("source")) or meta.get("parent_thread_id"):
                stats["codex_subagents_skipped"] += 1
                continue
            kept_threads[tid] = {
                "id": tid,
                "source": str(meta.get("source") or "vscode"),
                "project_id": "",
                "cwd": normalize_win_path(meta.get("cwd")),
                "title": "",
                "created_at": iso_to_local_iso(meta.get("timestamp")),
                "updated_at": "",
                "model": "",
                "reasoning_effort": "",
                "tokens_used": 0,
                "archived": True,
                "agent_role": None,
                "agent_nickname": None,
            }

    def resolve_codex_project(info: dict[str, Any]) -> str:
        pid = info.get("project_id") or ""
        if pid and pid in project_name_by_id:
            return project_name_by_id[pid]
        cwd = info.get("cwd") or ""
        ck = path_key(cwd)
        if ck in project_name_by_root:
            return project_name_by_root[ck]
        # Prefix match on project_roots (longest match first)
        best_len = 0
        best_name = ""
        for rk, rname in project_name_by_root.items():
            if ck.startswith(rk + "\\") and len(rk) > best_len:
                best_len = len(rk)
                best_name = rname
        if best_name:
            return best_name
        if cwd:
            return Path(cwd).name or "未分类项目"
        return "未分类项目"

    conversations: list[dict[str, Any]] = []
    prompts: list[dict[str, Any]] = []

    for tid, info in kept_threads.items():
        rows = h_con.execute(
            """
            SELECT turn_id, item_id, rollout_ordinal, created_at_ms, item_json
            FROM thread_items
            WHERE thread_id = ? AND item_type = 'userMessage'
            ORDER BY rollout_ordinal ASC, created_at_ms ASC
            """,
            (tid,),
        ).fetchall()

        if not rows:
            continue

        proj_name = resolve_codex_project(info)
        conv_prompts: list[dict[str, Any]] = []
        prev_epoch: float | None = None

        for turn_id, item_id, ordinal, created_ms, item_json in rows:
            try:
                obj = json.loads(item_json)
            except Exception:
                continue

            text_parts: list[str] = []
            image_count = 0
            for c in obj.get("content", []):
                if not isinstance(c, dict):
                    continue
                ctype = c.get("type")
                if ctype in ("text", "input_text"):
                    t = c.get("text", "")
                    if t:
                        text_parts.append(t)
                elif ctype in ("localImage", "image", "input_image"):
                    image_count += 1

            raw_text = "\n".join(text_parts)
            clean_text, ctx_meta = parse_codex_user_text(raw_text)
            if not clean_text and image_count == 0:
                continue
            if not clean_text and image_count > 0:
                clean_text = f"[仅发送图片 x{image_count}]"

            ts_iso = ts_ms_to_iso(created_ms)
            cur_epoch = iso_to_epoch(ts_iso)
            delta_sec = (
                round(cur_epoch - prev_epoch, 1)
                if (prev_epoch is not None and cur_epoch > 0 and prev_epoch > 0)
                else None
            )
            if cur_epoch > 0:
                prev_epoch = cur_epoch

            tstat = turn_stats.get((tid, turn_id), {})
            rec = {
                "source": "codex",
                "project_name": proj_name,
                "workspace_path": info["cwd"],
                "conversation_id": tid,
                "conversation_title": info["title"],
                "turn_index": len(conv_prompts) + 1,
                "timestamp": ts_iso,
                "prompt_text": clean_text,
                "char_count": len(clean_text),
                "has_images": image_count > 0,
                "image_count": image_count,
                "has_ide_context": ctx_meta["has_ide_context"],
                "has_mentioned_files": ctx_meta["has_mentioned_files"],
                "has_pasted_files": ctx_meta["has_pasted_files"],
                "mentioned_files": ctx_meta["mentioned_files"],
                "time_since_prev_prompt_sec": delta_sec,
                "model": info["model"],
                "turn_status": tstat.get("turn_status", ""),
                "turn_duration_ms": tstat.get("turn_duration_ms"),
                "assistant_command_count": tstat.get("command_count", 0),
                "assistant_file_change_count": tstat.get("file_change_count", 0),
                "assistant_mcp_tool_count": tstat.get("mcp_tool_count", 0),
                "assistant_web_search_count": tstat.get("web_search_count", 0),
            }
            conv_prompts.append(rec)

        if not conv_prompts:
            continue

        # Clean up conversation title if missing or polluted by wrapper header
        title = info["title"]
        if not title or title.startswith("# Files ") or title.startswith("# Context from my IDE"):
            first_line = conv_prompts[0]["prompt_text"].splitlines()[0].strip()
            title = first_line[:60] + ("..." if len(first_line) > 60 else "")
        for p in conv_prompts:
            p["conversation_title"] = title

        created_at = info["created_at"] or conv_prompts[0]["timestamp"]
        updated_at = info["updated_at"] or conv_prompts[-1]["timestamp"]

        conversations.append(
            {
                "source": "codex",
                "project_name": proj_name,
                "workspace_path": info["cwd"],
                "conversation_id": tid,
                "title": title,
                "created_at": created_at,
                "updated_at": updated_at,
                "prompt_count": len(conv_prompts),
                "total_user_chars": sum(p["char_count"] for p in conv_prompts),
                "model": info["model"],
                "tokens_used": info["tokens_used"],
                "archived": info["archived"],
            }
        )
        prompts.extend(conv_prompts)
        stats["codex_threads_kept"] += 1
        stats["codex_prompts_kept"] += len(conv_prompts)

    s_con.close()
    h_con.close()
    return conversations, prompts, stats


# ---------------------------------------------------------------------------
# Antigravity extraction
# ---------------------------------------------------------------------------

def parse_antigravity_user_text(raw_content: str) -> tuple[str, dict[str, Any]]:
    meta: dict[str, Any] = {
        "had_user_request_tag": False,
        "has_at_quote": False,
    }
    if not raw_content:
        return "", meta

    text = raw_content.replace("\r\n", "\n")
    m = USER_REQUEST_RE.search(text)
    if m:
        meta["had_user_request_tag"] = True
        clean = m.group(1).strip()
    else:
        clean = METADATA_STRIP_RE.sub("", text).strip()

    if "@[Quote]" in clean or "@[" in clean:
        meta["has_at_quote"] = True
    return clean, meta


def load_full_steps(full_path: Path, needed_steps: set[int]) -> dict[int, str]:
    """Read specific step_index contents from transcript_full.jsonl for truncated steps."""
    recovered: dict[int, str] = {}
    if not needed_steps or not full_path.exists():
        return recovered
    with full_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            si = obj.get("step_index")
            if si in needed_steps and obj.get("type") == "USER_INPUT":
                content = obj.get("content")
                if isinstance(content, str):
                    recovered[si] = content
                if len(recovered) == len(needed_steps):
                    break
    return recovered


def collect_antigravity(user_home: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    ag_dir = user_home / ".gemini" / "antigravity"
    brain_dir = ag_dir / "brain"
    summary_db = ag_dir / "conversation_summaries.db"
    stats = {
        "ag_dirs_total": 0,
        "ag_convs_kept": 0,
        "ag_subagents_skipped": 0,
        "ag_prompts_kept": 0,
        "ag_truncated_recovered": 0,
    }
    if not brain_dir.exists():
        return [], [], stats

    summaries: dict[str, dict[str, Any]] = {}
    fts_project_by_conv: dict[str, str] = {}
    if summary_db.exists():
        con = sqlite3.connect(f"file:{summary_db}?mode=ro", uri=True)
        for row in con.execute(
            """
            SELECT conversation_id, title, workspace_uris, project_id,
                   parent_conversation_id, nesting_depth, agent_name,
                   last_modified_time, last_user_input_time
            FROM conversation_summaries
            """
        ).fetchall():
            cid = row[0]
            ws_list: list[str] = []
            if row[2]:
                try:
                    parsed = json.loads(row[2])
                    if isinstance(parsed, list):
                        ws_list = [normalize_win_path(x) for x in parsed if x]
                except Exception:
                    ws_list = [normalize_win_path(row[2])]
            summaries[cid] = {
                "title": (row[1] or "").strip(),
                "workspace_path": ws_list[0] if ws_list else "",
                "all_workspaces": ws_list,
                "project_id": row[3] or "",
                "parent_conversation_id": row[4] or "",
                "nesting_depth": row[5] or 0,
                "agent_name": row[6] or "",
                "last_modified_time": ts_ms_to_iso(row[7]),
                "last_user_input_time": ts_ms_to_iso(row[8]),
            }
        for cid, proj in con.execute(
            "SELECT DISTINCT conversation_id, project FROM conversations_fts WHERE project IS NOT NULL AND project != ''"
        ).fetchall():
            if cid and proj:
                fts_project_by_conv[cid] = proj.strip()
        con.close()

    def resolve_ag_project(cid: str, sm: dict[str, Any] | None) -> tuple[str, str]:
        ws = (sm or {}).get("workspace_path", "")
        proj = fts_project_by_conv.get(cid, "")
        if not proj and ws:
            proj = Path(ws).name
        if not proj:
            proj = "未分类项目"
        return proj, ws

    conversations: list[dict[str, Any]] = []
    prompts: list[dict[str, Any]] = []

    for entry in sorted(brain_dir.iterdir()):
        if not entry.is_dir():
            continue
        t_path = entry / ".system_generated" / "logs" / "transcript.jsonl"
        if not t_path.exists():
            continue
        stats["ag_dirs_total"] += 1
        cid = entry.name
        sm = summaries.get(cid)

        # Strictly skip subagents
        if sm and (sm["parent_conversation_id"] or sm["nesting_depth"] > 0 or sm["agent_name"]):
            stats["ag_subagents_skipped"] += 1
            continue

        # Parse transcript.jsonl in one pass
        events: list[dict[str, Any]] = []
        truncated_steps: set[int] = set()
        with t_path.open("r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                events.append(obj)
                if (
                    obj.get("type") == "USER_INPUT"
                    and obj.get("source") == "USER_EXPLICIT"
                    and "content" in (obj.get("truncated_fields") or [])
                ):
                    if isinstance(obj.get("step_index"), int):
                        truncated_steps.add(obj["step_index"])

        full_steps = load_full_steps(
            entry / ".system_generated" / "logs" / "transcript_full.jsonl",
            truncated_steps,
        )
        stats["ag_truncated_recovered"] += len(full_steps)

        # Group events into turns starting at each USER_INPUT (USER_EXPLICIT)
        user_indices = [
            idx
            for idx, ev in enumerate(events)
            if ev.get("type") == "USER_INPUT" and ev.get("source") == "USER_EXPLICIT"
        ]
        if not user_indices:
            continue

        proj_name, ws_path = resolve_ag_project(cid, sm)
        conv_prompts: list[dict[str, Any]] = []
        prev_epoch: float | None = None
        models_seen: list[str] = []

        for pos, ev_idx in enumerate(user_indices):
            ev = events[ev_idx]
            next_idx = user_indices[pos + 1] if pos + 1 < len(user_indices) else len(events)
            si = ev.get("step_index")
            raw_content = full_steps.get(si, ev.get("content", ""))
            if not isinstance(raw_content, str):
                raw_content = str(raw_content)

            clean_text, ctx_meta = parse_antigravity_user_text(raw_content)
            if not clean_text:
                continue

            # Aggregate lightweight assistant telemetry for this turn
            tool_calls_count = 0
            had_error = False
            turn_model = ""
            for sub_ev in events[ev_idx + 1 : next_idx]:
                st = sub_ev.get("type")
                if st == "PLANNER_RESPONSE":
                    if sub_ev.get("model") and not turn_model:
                        turn_model = sub_ev["model"]
                    tcs = sub_ev.get("tool_calls")
                    if isinstance(tcs, list):
                        tool_calls_count += len(tcs)
                elif st == "ERROR_MESSAGE":
                    had_error = True
            if turn_model:
                models_seen.append(turn_model)

            ts_iso = iso_to_local_iso(ev.get("created_at"))
            cur_epoch = iso_to_epoch(ts_iso)
            delta_sec = (
                round(cur_epoch - prev_epoch, 1)
                if (prev_epoch is not None and cur_epoch > 0 and prev_epoch > 0)
                else None
            )
            if cur_epoch > 0:
                prev_epoch = cur_epoch

            conv_prompts.append(
                {
                    "source": "antigravity",
                    "project_name": proj_name,
                    "workspace_path": ws_path,
                    "conversation_id": cid,
                    "conversation_title": (sm or {}).get("title", ""),
                    "turn_index": len(conv_prompts) + 1,
                    "timestamp": ts_iso,
                    "prompt_text": clean_text,
                    "char_count": len(clean_text),
                    "has_images": False,
                    "image_count": 0,
                    "has_ide_context": ctx_meta["has_at_quote"],
                    "has_mentioned_files": False,
                    "has_pasted_files": False,
                    "mentioned_files": [],
                    "time_since_prev_prompt_sec": delta_sec,
                    "model": turn_model,
                    "turn_status": "error" if had_error else "completed",
                    "turn_duration_ms": None,
                    "assistant_tool_calls_count": tool_calls_count,
                }
            )

        if not conv_prompts:
            continue

        title = (sm or {}).get("title", "")
        if not title:
            first_line = conv_prompts[0]["prompt_text"].splitlines()[0].strip()
            title = first_line[:60] + ("..." if len(first_line) > 60 else "")
        for p in conv_prompts:
            p["conversation_title"] = title

        conversations.append(
            {
                "source": "antigravity",
                "project_name": proj_name,
                "workspace_path": ws_path,
                "conversation_id": cid,
                "title": title,
                "created_at": conv_prompts[0]["timestamp"],
                "updated_at": conv_prompts[-1]["timestamp"],
                "prompt_count": len(conv_prompts),
                "total_user_chars": sum(p["char_count"] for p in conv_prompts),
                "model": models_seen[-1] if models_seen else "",
                "tokens_used": 0,
                "archived": False,
            }
        )
        prompts.extend(conv_prompts)
        stats["ag_convs_kept"] += 1
        stats["ag_prompts_kept"] += len(conv_prompts)

    return conversations, prompts, stats


# ---------------------------------------------------------------------------
# Project name harmonization & writing outputs
# ---------------------------------------------------------------------------

PROJECT_ALIASES = {
    "intro-to-bd-final-project-12-new": "intro-to-BD-final-project-12",
    "大物复习": "grade-2-at-ruixin__大物下",
    "离散复习": "grade-2-at-ruixin__离散复习",
    "读论文": "grade-2-at-ruixin__读论文",
    "python": "grade-2-at-ruixin__python",
    "算法": "grade-2-at-ruixin__算法",
}


def harmonize_project_name(proj: str, workspace_path: str) -> str:
    p = (proj or "").strip()
    low = p.lower()
    if low in PROJECT_ALIASES:
        return PROJECT_ALIASES[low]
    # Unify sub-workspaces inside grade-2-at-ruixin
    wp_norm = normalize_win_path(workspace_path)
    m = re.search(r"grade-2-at-ruixin\\([^\\]+)$", wp_norm, re.IGNORECASE)
    if m:
        return f"grade-2-at-ruixin__{m.group(1)}"
    return p or "未分类项目"


def write_archive(
    out_dir: Path,
    conversations: list[dict[str, Any]],
    prompts: list[dict[str, Any]],
    stats: dict[str, int],
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    by_proj_dir = out_dir / "by_project"

    # Clean old generated markdown files under by_project so removed/renamed files don't linger
    if by_proj_dir.exists():
        for old_md in by_proj_dir.rglob("*.md"):
            old_md.unlink()
    by_proj_dir.mkdir(parents=True, exist_ok=True)

    # Harmonize project names
    for c in conversations:
        c["project_name"] = harmonize_project_name(c["project_name"], c.get("workspace_path", ""))
    for p in prompts:
        p["project_name"] = harmonize_project_name(p["project_name"], p.get("workspace_path", ""))

    # Sort conversations newest first, prompts chronologically within conversation
    conversations.sort(key=lambda c: (c.get("created_at") or "", c["conversation_id"]), reverse=True)
    prompts_by_conv: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for p in prompts:
        prompts_by_conv[p["conversation_id"]].append(p)
    for cid in prompts_by_conv:
        prompts_by_conv[cid].sort(key=lambda p: p["turn_index"])

    # 1. Write prompts.jsonl (sorted by project, conversation created_at, turn_index)
    prompts_sorted: list[dict[str, Any]] = []
    for c in sorted(conversations, key=lambda x: (x["project_name"], x.get("created_at") or "", x["conversation_id"])):
        prompts_sorted.extend(prompts_by_conv[c["conversation_id"]])

    with (out_dir / "prompts.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for rec in prompts_sorted:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # 2. Write conversations.json
    with (out_dir / "conversations.json").open("w", encoding="utf-8", newline="\n") as f:
        json.dump(
            {
                "generated_at": dt.datetime.now(tz=LOCAL_TZ).isoformat(timespec="seconds"),
                "stats": stats,
                "conversations": conversations,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    # 3. Write per-project and per-conversation Markdown files
    convs_by_proj: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for c in conversations:
        convs_by_proj[c["project_name"]].append(c)

    project_index_rows: list[tuple[str, str, int, int, int, int, str]] = []

    for proj_name, proj_convs in sorted(
        convs_by_proj.items(),
        key=lambda kv: (-sum(x["prompt_count"] for x in kv[1]), kv[0]),
    ):
        proj_slug = safe_filename(proj_name, max_len=64, fallback="project")
        pdir = by_proj_dir / proj_slug
        pdir.mkdir(parents=True, exist_ok=True)

        proj_convs.sort(key=lambda c: (c.get("created_at") or "", c["conversation_id"]), reverse=True)
        ag_c = sum(1 for c in proj_convs if c["source"] == "antigravity")
        cx_c = sum(1 for c in proj_convs if c["source"] == "codex")
        tot_p = sum(c["prompt_count"] for c in proj_convs)
        tot_chars = sum(c["total_user_chars"] for c in proj_convs)

        proj_summary_lines = [
            f"# 项目：{proj_name}",
            "",
            f"- 对话总数：**{len(proj_convs)}**（Antigravity: {ag_c} / Codex: {cx_c}）",
            f"- 提示词总数：**{tot_p}** 条（总字数：{tot_chars:,}）",
            "",
            "## 对话列表",
            "",
            "| 日期 | 工具 | 提示词数 | 对话标题 | 文件 |",
            "| :--- | :--- | ---: | :--- | :--- |",
        ]

        for c in proj_convs:
            cid = c["conversation_id"]
            d_pref = date_prefix(c.get("created_at") or "")
            t_slug = safe_filename(c["title"], max_len=36, fallback="session")
            fname = f"{d_pref}_{c['source']}_{t_slug}_{cid[:8]}.md"
            fpath = pdir / fname

            safe_title = c["title"].replace("|", "\\|").replace("\n", " ")
            proj_summary_lines.append(
                f"| {d_pref} | {c['source']} | {c['prompt_count']} | {safe_title} | [{fname}](./{fname}) |"
            )

            # Write individual conversation markdown
            c_lines = [
                f"# {c['title']}",
                "",
                f"- **项目**：`{proj_name}`",
                f"- **工具**：`{c['source']}`",
                f"- **工作区**：`{c.get('workspace_path') or '未知'}`",
                f"- **对话 ID**：`{cid}`",
                f"- **时间范围**：{c.get('created_at') or '未知'} ~ {c.get('updated_at') or '未知'}",
                f"- **本人提示词数**：{c['prompt_count']} 条（总计 {c['total_user_chars']:,} 字）",
                "",
                "---",
                "",
            ]
            for p in prompts_by_conv[cid]:
                badges: list[str] = [f"{p['char_count']} 字"]
                if p.get("has_images"):
                    badges.append(f"附图 x{p['image_count']}")
                if p.get("has_mentioned_files"):
                    badges.append("引用文件")
                if p.get("has_pasted_files"):
                    badges.append("粘贴文件")
                if p.get("time_since_prev_prompt_sec") is not None:
                    sec = p["time_since_prev_prompt_sec"]
                    if sec < 60:
                        badges.append(f"距上轮 {int(sec)}s")
                    elif sec < 3600:
                        badges.append(f"距上轮 {int(sec // 60)}m")
                    else:
                        badges.append(f"距上轮 {sec / 3600:.1f}h")

                badge_str = " · ".join(badges)
                c_lines.append(f"## Turn {p['turn_index']}  `{p['timestamp']}`  ({badge_str})")
                c_lines.append("")
                c_lines.append(p["prompt_text"])
                c_lines.append("")
                c_lines.append("---")
                c_lines.append("")

            fpath.write_text("\n".join(c_lines), encoding="utf-8", newline="\n")

        (pdir / "_project_summary.md").write_text(
            "\n".join(proj_summary_lines) + "\n", encoding="utf-8", newline="\n"
        )
        project_index_rows.append((proj_name, proj_slug, len(proj_convs), ag_c, cx_c, tot_p, f"./by_project/{proj_slug}/_project_summary.md"))

    # 4. Write master INDEX.md
    now_str = dt.datetime.now(tz=LOCAL_TZ).strftime("%Y-%m-%d %H:%M:%S +08:00")
    total_convs = len(conversations)
    total_prompts = len(prompts_sorted)
    ag_prompts = sum(1 for p in prompts_sorted if p["source"] == "antigravity")
    cx_prompts = sum(1 for p in prompts_sorted if p["source"] == "codex")

    index_lines = [
        "# 个人提示词资料库索引（Prompt Archive）",
        "",
        f"> 最后采集时间：{now_str}  ",
        "> 范围：仅保留本人亲自在 **Antigravity** 与 **Codex** 中输入的主对话提示词（已自动排除全部子 Agent 与 IDE 自动注入包装文本）。",
        "",
        "## 总体统计",
        "",
        f"- **覆盖项目数**：{len(project_index_rows)}",
        f"- **主对话总数**：{total_convs}（Antigravity: {stats.get('ag_convs_kept', 0)} / Codex: {stats.get('codex_threads_kept', 0)}）",
        f"- **本人提示词总数**：{total_prompts} 条（Antigravity: {ag_prompts} 条 / Codex: {cx_prompts} 条）",
        f"- **已自动过滤的子 Agent 会话**：{stats.get('ag_subagents_skipped', 0) + stats.get('codex_subagents_skipped', 0)} 个（Antigravity: {stats.get('ag_subagents_skipped', 0)} / Codex: {stats.get('codex_subagents_skipped', 0)}）",
        "",
        "## 按项目分类",
        "",
        "| 项目 | 对话数 | Antigravity | Codex | 提示词数 | 详情 |",
        "| :--- | ---: | ---: | ---: | ---: | :--- |",
    ]
    for pname, pslug, n_all, n_ag, n_cx, n_p, rel in project_index_rows:
        index_lines.append(
            f"| `{pname}` | {n_all} | {n_ag} | {n_cx} | **{n_p}** | [查看项目汇总]({rel}) |"
        )

    index_lines.extend(
        [
            "",
            "## 高频迭代对话 Top 10（按本人提示词轮次排序）",
            "",
            "> 多轮次对话通常包含最多的纠偏、需求澄清与迭代过程，是最优先值得复盘的样本。",
            "",
            "| 轮次 | 工具 | 项目 | 日期 | 对话标题 |",
            "| ---: | :--- | :--- | :--- | :--- |",
        ]
    )
    top_convs = sorted(conversations, key=lambda c: -c["prompt_count"])[:10]
    for c in top_convs:
        pslug = safe_filename(c["project_name"], max_len=64, fallback="project")
        d_pref = date_prefix(c.get("created_at") or "")
        t_slug = safe_filename(c["title"], max_len=36, fallback="session")
        fname = f"{d_pref}_{c['source']}_{t_slug}_{c['conversation_id'][:8]}.md"
        safe_title = c["title"].replace("|", "\\|").replace("\n", " ")
        index_lines.append(
            f"| **{c['prompt_count']}** | {c['source']} | `{c['project_name']}` | {d_pref} | [{safe_title}](./by_project/{pslug}/{fname}) |"
        )

    (out_dir / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect user prompts from Antigravity and Codex.")
    default_out = Path(__file__).resolve().parent.parent / "archive"
    parser.add_argument("--out", type=Path, default=default_out, help="Output archive directory")
    args = parser.parse_args()

    user_home = Path(os.environ.get("USERPROFILE") or os.path.expanduser("~"))

    cx_convs, cx_prompts, cx_stats = collect_codex(user_home)
    ag_convs, ag_prompts, ag_stats = collect_antigravity(user_home)

    all_convs = cx_convs + ag_convs
    all_prompts = cx_prompts + ag_prompts
    all_stats = {**cx_stats, **ag_stats}

    write_archive(args.out, all_convs, all_prompts, all_stats)

    print("=== COLLECTION COMPLETE ===")
    print(f"Output dir: {args.out}")
    for k, v in all_stats.items():
        print(f"  {k}: {v}")
    print(f"  total_conversations: {len(all_convs)}")
    print(f"  total_prompts: {len(all_prompts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

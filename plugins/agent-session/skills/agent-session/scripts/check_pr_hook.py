#!/usr/bin/env python3
"""Claude Code PreToolUse hook: block creating or rewriting a DiversioTeam PR body without an agent session link.

Reads the hook payload on stdin. Exit 0 allows the call; exit 2 blocks it and shows stderr to the model. local-ci's
agent-session check (required `local/verify`) is the real gate; this gives the agent the feedback before the PR exists.

A chained command whose gh calls are only review replies, comments, reviewer requests or reads passes. Otherwise the
0.4.2 rule below judges the whole command, as before.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pr_body import DECLARATION, LINK, has_transcript  # noqa: E402

PR_COMMAND = re.compile(r"\bgh\s+pr\s+(?P<verb>create|edit)\b")
API_COMMAND = re.compile(r"\bgh\s+api\b[^\n]*\brepos/[^/\s]+/[^/\s]+/pulls\b")
BODY_FLAGS = ("--body", "-b", "--body-file", "-F")
# The one shape the hook allows before its rule: a single `gh api` call to a review sub-resource of a PR, whose
# `body` is review text, not the PR description. A command with any shell operator, redirection, substitution or
# variable is not this shape, so it always gets the rule below.
REVIEW_ENDPOINT = re.compile(
    # Literal owner and repository names only: gh expands `{owner}`, `{repo}` and `{branch}` placeholders, and a branch
    # name can hold `/`, `?` or `#`, so a placeholder could turn a review path into the PR itself.
    r"^(?:https://api\.github\.com/|/)?repos/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pulls/(?:"
    r"[0-9]+/(?:comments(?:/[0-9]+/replies)?|reviews(?:/[0-9]+(?:/events|/comments)?)?|requested_reviewers)"
    r"|comments/[0-9]+)$"
)
NOT_SIMPLE = (";", "&", "|", "\n", "\r", "$", "`", "<", ">")
API_VALUE_FLAGS = frozenset({"-X", "--method", "-f", "-F", "--field", "--raw-field", "-H", "--header", "-q", "--jq",
                             "-t", "--template", "--input", "-p", "--preview", "--hostname", "--cache"})
REPLY_HINT = (
    " A review reply or comment passes only as a single `gh api` command with a literal endpoint and no shell "
    "operators, `$` or backticks anywhere: put the text in a file and pass `-F body=@/path/reply.md`."
)
# Without `$`, backticks or operators, a word is only unquoted text, '...', "..." and backslash escapes. A regex
# scan keeps this linear: shlex takes seconds on a long reply body, and the hook runs before every Bash call.
_SHELL_WS = " \t\n"
WORD = re.compile(r"""(?:[^ \t\n'"\\]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+""", re.DOTALL)
PART = re.compile(r"""'([^']*)'|"((?:[^"\\]|\\.)*)"|\\(.)|([^ \t\n'"\\]+)""", re.DOTALL)
SPACE = re.compile(r"[ \t]*")
GH_API_START = re.compile(r"[ \t]*gh[ \t]+api[ \t]")
# A literal `cd DIR` or `pushd DIR`, which moves where a relative --body-file is read from.
CD = re.compile(r"""(?:^|[;&|(\n])[ \t]*(?:cd|pushd)[ \t]+(?P<dir>(?:[^ \t\n'"\\;&|()]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+)"""
                r"""[ \t]*(?=$|[;&|)\n])""")
# The `cd DIR &&` or `cd DIR;` steps a command starts with, one after another.
LEADING_CD = re.compile(r"""[ \t]*cd[ \t]+(?P<dir>(?:[^ \t\n'"\\;&|()]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+)[ \t]*(?:&&|;)""")
# A declaration that `printf` or `echo` writes to the body file earlier in the same command follows a quote or a `\n`.
WRITTEN_DECLARATION = re.compile(r"""(?:^|['"]|\\n)[ \t]*(?:[-*][ \t]*)?No agent session:[ \t]*[^\s'"\\][^\n'"]{2,}""",
                                 re.MULTILINE | re.IGNORECASE)
# The pieces that decide where one command in a chain ends: quoted spans, escapes, `$(`, parentheses, descriptor
# duplications such as `2>&1`, and the operators themselves.
SEGMENT_TOKEN = re.compile(r"""'[^']*'?|"(?:[^"\\]|\\.)*"?|\\.|\$\(|`[^`]*`?|[^'"\\$`;&|\n()]+|(?<=[<>])&[0-9-]*|&>>?|.""",
                           re.DOTALL)
# A redirection of a call's own output, which does not change what the call sends.
OUTPUT_REDIRECT = re.compile(r"""[ \t]+(?:[0-9]*>>?|&>>?)[ \t]*(?:&[0-9-]+|[^ \t\n;&|<>'"`$()]+)""")
UNREADABLE = (
    "The PR body file `{name}` could not be read at {path}. A relative path resolves from the last `cd` before the gh "
    "command, else from the session directory {cwd}. Pass an absolute path, or write the file before this command. "
    "The body needs an agent session transcript link or a line 'No agent session: <reason>'."
)
MESSAGE = (
    "This PR needs its agent session transcript. Run the agent-session skill "
    "(`agent-session share`, or `python3 {script} share`; on a first publish review the preview with the developer, then add `--yes`). "
    "It links the newest transcript in the body's "
    "'## Agent sessions' section. For a PR no agent worked on, add a line 'No agent session: <reason>'."
)


# Unquoted assignment prefix (`NAME=...` where NAME has no quotes) and shell control-flow keywords.
UNQUOTED_ASSIGN = re.compile(r"^(?P<name>[A-Za-z_][A-Za-z0-9_]*)=(?P<raw>.*)$", re.DOTALL)
ANY_MUTATION = re.compile(r"^(?P<name>[A-Za-z_][A-Za-z0-9_]*)(?:\+?=)")
VAR_REF = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)")
HEREDOC_START = re.compile(r"<<(-?)[ \t]*")
HEREDOC_DELIM = re.compile(r"""(?:[^ \t\n'"\\;&|<>()]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+""")
DOUBLE_PIECE = re.compile(r'\\([\\"$`])|\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)')
DOUBLE_VAR_OR_SPECIAL = re.compile(r'\\([\\"$`])|\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*|[0-9@*#?$!-])')
_REDIR_OP = r"(?:[0-9]*(?:>>|>&|<>|<<<|<<-|<<|<&|>|<)|&>>?)"
REDIR_STANDALONE = re.compile(rf"^{_REDIR_OP}$")
REDIR_ATTACHED = re.compile(rf"^{_REDIR_OP}.+$")
REDIR_PREFIX = re.compile(rf"^{_REDIR_OP}")
GH_WRAPPERS = frozenset({"env", "command", "exec", "time", "nice", "nohup", "sudo", "stdbuf", "timeout"})
SAFE_PREFIX_COMMANDS = frozenset({"echo", "cat"})
NON_EXEC_COMMANDS = frozenset({"echo", "printf", ":", "git"})
SPECIAL_SHELL_VARS = frozenset({
    "IFS", "CDPATH", "OPTIND", "OPTARG", "RANDOM", "SRANDOM", "LINENO", "SECONDS",
    "EPOCHSECONDS", "EPOCHREALTIME", "SHLVL", "SUBSHELL", "HISTCMD", "EUID", "UID",
    "PPID", "SHELLOPTS", "PWD", "OLDPWD", "_", "PIPESTATUS", "FUNCNAME",
    "DIRSTACK", "GROUPS", "GLOBIGNORE", "POSIXLY_CORRECT", "PATH", "HOME", "TMOUT",
    "REPLY", "ENV", "HOSTTYPE", "OSTYPE", "MACHTYPE", "HOSTNAME", "LANG",
})
NON_BODY_PR_VERBS = frozenset({"view", "list", "status", "checks", "diff", "comment"})
GH_VALUE_FLAGS = frozenset({
    "--title", "-t", "--repo", "-R", "--base", "-B", "--head", "-H", "--header", "-q", "--jq",
    "--template", "-T", "-m", "--milestone", "-a", "--assignee", "-l", "--label", "-r", "--reviewer",
    "-p", "--project", "--hostname", "--cache", "-X", "--method", "--preview", "--add-label",
    "--remove-label", "--add-assignee", "--remove-assignee", "--add-reviewer", "--remove-reviewer",
    "--add-project", "--remove-project", "--recover", "--input",
})
PR_VALUE_SHORTS = frozenset("bFtRBHqmTlarp")
API_VALUE_SHORTS = frozenset("fFtHqpX")
CONTROL_KEYWORDS = frozenset({"if", "then", "elif", "else", "fi", "for", "while", "until", "do", "done", "case", "esac", "function", "{", "}"})
SAFE_BRACED_VAR = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*\}")


def _is_special_shell_var(name: str) -> bool:
    """Whether `name` is a Bash shell-managed, integer, dynamic, or readonly variable."""
    return name in SPECIAL_SHELL_VARS or name.startswith(("BASH", "COMP_", "HIST", "LC_"))
SAFE_ENV_VARS = ("HOME", "TMPDIR")
ANY_SPACE = re.compile(r"[ \t\n]*")


def _safe_expanduser(raw: str) -> Path:
    """Expand `~` safely without crashing on forms like `~-` that raise RuntimeError."""
    p = Path(raw)
    try:
        return p.expanduser()
    except RuntimeError:
        return p


def _expand_tilde_if_unquoted(raw: str, expanded: str, home: str | None) -> str | None:
    """Expand leading `~` ONLY when `raw` starts with an unquoted `~` or `~/` at word start.

    Returns `None` for unresolvable tilde forms (`~+`, `~-`, `~0`, `~user`, or `~`/`~/` when `home is None`)
    so callers fail closed instead of treating them as literal relative paths.
    """
    if not raw.startswith("~"):
        return expanded
    if raw == "~" or raw.startswith("~/"):
        if home is None:
            return None
        return home + expanded[1:]
    return None


def _preprocess_shell(command: str) -> tuple[str, bool]:
    """Single quote-aware pass over `command` returning `(preprocessed, has_heredoc)` that:
    - Handles single quotes, double quotes, and ANSI-C `$'...'` quotes (including `\\'` escapes inside `$'...'`).
    - Drops heredoc body lines (detecting `<<` / `<<-` only outside quotes, ignoring `<<<`, and matching raw delimiter lines).
    - Strips unquoted `# ...` comments using an exact `at_word_start` state (preserving `\\;#`, `foo\\\\\\n#`, and quoted `#`).
    - Collapses POSIX `\\\\\\r?\\n` line continuations outside single/`$'...'` quotes, `#` comments, and heredoc bodies.
    """
    out: list[str] = []
    pending_heredocs: list[tuple[str, bool]] = []
    has_heredoc = False
    in_single = False
    in_ansi_single = False
    in_double = False
    at_word_start = True
    i = 0
    n = len(command)

    while i < n:
        ch = command[i]
        # Inside ANSI-C `$'...'`: backslash escapes (e.g. `\'`, `\\`) stay inside the string.
        if in_ansi_single:
            if ch == "\\" and i + 1 < n:
                out.append(ch)
                out.append(command[i + 1])
                i += 2
                continue
            out.append(ch)
            if ch == "'":
                in_ansi_single = False
            i += 1
            continue

        # Inside single quotes: completely literal (no escapes, no comments, no heredocs, no line continuations).
        if in_single:
            out.append(ch)
            if ch == "'":
                in_single = False
            i += 1
            continue

        # Inside double quotes: handle escapes and POSIX `\\\n` continuation, never `#` comments or heredocs.
        if in_double:
            if ch == "\\" and i + 1 < n:
                nxt = command[i + 1]
                if nxt == "\n":
                    i += 2
                    continue
                if nxt == "\r" and i + 2 < n and command[i + 2] == "\n":
                    i += 3
                    continue
                out.append(ch)
                out.append(nxt)
                i += 2
                continue
            out.append(ch)
            if ch == '"':
                in_double = False
            i += 1
            continue

        # Outside quotes: handle backslash escapes and line continuations.
        if ch == "\\" and i + 1 < n:
            nxt = command[i + 1]
            if nxt == "\n":
                # Line continuation preserves `at_word_start` verbatim.
                i += 2
                continue
            if nxt == "\r" and i + 2 < n and command[i + 2] == "\n":
                i += 3
                continue
            out.append(ch)
            out.append(nxt)
            at_word_start = False
            i += 2
            continue

        # ANSI-C quoting `$'...'` outside quotes.
        if ch == "$" and i + 1 < n and command[i + 1] == "'":
            in_ansi_single = True
            at_word_start = False
            out.append("$'")
            i += 2
            continue

        if ch == "'":
            in_single = True
            at_word_start = False
            out.append(ch)
            i += 1
            continue

        if ch == '"':
            in_double = True
            at_word_start = False
            out.append(ch)
            i += 1
            continue

        # Unquoted `#` comment only when `at_word_start` is True (escaped `\;` or `foo\\\n` keeps it False).
        if ch == "#" and at_word_start:
            while i < n and command[i] != "\n":
                i += 1
            continue

        # Unquoted heredoc operator `<<` / `<<-` (not `<<<`).
        if ch == "<" and i + 1 < n and command[i + 1] == "<":
            if i + 2 < n and command[i + 2] == "<":
                out.append("<<<")
                at_word_start = False
                i += 3
                continue
            m = HEREDOC_START.match(command, i)
            if m:
                dm = HEREDOC_DELIM.match(command, m.end())
                if dm:
                    has_heredoc = True
                    strip_tabs = bool(m.group(1))
                    raw_delim = dm.group(0)
                    unquoted = _words(raw_delim)
                    delim = unquoted[0] if unquoted else raw_delim.replace("\\", "")
                    pending_heredocs.append((delim, strip_tabs))
                    out.append(command[i:dm.end()])
                    at_word_start = False
                    i = dm.end()
                    continue

        out.append(ch)
        at_word_start = ch in " \t\n;|&()"
        i += 1

        # At newline outside quotes, consume any queued heredoc bodies matching raw delimiter lines (POSIX/Bash).
        if ch == "\n" and pending_heredocs:
            while pending_heredocs and i < n:
                nl = command.find("\n", i)
                line_end = n if nl == -1 else nl + 1
                line = command[i:line_end]
                i = line_end
                delim, strip_tabs = pending_heredocs[0]
                stripped_nl = line.rstrip("\r\n")
                cand = stripped_nl.lstrip("\t") if strip_tabs else stripped_nl
                if cand == delim:
                    pending_heredocs.pop(0)
            at_word_start = True

    return "".join(out), has_heredoc


def _has_unquoted_meta(text: str) -> bool:
    """Whether `text` contains unquoted `(`, `)`, `{`, `}`, `$'`, or active `$(`, backticks, or non-simple `${...}`."""
    in_single = False
    in_double = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_single:
            if ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_double = False
                i += 1
                continue
            if ch == "`" or (ch == "$" and i + 1 < n and text[i + 1] in ("(", "[")):
                return True
            if ch == "$" and i + 1 < n and text[i + 1] == "{":
                m = SAFE_BRACED_VAR.match(text, i)
                if not m:
                    return True
                i = m.end()
                continue
            i += 1
            continue
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "'":
            in_single = True
            i += 1
            continue
        if ch == '"':
            in_double = True
            i += 1
            continue
        if ch == "$":
            if i + 1 < n and text[i + 1] in ("(", "'", "["):
                return True
            if i + 1 < n and text[i + 1] == "{":
                m = SAFE_BRACED_VAR.match(text, i)
                if not m:
                    return True
                i = m.end()
                continue
        if ch in "(){}`":
            return True
        i += 1
    return False


def _has_unquoted_glob(raw: str) -> bool:
    """Whether `raw` contains any glob metacharacter (`*`, `?`, `[`, `]`) in an unquoted fragment."""
    return any(plain and any(c in "*?[]" for c in plain) for _, _, _, plain in PART.findall(raw))


def _has_unquoted_redir(raw: str) -> bool:
    """Whether `raw` contains `<` or `>` in an unquoted fragment (e.g. `cd>/dev/null`)."""
    return any(plain and any(c in "<>" for c in plain) for _, _, _, plain in PART.findall(raw))


def _has_unquoted_colon_tilde(raw: str) -> bool:
    """Whether `raw` contains an unquoted `:~` (which triggers Bash tilde expansion in assignment values)."""
    prev_colon = False
    for single, double, escaped, plain in PART.findall(raw):
        if plain:
            if ":~" in plain or (prev_colon and plain.startswith("~")):
                return True
            prev_colon = plain.endswith(":")
        else:
            prev_colon = False
    return False


def _expand_unquoted_vars(value: str, variables: dict[str, str]) -> str:
    """Expand `$VAR`/`${VAR}` in an unquoted fragment ONLY when the value cannot trigger IFS splitting or globbing."""
    if "$" not in value or not variables:
        return value

    def repl(match: re.Match[str]) -> str:
        name = match.group(1) or match.group(2)
        if name not in variables:
            return match.group(0)
        val = variables[name]
        if not val or any(c.isspace() or c in "*?[]" for c in val):
            return match.group(0)
        return val

    return VAR_REF.sub(repl, value)


def _expand_word_fragments(raw: str, variables: dict[str, str] | None) -> tuple[str, str]:
    """Return `(literal_word, expanded_word)` expanding `$VAR` ONLY in double-quoted or unquoted fragments.

    Single-quoted fragments (`'$S'/f.md`, `--body-file='$S/f.md'`) and backslash-escaped `$` (`\\$S/f.md`, `"\\$S"`)
    remain literal. If any unquoted fragment contains a glob metacharacter (`*`, `?`, `[`, `]`), decline variable
    expansion for the entire word so Bash pathname expansion cannot diverge from the resolved path.
    """
    lit_pieces: list[str] = []
    exp_pieces: list[str] = []
    has_unquoted_glob = False
    for single, double, escaped, plain in PART.findall(raw):
        if double:
            lit_pieces.append(DOUBLE_PIECE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(0), double))
            if variables:
                exp_pieces.append(DOUBLE_PIECE.sub(
                    lambda m: (
                        m.group(1)
                        if m.group(1) is not None
                        else variables.get(m.group(2) or m.group(3), m.group(0))
                    ),
                    double,
                ))
            else:
                exp_pieces.append(lit_pieces[-1])
        elif single:
            lit_pieces.append(single)
            exp_pieces.append(single)
        elif escaped:
            lit_pieces.append(escaped)
            exp_pieces.append(escaped)
        else:
            if any(c in "*?[]" for c in plain):
                has_unquoted_glob = True
            lit_pieces.append(plain)
            exp_pieces.append(_expand_unquoted_vars(plain, variables) if variables else plain)
    lit = "".join(lit_pieces)
    if has_unquoted_glob:
        return lit, lit
    return lit, "".join(exp_pieces)


def _segments_with_ops(command: str) -> list[tuple[str, str, str]]:
    """Split `command` into `(prev_op, segment_text, next_op)` triples at top-level unquoted separators.

    Combines `&&`, `||`, and `|&`.
    """
    raw_items: list[tuple[str, str]] = []
    start, depth = 0, 0
    prev_op = ""
    tokens = list(SEGMENT_TOKEN.finditer(command))
    idx = 0
    while idx < len(tokens):
        match = tokens[idx]
        token = match.group()
        if token in ("$(", "("):
            depth += 1
        elif token == ")" and depth:
            depth -= 1
        elif token in (";", "&", "|", "\n") and not depth:
            op = token
            end_pos = match.end()
            if idx + 1 < len(tokens) and tokens[idx + 1].start() == end_pos:
                nxt = tokens[idx + 1].group()
                if (token == "&" and nxt == "&") or (token == "|" and nxt in ("|", "&")):
                    op = token + nxt
                    idx += 1
                    end_pos = tokens[idx].end()
            seg = command[start:match.start()]
            if seg.strip(_SHELL_WS):
                raw_items.append((prev_op, seg))
                prev_op = op
            elif op != "\n" or not prev_op:
                # Preserve pending operator (`&&`, `||`, `|`, `|&`, `&`, `;`) across trailing newlines.
                prev_op = op
            start = end_pos
        idx += 1
    tail = command[start:]
    if tail.strip(_SHELL_WS):
        raw_items.append((prev_op, tail))
    result: list[tuple[str, str, str]] = []
    for pos, (p_op, seg) in enumerate(raw_items):
        n_op = raw_items[pos + 1][0] if pos + 1 < len(raw_items) else ""
        result.append((p_op, seg, n_op))
    return result


def _tokens_with_expansion(text: str, variables: dict[str, str] | None = None) -> list[tuple[str | None, str, str]] | None:
    """Parse preprocessed shell text into `(raw_word, literal_word, expanded_word)` triples using shell blank spacing."""
    out: list[tuple[str | None, str, str]] = []
    for _, seg, _ in _segments_with_ops(text):
        clean = seg.strip(_SHELL_WS)
        if not clean:
            continue
        index = ANY_SPACE.match(clean).end()
        while index < len(clean):
            match = WORD.match(clean, index)
            if not match:
                return None
            raw = match.group()
            lit, exp = _expand_word_fragments(raw, variables)
            out.append((raw, lit, exp))
            index = ANY_SPACE.match(clean, match.end()).end()
    return out


def _strip_redirections(raw_words: list[str], words: list[str]) -> tuple[list[str], list[str], bool, bool]:
    """Remove shell redirection tokens (e.g. `2>/dev/null`, `> /dev/null`) from parallel word lists.

    Returns `(rem_raw, rem_words, had_redir, has_file_write_redir)` where `has_file_write_redir` is True
    for any output redirection (`>`, `>>`, `<>`, `&>`, `&>>`) other than fd duplications (`2>&1`) or literal `/dev/null`.
    """
    rem_raw: list[str] = []
    rem_words: list[str] = []
    had_redir = False
    has_file_write_redir = False
    i = 0
    while i < len(raw_words):
        rw = raw_words[i]
        m_stand = REDIR_STANDALONE.match(rw)
        if m_stand:
            had_redir = True
            target_raw = raw_words[i + 1] if i + 1 < len(raw_words) else ""
            if ">" in rw and not (rw.endswith(">&") and re.fullmatch(r"(?:[0-9]+-?|-)", target_raw)):
                if target_raw != "/dev/null":
                    has_file_write_redir = True
            i += 2  # skip operator + target word
            continue
        if REDIR_ATTACHED.match(rw):
            had_redir = True
            op_m = REDIR_PREFIX.match(rw)
            op = op_m.group(0) if op_m else ""
            target_raw = rw[len(op):]
            if ">" in op and not (op.endswith(">&") and re.fullmatch(r"(?:[0-9]+-?|-)", target_raw)):
                if target_raw != "/dev/null":
                    has_file_write_redir = True
            i += 1
            continue
        rem_raw.append(rw)
        rem_words.append(words[i])
        i += 1
    return rem_raw, rem_words, had_redir, has_file_write_redir


def _unwrap_group(text: str) -> str | None:
    """If `text` is a `(...)` or `{...}` group (possibly with leading/trailing redirections), return its inner text."""
    s = text.strip(_SHELL_WS)
    # Strip trailing unquoted redirections (e.g. `( ... ) >/dev/null 2>&1`).
    while True:
        trimmed = OUTPUT_REDIRECT.sub("", s).strip(_SHELL_WS)
        if trimmed == s:
            break
        s = trimmed
    # Strip leading redirections (e.g. `>/dev/null ( ... )`).
    s = re.sub(rf"^{_REDIR_OP}[ \t]*(?:&[0-9-]+|[^ \t\n;&|<>'\"`$()]+)[ \t]*", "", s)
    if len(s) >= 2 and ((s[0] == "(" and s[-1] == ")") or (s[0] == "{" and s[-1] == "}")):
        return s[1:-1].strip(_SHELL_WS)
    return None


def _classify_gh_segment(rem_raw: list[str], rem_words: list[str]) -> str:
    """Classify a redirection-stripped command segment:
    - 'direct': plain `gh pr|api ...` or zero-flag wrapper (`env gh pr ...`, `command gh pr ...`)
    - 'unsafe_gh': wrapper with flags/env-prefix (e.g. `env --chdir=/bad gh ...`, `env -u FOO gh ...`) invoking `gh`
    - 'none': not a `gh` invocation (e.g. `git commit -m 'Explain gh pr create'`, `echo "running gh pr create"`)
    """
    if not rem_words:
        return "none"
    if Path(rem_words[0]).name == "gh":
        return "direct" if (len(rem_words) >= 2 and rem_words[1] in ("pr", "api")) else "none"
    if rem_words[0] in GH_WRAPPERS:
        idx = 1
        saw_flag = False
        while idx < len(rem_words):
            w = rem_words[idx]
            if Path(w).name == "gh" and idx + 1 < len(rem_words) and rem_words[idx + 1] in ("pr", "api"):
                return "unsafe_gh" if saw_flag else "direct"
            if w.startswith("-") or UNQUOTED_ASSIGN.match(rem_raw[idx]):
                saw_flag = True
            elif not saw_flag:
                return "none"
            idx += 1
        for i in range(1, len(rem_words) - 1):
            if Path(rem_words[i]).name == "gh" and rem_words[i + 1] in ("pr", "api"):
                return "unsafe_gh"
    return "none"


def _is_unambiguously_non_body_gh(rem_raw: list[str], rem_words: list[str]) -> bool:
    """Whether a direct `gh` segment is unambiguously non-body-writing (no `$` tokens, no body flags/writes)."""
    if any("$" in rw for rw in rem_raw):
        return False
    if len(rem_words) < 3 or Path(rem_words[0]).name != "gh":
        return False
    if rem_words[1] == "pr":
        verb = rem_words[2]
        if verb in NON_BODY_PR_VERBS:
            return True
        if verb == "edit":
            return not any(
                w in BODY_FLAGS or w.startswith(("-b", "-F", "--body", "--body-file"))
                for w in rem_words[3:]
            )
    return False


def _has_untracked_double_var(rw: str, variables: dict[str, str]) -> tuple[bool, bool]:
    """Return `(has_untracked_var_or_special, has_double_at)` for double-quoted fragments in `rw`."""
    has_untracked = False
    has_at = False
    for _, double, _, _ in PART.findall(rw):
        if not double:
            continue
        for m in DOUBLE_VAR_OR_SPECIAL.finditer(double):
            if m.group(1) is None:
                name = m.group(2) or m.group(3)
                if name == "@":
                    has_at = True
                if name and name not in variables:
                    has_untracked = True
    return has_untracked, has_at


def _has_unsafe_gh_var_arg(rem_raw: list[str], variables: dict[str, str]) -> bool:
    """Whether any token in a `gh` segment uses a tracked or untracked variable in a way that could shift flags, elide args, or hide `body=`."""
    safe_val_flags = GH_VALUE_FLAGS - {"--input"}
    expect_safe_val = False
    after_double_dash = False
    for rw in rem_raw:
        lit, exp = _expand_word_fragments(rw, variables)
        # Always reject unquoted `$VAR` that elides, starts with `-`, or stays unexpanded (even in value positions).
        if any(plain and "$" in plain for _, _, _, plain in PART.findall(rw)):
            if not exp or "$" in exp or exp.startswith("-"):
                return True
        if exp != lit:
            # When expansion affects a `-...` token, only allow `--flag=<val>` where the literal flag name did not change
            # (and for `--field=`/`--raw-field=`, the variable cannot introduce `body=`).
            if exp.startswith("-"):
                if "=" not in lit:
                    return True
                lit_flag, lit_val = lit.split("=", 1)
                exp_flag, exp_val = exp.split("=", 1)
                if lit_flag != exp_flag or not lit_flag.startswith("--"):
                    return True
                if lit_flag in ("--field", "--raw-field") and not lit_val.startswith("body=") and exp_val.startswith("body="):
                    return True
            if not lit.startswith("body=") and exp.startswith("body="):
                return True
            if not lit.startswith("@") and exp.startswith("@"):
                return True
        # Untracked double-quoted `$UNDEF` or special/positional params (`$!`, `$1`, `$@`) expand in Bash;
        # `"$@"` can elide to 0 args even inside value positions, and other untracked/special params are only safe
        # in an explicit non-`--input` value position (`--title "$TITLE"`, `--title "Cost: $5"`, `--title="$TITLE"`).
        has_untracked, has_at = _has_untracked_double_var(rw, variables)
        if has_at:
            return True
        if has_untracked:
            if not expect_safe_val:
                allowed_eq = False
                if not after_double_dash and "=" in lit and lit.startswith("--"):
                    lit_flag, lit_val = lit.split("=", 1)
                    raw_flag = rw.split("=", 1)[0]
                    if "$" not in raw_flag and lit_flag != "--input":
                        if lit_flag in ("--field", "--raw-field"):
                            val_key = lit_val.split("=", 1)[0] if "=" in lit_val else lit_val
                            allowed_eq = "=" in lit_val and "$" not in val_key and val_key != "body"
                        else:
                            allowed_eq = lit_flag not in ("--body", "--body-file")
                if not allowed_eq:
                    return True
        if expect_safe_val:
            expect_safe_val = False
        elif not after_double_dash and lit == "--" and "$" not in rw:
            after_double_dash = True
        elif not after_double_dash and "$" not in rw and lit in safe_val_flags:
            expect_safe_val = True
    return False


def _has_clustered_short_flag(rem_words: list[str]) -> bool:
    """Whether a `gh` segment has a multi-char single-dash flag starting with a boolean short flag (pflag clustering)."""
    gh_idx = next((i for i, w in enumerate(rem_words) if Path(w).name == "gh"), 0)
    subcmd = rem_words[gh_idx + 1] if gh_idx + 1 < len(rem_words) else ""
    is_api = subcmd == "api"
    value_shorts = API_VALUE_SHORTS if is_api else PR_VALUE_SHORTS
    value_flags = GH_VALUE_FLAGS | ({"-f", "-F", "--field", "--raw-field"} if is_api else {"-b", "-F", "--body", "--body-file"})
    i = gh_idx + 2
    while i < len(rem_words):
        w = rem_words[i]
        if w == "--":
            break
        if w in value_flags:
            i += 2
            continue
        if w.startswith("-") and not w.startswith("--") and len(w) > 2:
            if w[1] not in value_shorts:
                return True
        i += 1
    return False


def _segment_writes_gh_body(seg: str, command: str) -> bool:
    """Whether `seg` may execute a body-writing `gh` invocation (ignoring e.g. `git commit -m 'Explain gh pr create'`)."""
    raw_words = [m.group() for m in WORD.finditer(seg)]
    words = _words(seg)
    if not words or len(words) != len(raw_words):
        return _writes_description(seg, command)  # fail closed if segment couldn't be tokenized cleanly
    rem_raw, rem_words, _, _ = _strip_redirections(raw_words, words)
    if any(_has_unquoted_redir(rw) for rw in rem_raw):
        return _writes_description(seg, command)  # e.g. `gh>/dev/null pr edit 8 ...`
    start = 0
    while start < len(rem_raw) and UNQUOTED_ASSIGN.match(rem_raw[start]):
        start += 1
    cmd_raw = rem_raw[start:]
    cmd_words = rem_words[start:]
    if not cmd_words:
        return _writes_description(seg, command)
    if Path(cmd_words[0]).name == "gh" and len(cmd_words) >= 2 and cmd_words[1] in ("pr", "api"):
        if _is_unambiguously_non_body_gh(cmd_raw, cmd_words):
            return False
        if _writes_description(seg, command):
            return True
        # Catch quoted/attached body flags (`"-F"`, `-Fplain.md`) or variable-held subcommands/endpoints.
        return any(
            w in BODY_FLAGS or w.startswith(("-b", "-F", "--body", "--body-file"))
            for w in cmd_words[2:]
        ) or any("$" in rw for rw in cmd_raw)
    if not _writes_description(seg, command):
        return False
    if Path(cmd_words[0]).name in NON_EXEC_COMMANDS:
        # Ignore harmless `git commit -m 'Explain gh pr create'` or `echo "running gh pr create"` unless a standalone
        # `gh pr|api` token pair appears in its arguments.
        has_standalone_gh = any(
            Path(cmd_words[i]).name == "gh" and cmd_words[i + 1] in ("pr", "api")
            for i in range(len(cmd_words) - 1)
        )
        return has_standalone_gh
    return True


def _body_writing_subsegments(command: str) -> list[str]:
    """Extract all body-writing `gh` subsegments, unwrapping outer `(...)` / `{...}` groups (even with redirections)."""
    found: list[str] = []

    def walk(chunk: str) -> None:
        for seg in _segments(chunk):
            stripped = seg.strip(_SHELL_WS)
            if not stripped:
                continue
            inner = _unwrap_group(stripped)
            if inner and inner != stripped:
                walk(inner)
                continue
            if _segment_writes_gh_body(stripped, command):
                found.append(stripped)

    preprocessed, _ = _preprocess_shell(command)
    walk(preprocessed)
    return found


def _eval_linear_segments(command: str, cwd: Path) -> tuple[bool, list[tuple[str, dict[str, str], Path]]]:
    """Walk preprocessed top-level segments in execution order for simple linear scripts.

    Returns `(is_linear, targets)` where `targets` is a list of `(segment, variables_at_segment, dir_at_segment)`
    for every body-writing `gh` segment. Uses a strict allowlist for variable tracking: any heredoc, control-flow
    construct, pipeline, background job, subshell, command substitution, ANSI-C quote, or state-mutating builtin
    fails closed so expansion can never diverge from Bash.
    """
    preprocessed, has_heredoc = _preprocess_shell(command)
    if has_heredoc:
        # Never expand shell variables when any heredoc is present (heredoc bodies with links still pass via LINK/DECLARATION).
        return False, []
    segs = _segments_with_ops(preprocessed)
    variables: dict[str, str] = {k: os.environ[k] for k in SAFE_ENV_VARS if k in os.environ}
    cur_dir = cwd
    targets: list[tuple[str, dict[str, str], Path]] = []
    linear_ok = True
    # Only allow assignments after `&&` if every earlier segment was an unconditional assignment.
    prior_all_state_setup = True

    def bail() -> None:
        nonlocal linear_ok
        linear_ok = False
        variables.clear()

    for prev_op, raw_seg, next_op in segs:
        text = raw_seg.strip(_SHELL_WS)
        if not text:
            continue

        # Any pipeline, background job, or `||` branch means non-linear execution -> fail closed.
        if prev_op in ("|", "|&", "&", "||") or next_op in ("|", "|&", "&", "||"):
            bail()
            continue

        # Any unquoted `(`, `)`, `{`, `}` (outside `${VAR}`), `$'`, or active `$(`/backticks -> fail closed.
        if _has_unquoted_meta(text):
            bail()
            continue

        raw_words = [m.group() for m in WORD.finditer(text)]
        words = _words(text)
        if not words or len(words) != len(raw_words):
            bail()
            continue

        # Any control-flow keyword anywhere at word position (e.g. `if`, `for`, `then`, `{`, `}`, `f()`) -> fail closed.
        if any(w in CONTROL_KEYWORDS or w.endswith("()") for w in words):
            bail()
            continue

        rem_raw, rem_words, had_redir, has_file_write_redir = _strip_redirections(raw_words, words)
        if any(_has_unquoted_redir(rw) for rw in rem_raw):
            # Attached unquoted redirections like `cd>/dev/null`, `export>/dev/null`, `gh>/dev/null` -> fail closed.
            bail()
            continue
        if not rem_words:
            bail()
            continue
        head = rem_words[0]

        # Allowlist 1: pure unquoted `unset` (no redirections; fail closed on special vars, dynamic, or non-identifier).
        if rem_raw[0] == "unset":
            if had_redir or (prev_op == "&&" and not prior_all_state_setup):
                bail()
                continue
            for rw in rem_raw[1:]:
                _, exp_name = _expand_word_fragments(rw, variables if linear_ok else None)
                if exp_name in ("-v", "--"):
                    continue
                if _is_special_shell_var(exp_name) or exp_name.startswith("-") or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", exp_name):
                    bail()
                    break
                variables.pop(exp_name, None)
            prior_all_state_setup = False  # `unset` can fail (e.g. readonly `EUID`)
            continue

        # Allowlist 2: pure unquoted `cd` / `pushd` (no redirections; fail closed on flags, globs, `..`, non-$HOME tilde, CDPATH, or dynamic args).
        if rem_raw[0] in ("cd", "pushd"):
            if had_redir or len(rem_words) != 2 or (prev_op == "&&" and not prior_all_state_setup):
                bail()
                continue
            raw_dir = rem_raw[1]
            if _has_unquoted_glob(raw_dir):
                bail()
                continue
            if raw_dir.startswith("~") and not (raw_dir == "~" or raw_dir.startswith("~/")):
                bail()
                continue
            _, exp_dir = _expand_word_fragments(raw_dir, variables if linear_ok else None)
            if (
                exp_dir.startswith("-")
                or (head == "pushd" and exp_dir.startswith("+"))
                or "$" in exp_dir
                or "`" in exp_dir
            ):
                bail()
                continue
            resolved_dir = _expand_tilde_if_unquoted(raw_dir, exp_dir, variables.get("HOME"))
            if resolved_dir is None:
                bail()
                continue
            if ".." in Path(resolved_dir).parts:
                # Logical Bash `cd ..` across symlinks can differ from physical `Path` traversal -> fail closed.
                bail()
                continue
            if os.environ.get("CDPATH") and not Path(resolved_dir).is_absolute() and resolved_dir != "." and not resolved_dir.startswith("./"):
                bail()
                continue
            cur_dir = cur_dir / Path(resolved_dir)
            prior_all_state_setup = False  # `cd`/`pushd` can fail if directory does not exist
            continue

        # Allowlist 3: pure top-level assignment (`[export] NAME=VAL ...`) with UNQUOTED `export`/`NAME=` and no redirections.
        is_export = rem_raw[0] == "export"
        raw_slice = rem_raw[1:] if is_export else rem_raw
        if not had_redir and raw_slice and all(UNQUOTED_ASSIGN.match(rw) for rw in raw_slice):
            if prev_op == "&&" and not prior_all_state_setup:
                # e.g. `false && S=/good` or `cd /nonexistent && S=/good`: conditional assignment -> fail closed.
                bail()
                continue
            if not linear_ok:
                continue
            # Bash evaluates `export A=1 B=$A` arguments simultaneously before applying any assignment,
            # whereas bare `A=1 B=$A` evaluates left-to-right.
            eval_snapshot = dict(variables) if is_export else variables
            for rw in raw_slice:
                m = UNQUOTED_ASSIGN.match(rw)
                assert m is not None
                name, raw_val = m.group("name"), m.group("raw")
                if _is_special_shell_var(name):
                    # Shell-managed, integer, dynamic, or readonly variable (OPTIND, EUID, PWD, IFS, CDPATH, HOME, ...) -> fail closed.
                    bail()
                    break
                if (
                    (raw_val.startswith("~") and not (raw_val == "~" or raw_val.startswith("~/")))
                    or _has_unquoted_colon_tilde(raw_val)
                ):
                    variables.pop(name, None)
                    continue
                _, exp_val = _expand_word_fragments(raw_val, eval_snapshot)
                if raw_val == "~" or raw_val.startswith("~/"):
                    if "HOME" not in eval_snapshot:
                        variables.pop(name, None)
                        continue
                    exp_val = eval_snapshot["HOME"] + exp_val[1:]
                if "$" in exp_val or "`" in exp_val:
                    variables.pop(name, None)
                else:
                    variables[name] = exp_val
            continue

        # Allowlist 4: direct `gh` invocation (or zero-flag `env gh` / `command gh`).
        gh_kind = _classify_gh_segment(rem_raw, rem_words)
        if gh_kind == "direct":
            if has_file_write_redir:
                # Output redirection on `gh` (e.g. `>"$F"`) opens/truncates before `gh` reads body files -> fail closed.
                bail()
                continue
            if any(w == "--input" or w.startswith("--input=") for w in rem_words):
                # `gh api --input` replaces `-F body=@...` with the input file -> fail closed.
                bail()
                continue
            if _writes_description(text, command):
                if _has_unsafe_gh_var_arg(rem_raw, variables) or _has_clustered_short_flag(rem_words):
                    # Variable expanding to flag/`body=` or pflag clustered short flag (`-dbplain`, `-dt`, `-ifbody=plain`) -> fail closed.
                    bail()
                    continue
                targets.append((text, dict(variables) if linear_ok else {}, cur_dir))
                prior_all_state_setup = False
                continue
            if _is_unambiguously_non_body_gh(rem_raw, rem_words):
                prior_all_state_setup = False
                continue
            # Quoted/attached/variable body flag or variable subcommand/endpoint -> fail closed.
            bail()
            continue

        # Allowlist 5: harmless non-file-writing `echo` / `cat` prefix commands (e.g. `echo '$S/...'; S=...` or `cat <<< "note"`).
        # Every other command (file-writing redirections like `cat plain.md >body.md`, builtins like `printf -v`, `enable`,
        # `eval`, `source`, wrappers like `timeout 10 gh`, `/usr/bin/env gh`, `bash -c`, etc.) fails closed.
        if not has_file_write_redir and head in SAFE_PREFIX_COMMANDS and not _segment_writes_gh_body(text, command):
            variables.clear()
            prior_all_state_setup = False
            continue

        bail()

    return linear_ok, targets


def _bodies(command: str, cwd: Path, argv: list[str] | None = None,
            unreadable: list[tuple[str, Path]] | None = None,
            variables: dict[str, str] | None = None) -> list[str]:
    """The PR body texts a command passes: inline `--body`/`-b` values (and `body=` API fields) and `--body-file` contents.
    An argv list keeps its own argument boundaries. Body files that cannot be read are added to `unreadable`."""
    if argv is not None:
        token_triples: list[tuple[str | None, str, str]] = [(None, tok, tok) for tok in argv]
    else:
        preprocessed, _ = _preprocess_shell(command)
        parsed = _tokens_with_expansion(preprocessed, variables)
        if parsed is not None:
            token_triples = parsed
        else:
            # Never expand variables or tildes when quote provenance was lost on shlex fallback.
            try:
                token_triples = [(None, tok, tok) for tok in shlex.split(command, posix=True)]
            except ValueError:
                return []
    tokens = [t for _, t, _ in token_triples]
    gh_idx = next((i for i, t in enumerate(tokens) if Path(t).name == "gh"), None)
    is_api_cmd = gh_idx is not None and gh_idx + 1 < len(tokens) and tokens[gh_idx + 1] == "api"
    home = variables.get("HOME") if variables is not None else os.environ.get("HOME")
    texts: list[str] = []

    def read_body_file(file_label: str, resolved_path: str | None) -> None:
        if file_label == "-":
            # Stdin (`--body-file -`) cannot be verified statically; record an empty body so mixed flags still fail.
            texts.append("")
            return
        if resolved_path in (None, "", "-"):
            if unreadable is not None:
                unreadable.append((file_label, cwd / Path(file_label)))
            return
        path = cwd / Path(resolved_path)
        try:
            texts.append(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):  # missing, or not UTF-8 (UnicodeDecodeError)
            if unreadable is not None:
                unreadable.append((file_label, path))

    def handle_api_field(flag_name: str, field_lit: str, field_exp: str) -> None:
        if not field_lit.startswith("body="):
            return
        body_val = field_lit.split("=", 1)[1]
        if flag_name in ("-F", "--field") and body_val.startswith("@") and body_val != "@-":
            file_ref = body_val[1:]
            exp_val = field_exp.split("=", 1)[1] if "=" in field_exp else body_val
            resolved_ref = exp_val[1:] if exp_val.startswith("@") else ""
            # Bash never tilde-expands after `@` or inside quotes, and `gh` opens the literal path.
            read_body_file(file_ref, resolved_ref)
        else:
            texts.append(body_val)

    index = 0
    while index < len(token_triples):
        raw_tok, token, exp_token = token_triples[index]
        following = tokens[index + 1] if index + 1 < len(tokens) else None
        following_raw = token_triples[index + 1][0] if index + 1 < len(token_triples) else None
        following_exp = token_triples[index + 1][2] if index + 1 < len(token_triples) else None

        if token == "--":
            break
        # Known non-body value-taking flags consume their following argument so `--title --body-file="$G"` is not misread.
        if token in GH_VALUE_FLAGS:
            index += 2
            continue
        if token in ("--body", "-b") and following is not None:
            texts.append(following)
            index += 2
            continue
        if token.startswith("--body="):
            texts.append(token.split("=", 1)[1])
            index += 1
            continue
        if token.startswith("-b") and len(token) > 2:
            val = token[2:]
            texts.append(val[1:] if val.startswith("=") else val)
            index += 1
            continue
        if token in ("-F", "--field", "--raw-field") or (is_api_cmd and token == "-f"):
            if following is not None:
                if is_api_cmd and following.startswith("body="):
                    handle_api_field(token, following, following_exp if following_exp is not None else following)
                elif not is_api_cmd and token == "-F":
                    resolved = _expand_tilde_if_unquoted(following_raw, following_exp, home) if (following_raw is not None and following_exp is not None) else following_exp
                    read_body_file(following, resolved)
            index += 2
            continue
        if token == "--body-file" and following is not None:
            resolved = _expand_tilde_if_unquoted(following_raw, following_exp, home) if (following_raw is not None and following_exp is not None) else following_exp
            read_body_file(following, resolved)
            index += 2
            continue
        if token.startswith("--body-file="):
            read_body_file(token.split("=", 1)[1], exp_token.split("=", 1)[1])
            index += 1
            continue
        # Attached field/body-file flags: `-Fplain.md`, `-F=plain.md`, `-Fbody=@plain.md`, `-f=body=plain`, `--field=body=plain`.
        if is_api_cmd and token.startswith(("--field=", "--raw-field=")):
            flag_name, field_lit = token.split("=", 1)
            field_exp = exp_token.split("=", 1)[1] if "=" in exp_token else field_lit
            handle_api_field(flag_name, field_lit, field_exp)
            index += 1
            continue
        if (token.startswith("-F") or (is_api_cmd and token.startswith("-f"))) and len(token) > 2:
            flag_name = token[:2]
            attached_lit = token[2:]
            attached_exp = exp_token[2:] if exp_token.startswith(flag_name) else attached_lit
            if attached_lit.startswith("="):
                attached_lit = attached_lit[1:]
            if attached_exp.startswith("="):
                attached_exp = attached_exp[1:]
            if is_api_cmd and attached_lit.startswith("body="):
                handle_api_field(flag_name, attached_lit, attached_exp)
            elif not is_api_cmd and flag_name == "-F":
                read_body_file(attached_lit, attached_exp)
            index += 1
            continue
        index += 1
    return texts


def _directory(command: str, cwd: Path) -> Path:
    """Where the gh call runs: the session directory, changed by each literal `cd DIR` before the first gh call."""
    first = min([match.start() for match in (PR_COMMAND.search(command), API_COMMAND.search(command)) if match] or [0])
    directory = cwd
    home = os.environ.get("HOME")
    for match in CD.finditer(command, 0, first):
        raw_dir = match.group("dir")
        words = _words(raw_dir)
        if not words or len(words) != 1 or "$" in words[0] or "`" in words[0] or words[0] == "-":
            continue
        expanded = _expand_tilde_if_unquoted(raw_dir, words[0], home)
        if expanded is None:
            continue
        directory = directory / Path(expanded)
    return directory


def _directories(command: str, cwd: Path) -> list[Path]:
    """Where a relative body file may be read from, most likely first: after every literal `cd` before the gh call
    (0.5.2), after only the leading `cd DIR &&` or `cd DIR;` steps of the command, and the session directory (0.5.1).
    A shell scan cannot tell which `cd`s reach the call (subshells, comments, heredocs), so the hook accepts a body file
    found in any of them rather than block a command an earlier version allows."""
    leading, position = cwd, 0
    home = os.environ.get("HOME")
    while match := LEADING_CD.match(command, position):
        raw_dir = match.group("dir")
        words = _words(raw_dir)
        if not words or len(words) != 1 or "$" in words[0] or "`" in words[0] or words[0] == "-":
            break
        expanded = _expand_tilde_if_unquoted(raw_dir, words[0], home)
        if expanded is None:
            break
        leading, position = leading / Path(expanded), match.end()
    found: list[Path] = []
    for directory in (_directory(command, cwd), leading, cwd):
        if directory not in found:
            found.append(directory)
    return found


def _is_diversio(command: str, cwd: Path) -> bool:
    if "DiversioTeam/" in command or "diversioteam/" in command.lower():
        return True
    completed = subprocess.run(["git", "-C", str(cwd), "remote", "get-url", "origin"], capture_output=True, text=True, check=False, timeout=10)
    return "diversioteam/" in completed.stdout.lower()


def _words(command: str) -> list[str] | None:
    """The command's words as Bash passes them, or None if a quote is unbalanced."""
    words = []
    index = SPACE.match(command).end()
    while index < len(command):
        match = WORD.match(command, index)
        if not match:
            return None
        pieces = []
        for single, double, escaped, plain in PART.findall(match.group()):
            if double:
                pieces.append(re.sub(r'\\([\\"])', r"\1", double))
            else:
                pieces.append(single or escaped or plain)
        words.append("".join(pieces))
        index = SPACE.match(command, match.end()).end()
    return words


def _review_call(command: str) -> bool:
    """Whether the command is exactly one `gh api` call to a PR review sub-resource: replies, review comments,
    reviews and requested reviewers. Its only positional argument is that literal endpoint."""
    if not GH_API_START.match(command) or any(char in command for char in NOT_SIMPLE):
        return False
    tokens = _words(command)
    if tokens is None or tokens[:2] != ["gh", "api"]:
        return False
    positional = []
    index = 2
    while index < len(tokens):
        token = tokens[index]
        if token in API_VALUE_FLAGS:
            index += 2  # the flag's value
            continue
        if not token.startswith("-"):
            positional.append(token)
        index += 1
    return len(positional) == 1 and bool(REVIEW_ENDPOINT.match(positional[0]))


def _segments(command: str) -> list[str]:
    """The commands of a chain, split at unquoted `;`, `&`, `|` and newlines outside `$(...)` and parentheses."""
    pieces, start, depth = [], 0, 0
    for match in SEGMENT_TOKEN.finditer(command):
        token = match.group()
        if token in ("$(", "("):
            depth += 1
        elif token == ")" and depth:
            depth -= 1
        elif token in (";", "&", "|", "\n") and not depth:
            pieces.append(command[start:match.start()])
            start = match.end()
    return [piece for piece in pieces + [command[start:]] if piece.strip(_SHELL_WS)]


def _writes_description(segment: str, command: str) -> bool:
    """Whether one command of a chain gets the rule: a `gh pr create`, a `gh pr edit` with a body flag, or a `gh api`
    write to a pull request that sends a body. Review replies, review comments, reviewer requests, `gh pr comment`
    and reads do not."""
    text = segment.strip(_SHELL_WS)
    if _review_call(OUTPUT_REDIRECT.sub("", text)):
        return False
    match = PR_COMMAND.search(text)
    api = API_COMMAND.search(text)
    if not match and not api:
        return False
    if match and match.group("verb") == "create":
        return True
    if match:
        return any(re.search(rf"(?:^|\s){re.escape(flag)}(?:[\s=]|$)", text) for flag in BODY_FLAGS)
    return bool(re.search(r"(?:-X|--method)\s*(?:POST|PATCH)|-f\s+body=|-F\s+body=|--field\s+body=|--raw-field\s+body=", text)
                and re.search(r"\bbody\b", command))  # as in the rule: a piped heredoc may hold the body


def decide(command: str, cwd: Path, argv: list[str] | None = None) -> str | None:
    """The reason to block, or None to allow. `argv` is the command as an argument list, when the tool sent one."""
    if _review_call(command):
        return None
    if argv is None and not any(_writes_description(segment, command) for segment in _segments(command)):
        return None  # only review traffic, comments and reads
    reason = _rule(command, cwd, argv)
    if reason and API_COMMAND.search(command) and re.search(r"/pulls/[^/\s]+/", command):
        reason += REPLY_HINT
    return reason


def _rule(command: str, cwd: Path, argv: list[str] | None = None) -> str | None:
    """The 0.4.2 rule, unchanged."""
    match = PR_COMMAND.search(command)
    api = API_COMMAND.search(command)
    if not match and not api:
        return None
    if api and not re.search(r"(?:-X|--method)\s*(?:POST|PATCH)|-f\s+body=|-F\s+body=|--field\s+body=|--raw-field\s+body=", command):
        return None
    if match and match.group("verb") == "edit" and not any(re.search(rf"(?:^|\s){re.escape(flag)}(?:[\s=]|$)", command) for flag in BODY_FLAGS):
        return None
    if api and not re.search(r"\bbody\b", command):
        return None
    first = min([found.start() for found in (match, api) if found])
    linear_ok, linear_targets = _eval_linear_segments(command, cwd) if argv is None else (False, [])
    directory = linear_targets[0][2] if (linear_ok and linear_targets) else _directory(command, cwd)
    if not _is_diversio(command, directory):
        return None
    # A heredoc body (`--body "$(cat <<'EOF' ...)"`, or `cat > body.md <<'EOF'` before the call) puts the body's lines in
    # the command text, so a link or a declaration line anywhere in it counts. So does a declaration that `printf` or
    # `echo` writes before the gh call.
    if LINK.search(command) or DECLARATION.search(command) or WRITTEN_DECLARATION.search(command[:first]):
        return None
    unreadable: list[tuple[str, Path]] = []
    if linear_ok and linear_targets:
        # Evaluate every body-writing `gh` segment independently against its own exact linear variable & cwd state,
        # falling back across `_directories` (0.5.1/0.5.2 compatibility) while keeping exact `seg_vars`.
        fallback_dirs = _directories(command, cwd)
        for seg_text, seg_vars, seg_dir in linear_targets:
            candidate_dirs = [seg_dir] + [d for d in fallback_dirs if d != seg_dir]
            seg_unreadable: list[tuple[str, Path]] = []
            matched = False
            for idx, candidate in enumerate(candidate_dirs):
                missing: list[tuple[str, Path]] = []
                # Only apply tracked `seg_vars` in the exact tracked `seg_dir`; fallback dirs preserve 0.5.1/0.5.2 literal behavior only.
                bodies = _bodies(seg_text, candidate, None, missing, seg_vars if idx == 0 else None)
                if not missing and bodies and all(has_transcript(text) for text in bodies):
                    matched = True
                    break
                if not idx:
                    seg_unreadable = missing
            if not matched:
                if seg_unreadable:
                    name, path = seg_unreadable[0]
                    return UNREADABLE.format(name=name, path=path, cwd=cwd)
                return MESSAGE.format(script=Path(__file__).resolve().parent / "agent_session.py")
        return None
    fallback_dirs = _directories(command, cwd)
    if argv is None:
        sub_targets = _body_writing_subsegments(command)
        if sub_targets:
            for seg_text in sub_targets:
                seg_unreadable: list[tuple[str, Path]] = []
                matched = False
                for idx, candidate in enumerate(fallback_dirs):
                    missing = []
                    bodies = _bodies(seg_text, candidate, None, missing, None)
                    if not missing and bodies and all(has_transcript(text) for text in bodies):
                        matched = True
                        break
                    if not idx:
                        seg_unreadable = missing
                if not matched:
                    if seg_unreadable:
                        name, path = seg_unreadable[0]
                        return UNREADABLE.format(name=name, path=path, cwd=cwd)
                    return MESSAGE.format(script=Path(__file__).resolve().parent / "agent_session.py")
            return None
    for index, candidate in enumerate(fallback_dirs):
        missing = []
        if any(has_transcript(text) for text in _bodies(command, candidate, argv, missing, None)):
            return None
        if not index:
            unreadable = missing  # report paths from the most likely directory
    if unreadable:
        name, path = unreadable[0]
        return UNREADABLE.format(name=name, path=path, cwd=cwd)
    return MESSAGE.format(script=Path(__file__).resolve().parent / "agent_session.py")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool_input = payload.get("tool_input") or {}
    # Claude Code's Bash sends `command`; Codex's exec_command sends `cmd`, its shell tool an argv list.
    command = (tool_input.get("command") or tool_input.get("cmd")) if isinstance(tool_input, dict) else None
    argv = None
    if isinstance(command, list):
        argv = [str(part) for part in command]
        # A shell's -c payload is itself a command line; anything else keeps its argument boundaries.
        if len(argv) >= 3 and Path(argv[0]).name in ("sh", "bash", "zsh") and argv[1] in ("-c", "-lc"):
            command, argv = argv[2], None
        else:
            command = shlex.join(argv)
    if not isinstance(command, str):
        return 0
    reason = decide(command, Path(payload.get("cwd") or ".").expanduser(), argv)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

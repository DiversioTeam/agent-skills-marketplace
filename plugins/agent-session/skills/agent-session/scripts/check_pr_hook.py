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
WORD = re.compile(r"""(?:[^\s'"\\]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+""", re.DOTALL)
PART = re.compile(r"""'([^']*)'|"((?:[^"\\]|\\.)*)"|\\(.)|([^\s'"\\]+)""", re.DOTALL)
SPACE = re.compile(r"[ \t]*")
GH_API_START = re.compile(r"[ \t]*gh[ \t]+api[ \t]")
# A literal `cd DIR` or `pushd DIR`, which moves where a relative --body-file is read from.
CD = re.compile(r"""(?:^|[;&|(\n])[ \t]*(?:cd|pushd)[ \t]+(?P<dir>(?:[^\s'"\\;&|()]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+)"""
                r"""[ \t]*(?=$|[;&|)\n])""")
# The `cd DIR &&` or `cd DIR;` steps a command starts with, one after another.
LEADING_CD = re.compile(r"""[ \t]*cd[ \t]+(?P<dir>(?:[^\s'"\\;&|()]|'[^']*'|"(?:[^"\\]|\\.)*"|\\.)+)[ \t]*(?:&&|;)""")
# A declaration that `printf` or `echo` writes to the body file earlier in the same command follows a quote or a `\n`.
WRITTEN_DECLARATION = re.compile(r"""(?:^|['"]|\\n)[ \t]*(?:[-*][ \t]*)?No agent session:[ \t]*[^\s'"\\][^\n'"]{2,}""",
                                 re.MULTILINE | re.IGNORECASE)
# The pieces that decide where one command in a chain ends: quoted spans, escapes, `$(`, parentheses, descriptor
# duplications such as `2>&1`, and the operators themselves.
SEGMENT_TOKEN = re.compile(r"""'[^']*'?|"(?:[^"\\]|\\.)*"?|\\.|\$\(|`[^`]*`?|[^'"\\$`;&|\n()]+|(?<=[<>])&[0-9-]*|&>>?|.""",
                           re.DOTALL)
# A redirection of a call's own output, which does not change what the call sends.
OUTPUT_REDIRECT = re.compile(r"""[ \t]+(?:[0-9]*>>?|&>>?)[ \t]*(?:&[0-9-]+|[^\s;&|<>'"`$()]+)""")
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


# A literal shell variable assignment word (`VAR=value`, where `VAR` is a valid identifier).
ASSIGN_WORD = re.compile(r"^(?P<name>[A-Za-z_][A-Za-z0-9_]*)=(?P<raw>.*)$")
ANY_MUTATION = re.compile(r"^(?P<name>[A-Za-z_][A-Za-z0-9_]*)(?:\+?=)")
VAR_REF = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)")
HEREDOC_START = re.compile(r"(?<!<)<<(?!<)-?\s*(?:'([^']+)'|\"([^\"]+)\"|([^\s;&|<>'\"]+))")
SAFE_ENV_VARS = ("HOME", "TMPDIR")


def _safe_expanduser(raw: str) -> Path:
    """Expand `~` safely without crashing on forms like `~-` that raise RuntimeError."""
    p = Path(raw)
    try:
        return p.expanduser()
    except RuntimeError:
        return p


def _strip_comment(text: str) -> str:
    """Remove an unquoted shell `# ...` comment from a single segment."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and not in_single:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or text[idx - 1].isspace() or text[idx - 1] in ";|&(":
                return text[:idx]
    return text


def _strip_heredocs(text: str) -> str:
    """Remove heredoc body lines so assignments inside heredocs are never mistaken for shell assignments.

    Handles multiple heredocs per line, escaped delimiters (`<<\\EOF`), and ignores here-strings (`<<<`).
    """
    lines = text.splitlines(keepends=True)
    kept: list[str] = []
    pending: list[tuple[str, bool]] = []
    for line in lines:
        if pending:
            delim, strip_tabs = pending[0]
            candidate = line.rstrip("\r\n")
            if strip_tabs:
                candidate = candidate.lstrip("\t")
            if candidate == delim:
                pending.pop(0)
            continue
        kept.append(line)
        code = _strip_comment(line)
        for match in HEREDOC_START.finditer(code):
            raw_delim = match.group(1) or match.group(2) or match.group(3)
            delim = raw_delim.replace("\\", "")
            strip_tabs = match.group(0).startswith("<<-")
            pending.append((delim, strip_tabs))
    return "".join(kept)


def _expand_known_vars(value: str, variables: dict[str, str]) -> str:
    """Expand `$VAR` and `${VAR}` only when `VAR` is known; leave unknown references intact."""
    if "$" not in value or not variables:
        return value
    return VAR_REF.sub(lambda m: variables.get(m.group(1) or m.group(2), m.group(0)), value)


def _segments_with_ops(command: str) -> list[tuple[str, str]]:
    """Split a command into `(preceding_operator, segment_text)` pairs at unquoted separators."""
    pieces: list[tuple[str, str]] = []
    start, depth = 0, 0
    prev_op = ""
    i = 0
    n = len(command)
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
            # Combine `&&` and `||`
            if token in ("&", "|") and idx + 1 < len(tokens) and tokens[idx + 1].start() == end_pos and tokens[idx + 1].group() == token:
                op = token + token
                idx += 1
                end_pos = tokens[idx].end()
            seg = command[start:match.start()]
            if seg.strip():
                pieces.append((prev_op, seg))
            prev_op = op
            start = end_pos
        idx += 1
    tail = command[start:]
    if tail.strip():
        pieces.append((prev_op, tail))
    return pieces


def _invalidate_mutated_names(segment: str, variables: dict[str, str]) -> None:
    """Pop any variable names assigned, appended, declared, or read in `segment`."""
    raw_words = [m.group() for m in WORD.finditer(segment)]
    if not raw_words:
        return
    words = _words(segment) or raw_words
    head = words[0]
    if head in ("export", "declare", "typeset", "local", "readonly"):
        for w in words[1:]:
            if w.startswith("-"):
                continue
            name = w.split("=", 1)[0].rstrip("+")
            if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
                variables.pop(name, None)
        return
    if head in ("unset", "read"):
        for w in words[1:]:
            if not w.startswith("-") and re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", w):
                variables.pop(w, None)
        return
    for w in words:
        m = ANY_MUTATION.match(w)
        if m:
            variables.pop(m.group("name"), None)


def _var_assignments(command: str, limit: int) -> dict[str, str]:
    """Safe static variable map from allowlisted env vars plus unconditional top-level assignments before `limit`.

    Handles:
    - Strips heredoc bodies and unquoted `#` comments.
    - Drops any trailing env-prefix segment attached directly to `gh` (e.g. `S=/good gh pr create`).
    - Invalidates previously known variables on dynamic reassignment (`S=$(...)`), `+=`, `declare`, `read`,
      `unset`, or conditional assignments (`&&`, `||`, `|`) so stale values can never bypass the hook.
    """
    variables: dict[str, str] = {k: os.environ[k] for k in SAFE_ENV_VARS if k in os.environ}
    raw_prefix = re.sub(r"\\\r?\n", " ", command[:limit])
    prefix = _strip_heredocs(raw_prefix)
    # Strip unquoted `# ...` comments line-by-line BEFORE splitting segments while preserving trailing newlines
    # so `S=... # comment\ngh pr create` retains its newline separator.
    prefix = "".join(
        _strip_comment(line[:-1]) + "\n" if line.endswith("\n") else _strip_comment(line)
        for line in prefix.splitlines(keepends=True)
    )
    segs = _segments_with_ops(prefix)
    # If the slice right before `gh` does NOT end with a separator, the last segment is a per-command
    # env prefix on `gh` itself (e.g. `S=/good gh pr create`), NOT a persistent assignment before `gh`.
    stripped_prefix = prefix.rstrip(" \t")
    if segs and stripped_prefix and stripped_prefix[-1] not in ";|&\n(":
        segs = segs[:-1]

    for prev_op, raw_seg in segs:
        text = _strip_comment(raw_seg).strip()
        if not text or text.startswith("("):
            continue
        is_conditional = prev_op in ("&&", "||", "|")
        if is_conditional or "$(" in text or "`" in text:
            _invalidate_mutated_names(text, variables)
            continue
        words = _words(text)
        if not words:
            continue
        if words[0] == "unset":
            for name in words[1:]:
                if not name.startswith("-"):
                    variables.pop(name, None)
            continue
        raw_words = [m.group() for m in WORD.finditer(text)]
        assign_slice = words[1:] if words[0] == "export" else words
        raw_slice = raw_words[1:] if words[0] == "export" else raw_words
        if not assign_slice or len(assign_slice) != len(raw_slice):
            _invalidate_mutated_names(text, variables)
            continue
        # Persistent assignment only when EVERY word is `NAME=VALUE` (never `S=/tmp other_cmd`).
        # If any word is an append/mutation (`S+=/bad`, `declare`, `read`, etc.), invalidate mutated names.
        if not all(ASSIGN_WORD.match(w) for w in assign_slice):
            if words[0] in ("declare", "typeset", "local", "readonly", "read") or any(ANY_MUTATION.match(w) for w in assign_slice):
                _invalidate_mutated_names(text, variables)
            continue
        for word, raw_word in zip(assign_slice, raw_slice):
            m = ASSIGN_WORD.match(word)
            assert m is not None
            name, val = m.group("name"), m.group("raw")
            raw_val = raw_word.split("=", 1)[1] if "=" in raw_word else ""
            if not (raw_val.startswith("'") and raw_val.endswith("'")):
                val = _expand_known_vars(val, variables)
            if "$" in val or "`" in val:
                variables.pop(name, None)
            else:
                variables[name] = val
    return variables


def _tokens_with_expansion(command: str, variables: dict[str, str] | None = None) -> list[tuple[str, str]] | None:
    """Parse `command` into `(literal_word, var_expanded_word)` pairs, expanding `$VAR` ONLY in double-quoted
    and unquoted fragments (never inside single quotes like `'$S'/f.md` or backslash escapes like `\\$S/f.md`)."""
    out: list[tuple[str, str]] = []
    decommented = "\n".join(_strip_comment(line) for line in command.splitlines())
    for _, seg in _segments_with_ops(decommented):
        clean = seg.strip()
        if not clean:
            continue
        index = SPACE.match(clean).end()
        while index < len(clean):
            match = WORD.match(clean, index)
            if not match:
                return None
            raw = match.group()
            lit_pieces = []
            exp_pieces = []
            for single, double, escaped, plain in PART.findall(raw):
                if double:
                    unesc = re.sub(r'\\([\\"])', r"\1", double)
                    lit_pieces.append(unesc)
                    if variables:
                        # Respect escaped `\$` inside double quotes by expanding only unescaped `$VAR`/`${VAR}`.
                        exp_pieces.append(re.sub(
                            r'(?<!\\)(?:\\\\)*(\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*))',
                            lambda m: m.group(0)[:-len(m.group(1))] + variables.get(m.group(2) or m.group(3), m.group(1)),
                            unesc,
                        ).replace(r"\$", "$"))
                    else:
                        exp_pieces.append(unesc.replace(r"\$", "$"))
                elif single:
                    lit_pieces.append(single)
                    exp_pieces.append(single)
                elif escaped:
                    lit_pieces.append(escaped)
                    exp_pieces.append(escaped)
                else:
                    lit_pieces.append(plain)
                    exp_pieces.append(_expand_known_vars(plain, variables) if variables else plain)
            out.append(("".join(lit_pieces), "".join(exp_pieces)))
            index = SPACE.match(clean, match.end()).end()
    return out


def _bodies(command: str, cwd: Path, argv: list[str] | None = None,
            unreadable: list[tuple[str, Path]] | None = None,
            variables: dict[str, str] | None = None) -> list[str]:
    """The PR body texts a command passes: inline `--body`/`-b` values (and `body=` API fields) and `--body-file` contents.
    An argv list keeps its own argument boundaries. Body files that cannot be read are added to `unreadable`."""
    if argv is not None:
        token_pairs: list[tuple[str, str]] = [(tok, tok) for tok in argv]
    else:
        parsed = _tokens_with_expansion(command, variables)
        if parsed is not None:
            token_pairs = parsed
        else:
            try:
                token_pairs = [(tok, tok) for tok in shlex.split(command, posix=True)]
            except ValueError:
                return []
    tokens = [t for t, _ in token_pairs]
    texts = []
    for index, (token, exp_token) in enumerate(token_pairs):
        following = tokens[index + 1] if index + 1 < len(tokens) else None
        following_exp = token_pairs[index + 1][1] if index + 1 < len(token_pairs) else None
        if token in ("--body", "-b") and following is not None:
            texts.append(following)
        elif token.startswith("--body="):
            texts.append(token.split("=", 1)[1])
        elif token.startswith("body=") and index and tokens[index - 1] in ("-f", "-F", "--field", "--raw-field"):
            body_val = token.split("=", 1)[1]
            if tokens[index - 1] in ("-F", "--field") and body_val.startswith("@") and body_val != "@-":
                file_ref = body_val[1:]
                exp_val = exp_token.split("=", 1)[1] if "=" in exp_token else body_val
                resolved_ref = exp_val[1:] if exp_val.startswith("@") else file_ref
                path = cwd / _safe_expanduser(resolved_ref)
                try:
                    texts.append(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    if unreadable is not None:
                        unreadable.append((file_ref, path))
            else:
                texts.append(body_val)
        file = following if token in ("--body-file", "-F") and following and not following.startswith("body=") else (
            token.split("=", 1)[1] if token.startswith("--body-file=") else None)
        resolved_file = following_exp if token in ("--body-file", "-F") else (
            exp_token.split("=", 1)[1] if exp_token.startswith("--body-file=") else file)
        if file and file != "-":
            path = cwd / _safe_expanduser(resolved_file or file)
            try:
                texts.append(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):  # missing, or not UTF-8 (UnicodeDecodeError)
                if unreadable is not None:
                    unreadable.append((file, path))
    return texts


def _directory(command: str, cwd: Path, variables: dict[str, str] | None = None) -> Path:
    """Where the gh call runs: the session directory, changed by each literal `cd DIR` before the first gh call.

    Evaluates variable assignments in execution order up to each `cd` so later reassignments do not rewrite earlier `cd`s.
    """
    first = min([match.start() for match in (PR_COMMAND.search(command), API_COMMAND.search(command)) if match] or [0])
    directory = cwd
    for match in CD.finditer(command, 0, first):
        raw_dir = match.group("dir")
        words = _words(raw_dir)
        if not words or len(words) != 1 or "`" in words[0] or words[0] == "-":
            continue
        target = words[0]
        if "$" in target and not (raw_dir.startswith("'") and raw_dir.endswith("'")):
            cd_limit = match.start() + (1 if command[match.start()] in ";|&\n(" else 0)
            local_vars = _var_assignments(command, cd_limit) if variables is not None else {}
            target = _expand_known_vars(target, local_vars)
        if "$" in target:
            continue
        directory = directory / _safe_expanduser(target)
    return directory


def _directories(command: str, cwd: Path, variables: dict[str, str] | None = None) -> list[Path]:
    """Where a relative body file may be read from, most likely first: after every literal `cd` before the gh call
    (0.5.2), after only the leading `cd DIR &&` or `cd DIR;` steps of the command, and the session directory (0.5.1).
    A shell scan cannot tell which `cd`s reach the call (subshells, comments, heredocs), so the hook accepts a body file
    found in any of them rather than block a command an earlier version allows."""
    leading, position = cwd, 0
    while match := LEADING_CD.match(command, position):
        raw_dir = match.group("dir")
        words = _words(raw_dir)
        if not words or len(words) != 1 or "`" in words[0] or words[0] == "-":
            break
        target = words[0]
        if "$" in target and not (raw_dir.startswith("'") and raw_dir.endswith("'")):
            cd_limit = match.start() + (1 if command[match.start()] in ";|&\n(" else 0)
            local_vars = _var_assignments(command, cd_limit) if variables is not None else {}
            target = _expand_known_vars(target, local_vars)
        if "$" in target:
            break
        leading, position = leading / _safe_expanduser(target), match.end()
    found: list[Path] = []
    for directory in (_directory(command, cwd, variables), leading, cwd):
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
    return [piece for piece in pieces + [command[start:]] if piece.strip()]


def _writes_description(segment: str, command: str) -> bool:
    """Whether one command of a chain gets the rule: a `gh pr create`, a `gh pr edit` with a body flag, or a `gh api`
    write to a pull request that sends a body. Review replies, review comments, reviewer requests, `gh pr comment`
    and reads do not."""
    text = segment.strip()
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
    variables = _var_assignments(command, first) if argv is None else None
    directory = _directory(command, cwd, variables)
    if not _is_diversio(command, directory):
        return None
    # A heredoc body (`--body "$(cat <<'EOF' ...)"`, or `cat > body.md <<'EOF'` before the call) puts the body's lines in
    # the command text, so a link or a declaration line anywhere in it counts. So does a declaration that `printf` or
    # `echo` writes before the gh call.
    if LINK.search(command) or DECLARATION.search(command) or WRITTEN_DECLARATION.search(command[:first]):
        return None
    unreadable: list[tuple[str, Path]] = []
    for index, candidate in enumerate(_directories(command, cwd, variables)):
        missing: list[tuple[str, Path]] = []
        if any(has_transcript(text) for text in _bodies(command, candidate, argv, missing, variables)):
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

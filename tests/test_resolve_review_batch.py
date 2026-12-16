from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
import unittest
from unittest.mock import patch


MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "plugins"
    / "monolith-review-orchestrator"
    / "skills"
    / "monolith-review-orchestrator"
    / "scripts"
    / "resolve_review_batch.py"
)


def build_fake_click() -> ModuleType:
    fake_click = ModuleType("click")

    class FakeClickException(Exception):
        pass

    def fake_command(*_args: object, **_kwargs: object):
        def decorator(function: object) -> object:
            return function

        return decorator

    def fake_option(*_args: object, **_kwargs: object):
        def decorator(function: object) -> object:
            return function

        return decorator

    def fake_echo(*_args: object, **_kwargs: object) -> None:
        return None

    def fake_path(*_args: object, **_kwargs: object) -> object:
        return object()

    fake_click.ClickException = FakeClickException
    fake_click.command = fake_command
    fake_click.option = fake_option
    fake_click.echo = fake_echo
    fake_click.Path = fake_path
    return fake_click


def load_module_under_test() -> object:
    spec = importlib.util.spec_from_file_location("resolve_review_batch", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module from {MODULE_PATH}")

    module = importlib.util.module_from_spec(spec)
    with patch.dict(
        sys.modules,
        {"click": build_fake_click(), spec.name: module},
        clear=False,
    ):
        spec.loader.exec_module(module)
    return module


RESOLVE_REVIEW_BATCH = load_module_under_test()


class ResolveReviewBatchTests(unittest.TestCase):
    def test_parse_pr_url_maps_known_repositories(self) -> None:
        cases = [
            (
                "https://github.com/DiversioTeam/monolith/pull/123",
                "mono",
                None,
                "mono123",
            ),
            (
                "https://github.com/DiversioTeam/Django4Lyfe/pull/2836",
                "bk",
                "backend",
                "bk2836",
            ),
            (
                "https://github.com/DiversioTeam/agent-skills-marketplace/pull/59",
                "asm",
                "agent-skills-marketplace",
                "asm59",
            ),
            (
                "https://github.com/DiversioTeam/terraform-modules/pull/42",
                "tfm",
                "terraform-modules",
                "tfm42",
            ),
        ]
        for url, alias, submodule_path, entry_key in cases:
            with self.subTest(url=url):
                payload = RESOLVE_REVIEW_BATCH.parse_pr_url(url)
                self.assertEqual(payload["alias"], alias)
                self.assertEqual(payload["submodule_path"], submodule_path)
                self.assertEqual(payload["entry_key"], entry_key)

    def test_main_applies_review_and_worktree_roots(self) -> None:
        monolith_root = Path("/tmp/monolith-root").resolve()
        review_root = Path("/tmp/review-root").resolve()
        worktree_root = Path("/tmp/worktree-root").resolve()
        pr_urls = ("https://github.com/DiversioTeam/monolith/pull/123",)
        emitted: list[str] = []

        with (
            patch.object(
                RESOLVE_REVIEW_BATCH,
                "validate_monolith_root",
                return_value=monolith_root,
            ),
            patch.object(
                RESOLVE_REVIEW_BATCH.click,
                "echo",
                side_effect=emitted.append,
            ),
        ):
            RESOLVE_REVIEW_BATCH.main(
                monolith_root=monolith_root,
                pr_urls=pr_urls,
                review_root=review_root,
                worktree_root=worktree_root,
            )

        self.assertEqual(len(emitted), 1)
        payload = json.loads(emitted[0])
        self.assertEqual(payload["batch_key"], "mono123")
        self.assertEqual(payload["monolith_root"], str(monolith_root))
        self.assertEqual(
            payload["worktree_path"],
            str(worktree_root / "monolith-review-mono123"),
        )
        self.assertEqual(payload["review_dir"], str(review_root / "mono123"))
        self.assertEqual(
            payload["artifact_path"],
            str(review_root / "mono123" / "review-mono123.md"),
        )
        self.assertEqual(
            payload["state_path"],
            str(review_root / "mono123" / ".state" / "review-mono123.json"),
        )


if __name__ == "__main__":
    unittest.main()

"""claude_search evidence: `claude -p` + WebSearch, answer text and its source URLs."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import collect_company_evidence as cce  # noqa: E402


def test_call_claude_search_parses_answer_and_urls(tmp_path, monkeypatch):
    answer = "Acme runs in Berlin (https://acme.org/about).\n\nSources:\nhttps://acme.org/about\nhttps://jobs.acme.org/x."
    fake = tmp_path / "claude"
    fake.write_text(
        "#!/usr/bin/env python3\nimport json, os, sys\n"
        # the child env must not carry an API key: the call runs on the Claude plan
        "assert 'ANTHROPIC_API_KEY' not in os.environ\n"
        "assert 'WebSearch' in sys.argv\n"
        "assert '--restricted' in sys.argv and os.listdir('.') == []\n"
        f"print(json.dumps({{'is_error': False, 'result': {json.dumps(answer)}}}))\n"
    )
    fake.chmod(0o755)
    monkeypatch.setenv("NIGHTLY_CLAUDE_BIN", str(fake))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")

    text, cites, model = cce._call_claude_search("Acme", "Profile Acme")

    assert text == answer
    assert cites == ["https://acme.org/about", "https://jobs.acme.org/x"]
    assert model.startswith("claude-")
    assert "perplexity" not in cce._COLLECTORS and "claude_search" in cce._COLLECTORS

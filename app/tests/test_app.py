import pathlib, sys, textwrap

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "app"))

from vlog_agent import config, cli  # noqa: E402
from vlog_agent.backends import Backend  # noqa: E402


def write_cfg(tmp, body):
    (tmp / "vlog.config.yaml").write_text(textwrap.dedent(body), encoding="utf-8")


def test_placeholders_block_start(tmp_path):
    write_cfg(tmp_path, "creator:\n  name: <CREATOR_NAME>\n")
    try:
        config.load(tmp_path)
    except config.ConfigError as e:
        assert "creator.name" in str(e)
    else:
        raise AssertionError("placeholders must stop the app")


def test_template_is_all_placeholders():
    import yaml
    t = yaml.safe_load((ROOT / "skills/travel-vlog-editor/assets/vlog.config.example.yaml").read_text())
    assert config.find_placeholders(t), "template should contain placeholders"


def test_local_backend_maps_every_alias():
    env = Backend("ollama", model="qwen3-coder").env()
    assert env["ANTHROPIC_BASE_URL"] == "http://localhost:11434"
    for k in ("ANTHROPIC_DEFAULT_OPUS_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL"):
        assert env[k] == "qwen3-coder"
    assert env["ANTHROPIC_API_KEY"] == ""
    assert Backend().env() == {}


def test_dry_run(tmp_path, capsys):
    write_cfg(tmp_path, f"""
        creator: {{name: Sam}}
        working_dir: {tmp_path.as_posix()}/work
        tools: {{dir: {tmp_path.as_posix()}/tools}}
        agent: {{backend: lmstudio, model: gpt-oss-20b}}
    """)
    assert cli.main(["edit", "3", "--project", str(tmp_path), "--plugin-dir", str(ROOT), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "lmstudio at http://localhost:1234" in out and "/vlog-editor-agent:edit-episode 3" in out

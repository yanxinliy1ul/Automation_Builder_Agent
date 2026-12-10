import httpx
import pytest

from n8n_builder_agent import credentials
from n8n_builder_agent.n8n_client import N8nClient, N8nError, normalize_base_url
from n8n_builder_agent.onboarding import REDACTED, extract_connection
from n8n_builder_agent.skills import SkillLibrary
from n8n_builder_agent.validation import validate_workflow

from conftest import API_KEY, VALID_WORKFLOW


def test_extract_and_redact_jwt_key():
    e = extract_connection(f"my n8n is https://n8n.example.com/home/workflows and key {API_KEY}")
    assert e.url == "https://n8n.example.com/home/workflows"
    assert e.api_key == API_KEY
    assert API_KEY not in e.text and REDACTED in e.text


def test_plain_text_has_no_key():
    e = extract_connection("I want to sort tender e-mails every morning into SharePoint folders")
    assert e.api_key is None and e.url is None


@pytest.mark.parametrize("raw, expected", [
    ("https://n8n.example.com/home/workflows", "https://n8n.example.com"),
    ("https://n8n.example.com/workflow/abc123", "https://n8n.example.com"),
    ("https://host.example.com/n8n/home/credentials", "https://host.example.com/n8n"),
    ("https://n8n.example.com/", "https://n8n.example.com"),
])
def test_normalize_base_url(raw, expected):
    assert normalize_base_url(raw) == expected


def test_allowlist_and_https_enforced():
    with pytest.raises(N8nError):
        normalize_base_url("https://evil.example.org", allowed_hosts=("corp-cloud.com",))
    assert normalize_base_url("https://team.corp-cloud.com/home", allowed_hosts=("corp-cloud.com",))
    with pytest.raises(N8nError):
        normalize_base_url("http://localhost:5678")
    assert normalize_base_url("http://localhost:5678", allow_http=True) == "http://localhost:5678"


def test_client_sends_key_and_hides_it_in_errors(fake_n8n):
    client = fake_n8n.factory("https://n8n.example.com", "wrong-key")
    with pytest.raises(N8nError) as err:
        client.list_workflows()
    assert "401" in str(err.value) and "wrong-key" not in str(err.value)
    assert "wrong-key" not in repr(client)


def test_create_sends_only_writable_fields(fake_n8n):
    client = fake_n8n.factory("https://n8n.example.com", API_KEY)
    client.create_workflow({**VALID_WORKFLOW, "active": True, "tags": ["x"]})
    import json
    body = json.loads(fake_n8n.requests[-1].content)
    assert set(body) == {"name", "nodes", "connections", "settings"}


def test_validation_accepts_valid_and_rejects_broken():
    assert validate_workflow(VALID_WORKFLOW) == []
    broken = {**VALID_WORKFLOW, "connections": {"Every morning": {"main": [[{"node": "Ghost"}]]}}}
    assert any("Ghost" in p for p in validate_workflow(broken))
    no_trigger = {**VALID_WORKFLOW, "nodes": VALID_WORKFLOW["nodes"][1:], "connections": {}}
    assert any("trigger" in p for p in validate_workflow(no_trigger))


def test_validation_flags_literal_secrets():
    wf = {**VALID_WORKFLOW, "nodes": [dict(VALID_WORKFLOW["nodes"][0]),
                                       {**VALID_WORKFLOW["nodes"][1], "parameters": {"apiKey": "abcd1234efgh"}}]}
    assert any("secret" in p for p in validate_workflow(wf))


def test_skill_library(settings):
    lib = SkillLibrary(settings.skills_dir, settings.templates_dir)
    assert "enterprise-architecture" in lib.skills and "using-n8n-skills-official" in lib.skills
    assert "references/design-principles.md" in lib.files("enterprise-architecture")
    assert "task-card" in lib.template_names()
    with pytest.raises(FileNotFoundError):
        lib.read("enterprise-architecture", "../../pyproject.toml")


def test_credential_guide_never_asks_for_secret_in_chat():
    guide = credentials.setup_guide("databricks", "https://n8n.example.com", "Databricks - finance")
    assert "https://n8n.example.com/home/credentials" in guide
    assert "Databricks - finance" in guide and "Never paste the secret" in guide
    assert credentials.find("SharePoint")[1]["auth"] == "oauth2"
    assert "No guide" in credentials.setup_guide("unknown-system-xyz", "https://x", "n")


def test_environments_production_is_blocked_dev_is_recognised():
    from n8n_builder_agent import environments

    dev = environments.check_buildable("https://i1-d.n8n.bosch.com")
    assert dev["environment"] == "Development"
    assert environments.check_buildable("https://i1-s.n8n.bosch.com")["environment"] == "Sandbox"
    with pytest.raises(N8nError) as err:
        environments.check_buildable("https://i1.n8n.bosch.com")
    assert "Production" in str(err.value) and "i1-d.n8n.bosch.com" in str(err.value)
    assert environments.check_buildable("https://n8n.example.com")["environment"] == "unknown"


def test_credentials_403_falls_back_to_not_supported():
    from n8n_builder_agent.n8n_client import NotSupported

    client = N8nClient("https://n8n.example.com", "k",
                       transport=httpx.MockTransport(lambda r: httpx.Response(403, json={"message": "Forbidden"})))
    with pytest.raises(NotSupported):
        client.list_credentials()
    with pytest.raises(N8nError):  # other 403s stay errors
        client.list_workflows()


def test_phase_prompts_load_research_artifacts(settings):
    from n8n_builder_agent.prompts import system_prompt

    lib = SkillLibrary(settings.skills_dir, settings.templates_dir)
    understand = system_prompt({"phase": "understand"}, lib)
    build = system_prompt({"phase": "build"}, lib)
    assert "Enablement Framework" in understand and "DP11 Separated" not in understand
    for marker in ("Reference Architecture for Enterprise Agentic AI Workflows",
                   "DP11 Separated, access-bounded integration", "references/architecture-checklist.md"):
        assert marker in build


def test_specify_prompt_loads_architecture_and_principles(settings):
    from n8n_builder_agent.prompts import system_prompt

    specify = system_prompt({"phase": "specify"}, SkillLibrary(settings.skills_dir, settings.templates_dir))
    for marker in ("Enablement Framework", "Reference Architecture for Enterprise Agentic AI Workflows",
                   "DP11 Separated, access-bounded integration"):
        assert marker in specify

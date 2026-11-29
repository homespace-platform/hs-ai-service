from pathlib import Path

import yaml

from homespace_ai.core.config import Settings


def test_production_compose_forwards_all_runtime_settings_without_public_ports():
    path = Path(__file__).resolve().parents[2] / "compose.production.yml"
    compose = yaml.safe_load(path.read_text(encoding="utf-8"))
    aliases = {field.alias for field in Settings.model_fields.values() if field.alias}

    for service in compose["services"].values():
        assert aliases <= service["environment"].keys()
        for key, value in service["environment"].items():
            assert value.startswith("${" + key + "?") or value.startswith("${" + key + ":?")
        assert "ports" not in service
        assert "network_mode" not in service

    assert compose["networks"]["default"] == {"external": True, "name": "hs-network"}
    services = compose["services"]
    assert services["hs-ai-migrate"]["restart"] == "no"
    assert services["hs-ai-service"]["depends_on"]["hs-ai-migrate"]["condition"] == "service_completed_successfully"
    assert services["hs-ai-worker"]["depends_on"]["hs-ai-service"]["condition"] == "service_healthy"
    assert services["hs-ai-service"]["volumes"] == services["hs-ai-worker"]["volumes"]

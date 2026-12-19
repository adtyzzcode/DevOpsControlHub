from src.hub import MODULES

def test_registry_has_five_modules():
    assert len(MODULES) == 5
    expected = {"WinAuditCLI", "PyPS-ETL", "WinDev-Bootstrap", "APISentinel", "InfraDriftGuard"}
    assert {m["name"] for m in MODULES.values()} == expected

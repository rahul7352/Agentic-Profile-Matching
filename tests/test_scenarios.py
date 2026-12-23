import pytest
from run_scenarios import run
from scenarios import SCENARIOS


@pytest.mark.parametrize("sc", SCENARIOS, ids=[s["name"] for s in SCENARIOS])
def test_conversation_flow(sc):
    assert run(sc, write=False) == len(sc["turns"])

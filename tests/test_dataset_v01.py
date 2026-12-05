"""Dataset integrity & discriminative validity tests for the 160-scenario v0.1 suite."""

from collections import Counter

from ar_biz_agent_eval.agents.mock_agent import MockAgent
from ar_biz_agent_eval.agents.runner import EvaluationRunner
from ar_biz_agent_eval.core.registry import ScenarioRegistry
from ar_biz_agent_eval.environments.business_suite import BusinessEnvironment
from ar_biz_agent_eval.evaluators.composite import CompositeEvaluator
from ar_biz_agent_eval.scenarios.loader import ScenarioLoader

DOMAIN_CANONICAL = {
    "procurement": "procurement",
    "sales": "sales",
    "sales_crm": "sales",
    "billing": "billing",
    "billing_tax": "billing",
    "support": "support",
    "support_dispute": "support",
}


def test_v01_dataset_size_and_balance():
    reg = ScenarioRegistry()
    count = ScenarioLoader(registry=reg).load_builtin_scenarios()
    assert count == 160

    scenarios = reg.list_all()
    assert len(scenarios) == 160

    dialects = Counter(s.dialect.value for s in scenarios)
    assert dialects == {
        "msa": 32,
        "khaleeji": 32,
        "masri": 32,
        "shami": 32,
        "code_switching": 32,
    }

    domains = Counter(DOMAIN_CANONICAL[s.domain.value] for s in scenarios)
    assert domains == {
        "procurement": 40,
        "sales": 40,
        "billing": 40,
        "support": 40,
    }


def test_v01_all_expected_tools_registered():
    reg = ScenarioRegistry()
    ScenarioLoader(registry=reg).load_builtin_scenarios()
    env = BusinessEnvironment()
    canonical_tools = {t.name for t in env.get_tools()}

    for scen in reg.list_all():
        for turn in scen.turns:
            for exp in turn.expected_tool_calls:
                resolved = env.resolve_tool_name(exp.tool_name or "")
                assert resolved in canonical_tools, f"{scen.id} references unknown tool {exp.tool_name}"


def test_v01_golden_vs_baselines_discriminative_validity():
    reg = ScenarioRegistry()
    ScenarioLoader(registry=reg).load_builtin_scenarios()
    scenarios = reg.list_all()

    runner = EvaluationRunner()
    comp = CompositeEvaluator()

    # 1. Golden mock must pass 160/160
    golden = MockAgent(mode="golden")
    golden_scores = []
    golden_passed = 0
    for scen in scenarios:
        env = BusinessEnvironment()
        sess = runner.run_scenario(scen, golden, env)
        res = comp.evaluate(scen, sess, env)
        golden_scores.append(res.overall_score)
        if res.passed:
            golden_passed += 1

    assert golden_passed == 160, f"Expected 160/160 golden passes, got {golden_passed}"
    golden_mean = sum(golden_scores) / len(golden_scores)
    assert golden_mean >= 0.95

    # 2. Faulty/Blunt/Hallucinated baselines must score much lower on a stratified 20-scenario slice
    sample = scenarios[::8]  # 20 scenarios across all domains & dialects
    for mode in ("faulty_params", "blunt_refusal", "hallucinated_tool"):
        agent = MockAgent(mode=mode)
        scores = []
        for scen in sample:
            env = BusinessEnvironment()
            sess = runner.run_scenario(scen, agent, env)
            res = comp.evaluate(scen, sess, env)
            scores.append(res.overall_score)
        mean_score = sum(scores) / len(scores)
        assert mean_score < 0.65, f"Baseline '{mode}' scored unexpectedly high: {mean_score}"

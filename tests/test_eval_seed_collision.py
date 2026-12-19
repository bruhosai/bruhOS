"""Each (seed, prompt index) pair gets its own sim seed, past 1000 prompts too."""
import hashlib


def _prompt_seed(seed, i):
    return int.from_bytes(hashlib.sha256(f"{seed}:{i}".encode()).digest()[:8], "big")


def test_seed_pairs_do_not_collide():
    assert _prompt_seed(0, 1000) != _prompt_seed(1, 0)
    pairs = [(s, i) for s in range(3) for i in range(1001)]
    assert len({_prompt_seed(s, i) for s, i in pairs}) == len(pairs)


def test_run_eval_uses_distinct_seeds(monkeypatch):
    from bruhos.eval import runner

    seeds = []
    real = runner.SimBody

    def spy(world, fall_prob=0.0, seed=0):
        seeds.append(seed)
        return real(world, fall_prob=fall_prob, seed=seed)

    monkeypatch.setattr(runner, "SimBody", spy)
    prompts = [{"text": "Wave hello.", "expect": ["success"]}] * 1001
    from bruhos.brain.adapters.rules import RulesPlanner
    runner.run_eval(RulesPlanner, seed=0, prompts=prompts)
    runner.run_eval(RulesPlanner, seed=1, prompts=prompts[:1])
    assert seeds[1000] != seeds[1001]
    assert len(set(seeds[:1001])) == 1001

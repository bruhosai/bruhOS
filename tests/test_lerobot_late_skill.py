"""A skill registered after lerobot import still exports its real index."""
from bruhos.schemas import Episode, Step
from bruhos.skills import registry
from bruhos.trace.lerobot import to_lerobot_frames


def test_late_registered_skill_index():
    name = "zz_late_skill"
    registry.SKILLS[name] = registry.SkillSpec(name, "late")
    try:
        ep = Episode(episode_id="e", instruction="x", brain="b", body="sim",
                     started_at=0.0, success=True,
                     steps=[Step(index=0, t=0.0, kind="skill",
                                 call={"skill": name, "args": {}},
                                 outcome={"status": "ok"}, obs_before={})])
        frames = to_lerobot_frames(ep)
        assert frames[0]["action"][0] == float(sorted(registry.SKILLS).index(name))
        assert frames[0]["action"][0] >= 0
    finally:
        registry.SKILLS.pop(name, None)

"""Reloading the registry must not silently empty the skill whitelist.

``registry.py`` registers the v0.1 whitelist by importing ``builtin`` at the
bottom of the module. On ``importlib.reload(registry)`` the module body
re-runs and resets ``SKILLS``/``_IMPL``, but ``builtin`` is already in
``sys.modules``, so the import is a no-op and its ``@skill`` registrations
never re-run: every skill, including ``stop``, then validates as
"unregistered" and ``CATALOG`` is empty.
"""

import subprocess
import sys
import textwrap


def test_reloading_registry_repopulates_the_whitelist():
    code = textwrap.dedent(
        """
        import importlib

        import bruhos.skills.registry as registry
        from bruhos.schemas import SkillCall

        assert len(registry.SKILLS) == 10
        importlib.reload(registry)
        assert len(registry.SKILLS) == 10, sorted(registry.SKILLS)
        assert len(registry.CATALOG) == 10
        assert registry.validate(SkillCall("wave")).skill == "wave"
        assert registry.validate(SkillCall("stop")).skill == "stop"
        assert registry.catalog_hash().startswith("sha256:")
        print("ok", len(registry.SKILLS))
        """
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "ok 10" in result.stdout

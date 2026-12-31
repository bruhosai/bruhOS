"""Canonical JSON + SHA-256 step hashes + Merkle trace_root."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any

from bruhos.schemas import Episode, Step


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def step_hash(step: Step, prev: str) -> str:
    """Each step commits to the previous one, so reordering or deleting steps changes the root."""
    return sha256_hex(prev.encode() + canonical(step.body()))


def merkle_root(leaves: list[str]) -> str:
    if not leaves:
        return sha256_hex(b"")
    level = [bytes.fromhex(h) for h in leaves]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def _seed(ep: Episode) -> str:
    """Digest of the episode header (everything but the trace_root itself).

    Commits the outcome of the run — success, end_reason, falls, recoveries, plan,
    brain/body identities — alongside the steps, so an edited header no longer verifies.
    """
    header = ep.header()
    header.pop("trace_root", None)
    return sha256_hex(canonical(header))


def _compute_step_hashes(ep: Episode) -> tuple[list[str], str]:
    seed = _seed(ep)
    prev = seed
    hashes: list[str] = []
    for step in ep.steps:
        prev = step_hash(step, prev)
        hashes.append(prev)
    merkle = merkle_root(hashes)
    return hashes, sha256_hex(bytes.fromhex(seed) + bytes.fromhex(merkle))


def seal(ep: Episode) -> str:
    """Fill step hashes and the episode trace_root. Returns trace_root.

    The step chain is seeded with the header digest and trace_root combines that
    digest with the Merkle root of the step hashes, so neither the steps nor the
    outcome header can be edited without failing verify_episode.
    """
    hashes, root = _compute_step_hashes(ep)
    for step, digest in zip(ep.steps, hashes):
        step.hash = digest
    ep.trace_root = root
    return ep.trace_root


def _matches_digest(expected: str, claimed: object) -> bool:
    return isinstance(claimed, str) and claimed.isascii() and hmac.compare_digest(expected, claimed)


def verify_episode(ep: Episode) -> bool:
    hashes, root = _compute_step_hashes(ep)
    return _matches_digest(root, ep.trace_root) and all(
        _matches_digest(digest, step.hash) for step, digest in zip(ep.steps, hashes)
    )

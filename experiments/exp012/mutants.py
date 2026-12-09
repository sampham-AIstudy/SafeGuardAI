"""Deliberately broken variants of the incremental engine. They check that the comparison can see each failure
it is meant to measure; a control that never disagrees with a broken engine measures nothing.
"""

from experiments.exp012.engine import Incremental, key_of, tag


class NoCascade(Incremental):
    """Copies below a changed mention are not rechecked: a copy keeps supporting a link after its source changed."""
    name = "mutant_no_cascade"

    def _below(self, seeds):
        return set(seeds)


class NoRetract(Incremental):
    """Old proofs are never retracted: stale links stay visible after a correction, delete or revoke."""
    name = "mutant_no_retract"

    def _retract(self, dirty, before, stats):
        return None


class CopiesIndependent(Incremental):
    """Every mention is its own root: a copy counts as independent support and does not follow its source."""
    name = "mutant_copies_independent"

    def _root(self, mid, memo, stack=()):
        record = self.current.get(mid)
        if record is None or record["access"] in self.revoked:
            return None
        return record["origin"], [tag(record)]


class IgnoreRevoke(Incremental):
    """Permission changes are ignored: links stay visible after their grant is revoked."""
    name = "mutant_ignore_revoke"

    def _seeds(self, event, stats):
        if event["op"] in ("revoke", "grant"):
            stats["noop"] = True
            return None
        return super()._seeds(event, stats)


class NewKeyOnly(Incremental):
    """A correction only looks up the new key; proofs on the old key are left in place."""
    name = "mutant_new_key_only"

    def _retract(self, dirty, before, stats):
        keys = {key_of(self.current[mid]) for mid in dirty if mid in self.current}
        for mid in dirty:
            for edge, pid in list(self.touching.get(mid, ())):
                if edge[:3] in keys:
                    super()._retract({mid}, before, stats)
                    break


MUTANTS = (NoCascade, NoRetract, CopiesIndependent, IgnoreRevoke, NewKeyOnly)

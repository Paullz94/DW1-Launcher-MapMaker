"""Private save and resume checks without any actual game data."""
import unittest

from tools.launcher.map_maker_bundle.verify_launcher_resume import check


def entries(text):
    return ["[DW1EXT]" + s for s in text.splitlines()]


SAVE = entries("""[map-resume] action=save-expansion slot=0 result=0 bytes=336 revision=4 logical=260 physical=52 exit=1 previous=7 checksum=123 fingerprint=0xa11b
[event-progress] operation=1 slot=0 result=0 ready=1 revision=5""")
PLAY = entries("""[map-bridge] logical-resume-armed logical=260 physical=52
[map-resume] action=load-resume-armed slot=0 result=0 revision=5 logical=260 physical=52 exit=1 previous=7 checksum=123 fingerprint=0xa11b
[event-progress] operation=2 slot=0 result=0 ready=1 revision=5
[map-bridge] logical-resume-context logical=260 physical=52 source=load-map
[entity-init-audit] call=3 logical=63 slot=2
[entity-init-audit] call=4 logical=48 slot=3
[owned-npc] phase=2 map=260 slot=0
[owned-npc] phase=4 map=260 slot=0
[map-bridge] leave-expansion target=4
[map-bridge] logical-warp-armed logical=260 physical=52 exit=1 slot=7
[loading-title] create=ready logical=260 physical=52
[map-bridge] logical-warp-rewrite logical=260 physical=52 exit=1 slot=7
[map-bridge] logical-warp-change-map logical=260 physical=52 exit=1 slot=7
[entity-init-audit] call=6 logical=63 slot=2
[entity-init-audit] call=7 logical=48 slot=3
[map-bridge] logical-warp-complete logical=260 physical=52 exit=1 slot=7
[owned-npc] phase=2 map=260 slot=0
[owned-npc] phase=4 map=260 slot=0
[owned-npc] phase=2 map=260 slot=1
[owned-npc] phase=4 map=260 slot=1""")


def verify(saved, played):
    check(saved, played, room=260, via=4, models=(63, 48))


class ContinueTests(unittest.TestCase):
    def test_correct_order(self):
        verify(SAVE, PLAY)
        verify(SAVE, PLAY[:3] + ["[DW1EXT][entity-init-audit] call=1 logical=0 slot=0"] + PLAY[3:])

    def test_missing_step(self):
        for i in range(len(PLAY)):
            with self.subTest(step=i), self.assertRaises(ValueError):
                verify(SAVE, PLAY[:i] + PLAY[i + 1:])

    def test_stale_save(self):
        for field in ("bytes=336", "slot=0", "checksum=123", "fingerprint=0xa11b", "result=0"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify([SAVE[0].replace(field, field + "1"), SAVE[1]], PLAY)
        with self.assertRaises(ValueError):
            verify(SAVE[:1], PLAY)
        with self.assertRaises(ValueError):
            verify(SAVE + [SAVE[0]], PLAY)

    def test_wrong_step(self):
        for field in ("result=0", "revision=5", "ready=1", "physical=52", "fingerprint=0xa11b",
                      "logical=260", "target=4", "slot=7", "map=260", "slot=0", "slot=1", "phase=4"):
            for i, line in enumerate(PLAY):
                if field in line:
                    changed = PLAY.copy()
                    changed[i] = line.replace(field, field + "9")
                    with self.subTest(field=field, step=i), self.assertRaises(ValueError):
                        verify(SAVE, changed)

    def test_duplicate_and_reordered(self):
        for i in range(len(PLAY) - 1):
            with self.subTest(step=i), self.assertRaises(ValueError):
                verify(SAVE, PLAY[:i] + PLAY[i:i + 2][::-1] + PLAY[i + 2:])
        with self.assertRaises(ValueError):
            verify(SAVE, [PLAY[0] + " logical=260"] + PLAY[1:])

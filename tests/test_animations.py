# -*- coding: utf-8 -*-
"""アニメーション描画関数のスナップショットテスト。

ゲームプレイ経由では特定の出目 (777等) が必要で到達しにくい描画関数を
直接呼び出し、stdout をバイト単位でベースラインと比較できる形で出力する。
重複コード統合リファクタの回帰検証が主目的。

usage: python3 tests/test_animations.py <out_file>
"""
import sys
import os
import io
import time
import types
import contextlib
import datetime as rdt

FROZEN = rdt.datetime(2026, 1, 1, 12, 0, 0)
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, repo)
time.sleep = lambda *a, **k: None

import cs_runtime


class _FD(rdt.datetime):
    @classmethod
    def now(cls, tz=None):
        return FROZEN


_sh = types.ModuleType("datetime")
for _a in ("timedelta", "date", "time", "tzinfo", "timezone", "MINYEAR", "MAXYEAR"):
    setattr(_sh, _a, getattr(rdt, _a))
_sh.datetime = _FD
cs_runtime._dt = _sh
# 万一 ReadKey を呼ぶ関数があっても決定論的に進むように
cs_runtime._read_key_raw = lambda: cs_runtime._make_keyinfo(".")

import casino.state as st
from casino import slot_normal, vip, underground, ui

TARGETS = [
    ("DrawTitle", lambda: ui.DrawTitle()),
    ("DrawReels(7,7,7)", lambda: ui.DrawReels([7, 7, 7])),
    ("DrawReels(0,1,2)", lambda: ui.DrawReels([0, 1, 2])),
    ("MegaWinAnimation", lambda: slot_normal.MegaWinAnimation("+7770G")),
    ("BigWinAnimation", lambda: slot_normal.BigWinAnimation("+600G")),
    ("SmallWinAnimation", lambda: slot_normal.SmallWinAnimation("+150G")),
    ("LoseAnimation", lambda: slot_normal.LoseAnimation()),
    ("ReachEffect", lambda: slot_normal.ReachEffect([6, 6, 1])),
    ("GodModeActivation", lambda: slot_normal.GodModeActivation()),
    ("LuckyTimeActivation", lambda: slot_normal.LuckyTimeActivation()),
    ("FreezeEffect", lambda: slot_normal.FreezeEffect()),
    ("GreedRingMegaWinAnimation", lambda: slot_normal.GreedRingMegaWinAnimation("+9990G")),
    ("GreedRingBigWinAnimation", lambda: slot_normal.GreedRingBigWinAnimation("+800G")),
    ("GreedRingSmallWinAnimation", lambda: slot_normal.GreedRingSmallWinAnimation("+200G")),
    ("GreedRingLoseAnimation", lambda: slot_normal.GreedRingLoseAnimation()),
    ("DrawVIPTitle", lambda: vip.DrawVIPTitle()),
    ("VIPMegaWinAnimation", lambda: vip.VIPMegaWinAnimation("+30000G")),
    ("VIPBigWinAnimation", lambda: vip.VIPBigWinAnimation("+5000G")),
    ("VIPSmallWinAnimation", lambda: vip.VIPSmallWinAnimation("+1500G")),
    ("VIPLoseAnimation", lambda: vip.VIPLoseAnimation()),
    ("VIPReachEffect", lambda: vip.VIPReachEffect([2, 2, 3])),
    ("DrawUndergroundTitle", lambda: underground.DrawUndergroundTitle()),
    ("UndergroundMegaWinAnimation", lambda: underground.UndergroundMegaWinAnimation("+50000G", 10)),
    ("UndergroundBigWinAnimation", lambda: underground.UndergroundBigWinAnimation("+5000G", 5)),
    ("UndergroundSmallWinAnimation", lambda: underground.UndergroundSmallWinAnimation("+750G")),
    ("UndergroundLoseAnimation(False)", lambda: underground.UndergroundLoseAnimation(False)),
    ("UndergroundLoseAnimation(True)", lambda: underground.UndergroundLoseAnimation(True)),
]


def main():
    out_path = sys.argv[1]
    chunks = []
    for label, fn in TARGETS:
        st.rand._r.seed(777)  # 乱数を使う演出 (グリッチ等) も決定論化
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                fn()
            body = buf.getvalue()
        except Exception as e:
            body = f"<EXCEPTION {type(e).__name__}: {e}>\n"
        chunks.append(f"##### {label}\n{body}\n")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("".join(chunks))
    print(f"animations snapshot: {len(TARGETS)} targets -> {out_path}")


if __name__ == "__main__":
    main()

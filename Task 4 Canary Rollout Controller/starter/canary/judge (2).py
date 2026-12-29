"""The canary judge: decide pass / fail / wait for the current step.

This first version is deliberately naive. Run tools/backtest.py to see how it does,
then replace it with a judge you can defend. Rules:
- the judge may only use the StepContext it is given and the cfg dict (from the plan file);
- no release names, run ids or dates in the code;
- every threshold lives in cfg (plans/plan.json -> "judge"), with a default here.
"""
from .model import StepContext, Verdict

DEFAULTS = {}


def evaluate(ctx: StepContext, cfg: dict) -> Verdict:
    cfg = {**DEFAULTS, **(cfg or {})}
    base, can = StepContext.window(ctx.samples)
    b, c = base.total(), can.total()
    if c.requests == 0:
        return Verdict("wait", ["no canary traffic yet"])
    rate_b = b.errors_5xx / b.requests if b.requests else 0.0
    rate_c = c.errors_5xx / c.requests
    if rate_c > rate_b:
        return Verdict("fail", [f"canary 5xx {rate_c:.2%} is higher than baseline {rate_b:.2%}"])
    return Verdict("pass", [f"canary 5xx {rate_c:.2%}, baseline {rate_b:.2%}"])

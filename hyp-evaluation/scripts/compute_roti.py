#!/usr/bin/env python3
"""
Compute ROTI score for a product growth hypothesis.

ROTI = (impact_$ × discount × confidence) / effort_weeks
Result is in $/week of time invested — comparable across hypotheses.

Two input modes:

  Mode A (preferred — chain inputs in pp):
    --delta-pp <absolute lift in percentage points, e.g. 0.005 for +0.5pp>
    --baseline-rate <baseline conversion rate, e.g. 0.10 for 10%>
    --volume <annual volume at the metric's edge, e.g. 1460000 paywall views/yr>
    --downstream <product of downstream conversion rates × pLTV, OR a single
                  --pltv with --downstream giving downstream conversion only>
    --pltv <predicted LTV per converted user, e.g. 60 for $60>
    Computes: extra_users = volume × delta_pp; extra_paid = extra_users × downstream;
              impact_$ = extra_paid × pltv

  Mode B (legacy — relative pct + value pre-computed):
    --impact-pct <relative lift, e.g. 0.05 for +5%>
    --value-usd <annualised $ value of outcome metric at baseline>
    Computes: impact_$ = impact_pct × value_usd

Both modes:
    --discount, --confidence, --eng-weeks, --design-weeks, --results-weeks
"""
import argparse
import json
import sys


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    # Mode A
    p.add_argument("--delta-pp", type=float, help="Mode A: absolute lift in percentage points (decimal — e.g. 0.005 for +0.5pp)")
    p.add_argument("--baseline-rate", type=float, help="Mode A: baseline conversion rate (decimal — e.g. 0.10 for 10%%)")
    p.add_argument("--volume", type=float, help="Mode A: annual volume at the edge")
    p.add_argument("--downstream", type=float, default=1.0, help="Mode A: downstream conversion factor (default 1.0)")
    p.add_argument("--pltv", type=float, help="Mode A: predicted LTV per converted user")
    # Mode B
    p.add_argument("--impact-pct", type=float, help="Mode B: relative lift, e.g. 0.05 for +5%%")
    p.add_argument("--value-usd", type=float, help="Mode B: annualised $ value at baseline")
    # Both
    p.add_argument("--discount", type=float, default=1.0, help="Quality discount on the lift, 0–1 (default 1.0)")
    p.add_argument("--confidence", type=float, required=True, help="Probability of success, 0–1 (use 0.3/0.5/0.7 for L/M/H)")
    p.add_argument("--eng-weeks", type=float, default=0)
    p.add_argument("--design-weeks", type=float, default=0)
    p.add_argument("--results-weeks", type=float, required=True)
    p.add_argument("--label", type=str, default="")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    mode_a = args.delta_pp is not None and args.volume is not None and args.pltv is not None
    mode_b = args.impact_pct is not None and args.value_usd is not None

    if mode_a == mode_b:
        print("error: provide either --delta-pp + --volume + --pltv (Mode A) "
              "OR --impact-pct + --value-usd (Mode B), not both / neither", file=sys.stderr)
        return 1

    if mode_a:
        if args.delta_pp <= 0 or args.delta_pp > 1:
            print(f"error: --delta-pp = {args.delta_pp}; expected a decimal in (0, 1] like 0.005 for +0.5pp", file=sys.stderr)
            return 1
        # Sanity warning: if delta_pp > 0.1 (i.e. > 10pp) on a baseline conversion, that's almost certainly a unit error
        if args.delta_pp > 0.1:
            print(f"  ⚠ warning: --delta-pp = {args.delta_pp} ({args.delta_pp*100:.1f}pp) — that's a >10pp absolute lift, "
                  "which is unusually large for a CR test. Did you mean a smaller pp value?", file=sys.stderr)
        extra_users = args.volume * args.delta_pp
        extra_paid = extra_users * args.downstream
        impact_usd = extra_paid * args.pltv
    else:
        if args.impact_pct <= 0 or args.impact_pct > 1:
            print(f"error: --impact-pct = {args.impact_pct}; expected relative lift like 0.05 for +5%% (not pp)", file=sys.stderr)
            return 1
        impact_usd = args.impact_pct * args.value_usd
        # Sanity check: impact_$ should be a small fraction of value_$. If impact_$ > value_$, that's almost certainly a unit error.
        if impact_usd > args.value_usd * 0.5:
            print(f"  ⚠ warning: impact_$ = ${impact_usd:,.0f} is more than half of value_$ = ${args.value_usd:,.0f}. "
                  "Are you sure --value-usd is the *baseline* annualised value (not post-lift)?", file=sys.stderr)

    impact_after_discount = impact_usd * args.discount
    expected_value_usd = impact_after_discount * args.confidence
    effort_weeks = args.eng_weeks + args.design_weeks + args.results_weeks
    if effort_weeks <= 0:
        print("error: total effort weeks must be > 0", file=sys.stderr)
        return 1
    roti = expected_value_usd / effort_weeks

    out = {
        "label": args.label,
        "mode": "A" if mode_a else "B",
        "impact_usd_pre_discount": round(impact_usd, 2),
        "impact_usd_post_discount": round(impact_after_discount, 2),
        "expected_value_usd": round(expected_value_usd, 2),
        "effort_weeks": round(effort_weeks, 2),
        "roti_per_week_usd": round(roti, 2),
    }
    if mode_a:
        out["chain"] = {
            "delta_pp": args.delta_pp,
            "baseline_rate": args.baseline_rate,
            "volume": args.volume,
            "downstream": args.downstream,
            "pltv": args.pltv,
            "extra_users_per_yr": round(extra_users, 1),
            "extra_paid_per_yr": round(extra_paid, 1),
        }
    out["effort"] = {
        "eng_weeks": args.eng_weeks,
        "design_weeks": args.design_weeks,
        "results_weeks": args.results_weeks,
    }
    out["discount"] = args.discount
    out["confidence"] = args.confidence

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        head = f" — {args.label}" if args.label else ""
        print(f"ROTI{head} (mode {'A (chain)' if mode_a else 'B (legacy)'})")
        if mode_a:
            print(f"  chain:         {args.volume:,.0f} × {args.delta_pp*100:.2f}pp × {args.downstream:.2f} × ${args.pltv:.0f}")
            print(f"               = {extra_paid:,.1f} extra paid/yr × ${args.pltv:.0f} = ${impact_usd:,.0f}")
        else:
            print(f"  impact:        {args.impact_pct:.1%} × ${args.value_usd:,.0f} = ${impact_usd:,.0f}")
        print(f"  × discount:    {args.discount:.0%}")
        print(f"  × confidence:  {args.confidence:.0%}")
        print(f"  expected $:    ${expected_value_usd:,.0f}")
        print(f"  ÷ effort:      {effort_weeks:.1f} wks "
              f"({args.eng_weeks:.2f} eng + {args.design_weeks:.2f} design + {args.results_weeks:.2f} results)")
        print(f"  = ROTI:        ${roti:,.0f} / wk")
    return 0


if __name__ == "__main__":
    sys.exit(main())

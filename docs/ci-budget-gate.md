# Avoid unnecessary hosted ZIP optimization requests in CI

For a one-off banner, manually optimizing images and checking the finished archive may be enough. CreativePack is intended for a different workflow: repeated HTML5 creative builds where a team wants a reproducible whole-ZIP byte budget, a verified output ZIP, and a JSON processing report. The optional hosted optimizer needs a subscribed RapidAPI application key and permission to transmit the selected ZIP.

## Decide before making a processing request

Use the existing free Python preflight in the build runner. It reads the archive locally and does not execute the creative or send it to a processing service. The following recipe uses its JSON status to decide whether to invoke the hosted Action:

| Preflight status | Build behavior |
| --- | --- |
| `already_within_budget` | Skip hosted processing; keep the original ZIP. |
| `candidate_for_optimization` | Optionally invoke the subscribed optimizer once. |
| `no_png_or_jpeg_candidates` | Fail the gate; inspect other assets. |
| `review_nonimage_bytes_and_zip_overhead` | Fail the gate; inspect code, fonts, other files and overhead. |
| Invalid archive, unexpected status or malformed result | Fail the gate; do not invoke the optimizer. |

A candidate status is not a promise that the target can be reached. Preflight evaluates the current compressed image bytes, not the amount that can be removed.

## Copy into an existing trusted GitHub Actions build

These are steps for an Ubuntu runner with Git, Bash and Python 3.10+, **after** the project's own checkout and ZIP build steps. The built ZIP must be `dist/banner.zip`, and the two named output files must not already exist. Change those paths for your project. Review the pinned source before using it. Use only trusted workflow revisions and inputs you are authorized to transmit; do not expose the subscription key to untrusted pull requests.

The example `153600` is a 150 KiB whole-archive budget chosen for illustration. It is not a universal Google Ads limit. [Google Ads' uploaded ads troubleshooting page](https://support.google.com/google-ads/answer/6335679) currently lists 600 KB in its HTML5 ads section and excludes HTML5 ads for App campaigns. Confirm the current requirements for your actual campaign/destination and use the appropriate byte value. Platform eligibility, file count, code and visual checks remain separate.

```yaml
- name: Check whole ZIP before hosted processing
  id: preflight
  shell: bash
  env:
    ZIP_BUDGET_BYTES: '153600'
  run: |
    set -euo pipefail
    tool_dir="$(mktemp -d "$RUNNER_TEMP/creativepack-preflight.XXXXXX")"
    git clone --quiet https://github.com/israeldi/creativepack-optimize-action.git "$tool_dir"
    git -C "$tool_dir" checkout --quiet --detach 2d7d2dbb67cbb4385384ee3c42b0d3635abe4f4b
    python3 "$tool_dir/preflight.py" dist/banner.zip --budget-bytes "$ZIP_BUDGET_BYTES" > "$tool_dir/preflight.json"
    python3 - "$tool_dir/preflight.json" <<'PY'
    import json, os, sys
    from pathlib import Path
    result = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    status = result["status"]
    budget = int(os.environ["ZIP_BUDGET_BYTES"])
    if type(result["budget_bytes"]) is not int or result["budget_bytes"] != budget:
        raise SystemExit("Unexpected preflight budget")
    if status not in {"already_within_budget", "candidate_for_optimization"}:
        raise SystemExit("Review the ZIP locally; no hosted request authorized by this gate")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print(f"optimize={'true' if status == 'candidate_for_optimization' else 'false'}", file=out)
        print(f"budget_bytes={budget}", file=out)
    print(f"Preflight: {status}")
    PY

- name: Optimize only a candidate ZIP
  id: creativepack
  if: steps.preflight.outputs.optimize == 'true'
  uses: israeldi/creativepack-optimize-action@2d7d2dbb67cbb4385384ee3c42b0d3635abe4f4b
  with:
    rapidapi-key: ${{ secrets.CREATIVEPACK_RAPIDAPI_KEY }}
    input: dist/banner.zip
    output: dist/banner-optimized.zip
    report: dist/creativepack-report.json
    budget-bytes: ${{ steps.preflight.outputs.budget_bytes }}
    mode: lossless
    fail-on-budget: 'true'
```

The first step retrieves the public source from GitHub; the preflight itself is local. Set up a subscribed application key and check [current RapidAPI plans and limits](https://rapidapi.com/IsraelDiego/api/creativepack/pricing) before enabling the second step. Do not assume the free tier, quota or billing rules will remain unchanged. This recipe only invokes the Action for a candidate status; it does not automatically retry or subscribe to a plan. A hosted `over_budget` response can still consume service allowance.

## Estimate processing requests before choosing a plan

Count only the builds that pass the local candidate gate, plus any independently authorized reruns. For illustration, 40 builds per month with eight candidate archives and no reruns would produce eight hosted requests, not 40. An over-budget or failed request may consume allowance, so plan for attempts rather than just successes.

On December 22, 2026, the signed-in [CreativePack plan page](https://rapidapi.com/IsraelDiego/api/creativepack/pricing) displayed Basic at $0/month for 10 requests, Pro at $9/month for 250, and Ultra at $19/month for 1,000, all with hard request limits and 10 requests per minute. Verify the current plan page and applicable terms before use. Separate bandwidth terms may still apply (the page showed 10,240 MB/month and $0.001 per additional MB). The local preflight itself does not use the service allowance.

Do not create a subscription or authorize an upload solely because a sample falls within a request count. Without actual candidate builds, there is no reason to pay for optimization. The figures above are buying-path guidance, not a claim about customer demand, actual charges, or hosted processing results.

## What to deliver

- If the preflight reports `already_within_budget`, the original `dist/banner.zip` is the candidate for your normal delivery review. No optimized ZIP is created.
- If the Action returns a verified `within_budget` result, inspect `dist/banner-optimized.zip` and `dist/creativepack-report.json`. Separately review appearance, click behavior, target-network requirements and functional behavior before delivery.
- If hosted processing returns `over_budget`, the Action can save the verified output and report and fail the step. Inspect them instead of silently delivering a file that missed the target or retrying automatically.
- Keep reports and creative archives in appropriately restricted storage. This recipe intentionally does not upload workflow artifacts or publish ads.

## Verification boundary

The recipe's Python routing block was tested locally with synthetic JSON reports for the four documented preflight statuses, an unknown status, malformed JSON and mismatched budget. Those tests cover routing only, not a live GitHub Actions job or a successful hosted request. The preflight and optional hosted step both use the signed source for [v0.2.0](https://github.com/israeldi/creativepack-optimize-action/releases/tag/v0.2.0). See the [recorded free preflight example](zip-preflight-example.md) and [voluntary testing issue](https://github.com/israeldi/creativepack-optimize-action/issues/1). Independent hosted-processing reliability and customer adoption remain unverified. AI assisted this guide.

# Worked example: inspect an HTML5 ad ZIP before optimizing

Before paying to shrink a creative ZIP, check which files occupy its current bytes. This example uses CreativePack's existing free local preflight on an original illustrative archive. The inspection identified three PNG/JPEG candidates occupying **808,020 of the ZIP's 809,389 bytes**. That is a reason to inspect the images first; it is not a prediction of achievable savings.

[Watch the 51-second preflight with English captions and a timed transcript](https://israeldi.github.io/products/creativepack-zip-preflight/) · [Download the original MP4](media/creativepack-zip-preflight-51s.mp4) · [Download English captions](media/creativepack-zip-preflight-51s.en.srt)

The silent video uses explanatory cards showing the recorded result. For the destinations mentioned in its final card, use [the free local check](../README.md#check-your-zip-locally-first) or [current CreativePack API plans](https://rapidapi.com/IsraelDiego/api/creativepack/pricing) directly.

[Use the designer handoff example and template](https://israeldi.github.io/products/creativepack-zip-preflight/#creativepack-designer-handoff) to share the byte limit and ranked files.

## What the inspection measured

One run on December 7, 2026 returned exit code `0`, with no stderr, using Python 3.12.16. The input archive remained unchanged. The requested **153,600-byte complete-ZIP budget is an illustrative 150 KiB target**, not a universal ad-network requirement.

```json
{
  "status": "candidate_for_optimization",
  "complete_zip_bytes": 809389,
  "budget_bytes": 153600,
  "bytes_to_remove": 655789,
  "png_jpeg_candidates": 3,
  "current_candidate_compressed_bytes": 808020,
  "current_bytes_outside_candidate_compressed_data": 1369,
  "service_plans_url": "https://rapidapi.com/IsraelDiego/api/creativepack/pricing"
}
```

The candidates account for **99.83% of the current complete ZIP** (`808020 / 809389 × 100`). These are the members' current compressed bytes inside the archive, not their uncompressed file sizes or guaranteed removable bytes. The other **1,369 bytes** include compressed HTML/CSS/JavaScript and ZIP overhead.

| PNG/JPEG candidate | Current compressed bytes in ZIP | Uncompressed file bytes |
| --- | ---: | ---: |
| `assets/logo.png` | 3,149 | 3,309 |
| `assets/photo.jpg` | 131,830 | 132,147 |
| `assets/background.png` | 673,041 | 672,831 |
| **Total** | **808,020** | **808,287** |

## What the status means

`candidate_for_optimization` means this input exceeds the requested budget, contains signature-recognized PNG/JPEG candidates, and has fewer current bytes outside those candidates than the budget. It identifies a possible next step; it does not establish that image optimization can reach the target. **655,789 bytes would need removing. No such reduction was performed or measured here.**

Repacking can change compression and ZIP overhead. Candidate recognition does not validate every image's contents, the creative's browser behavior, or an ad network's acceptance requirements. Use the actual complete-archive limit for your delivery destination.

## Reproduce the local inspection

Requirements: Python 3.10+ and Git. Retrieve the public repositories while online; the preflight itself runs locally without an account, API key or network request. In an empty working directory:

```sh
git clone https://github.com/israeldi/creativepack-optimize-action.git
git -C creativepack-optimize-action checkout --detach 864792503a6531a41191f67e10384ab51263d8a8

git clone https://github.com/israeldi/flamingo-api-examples.git
git -C flamingo-api-examples checkout --detach 6f95153e74b07fbcd7096901bf0541426a34c107

python3 creativepack-optimize-action/preflight.py \
  flamingo-api-examples/sample-creative.zip --budget-bytes 153600
```

These commands select the exact source and sample used for the recorded result:

- [Preflight source](https://github.com/israeldi/creativepack-optimize-action/blob/864792503a6531a41191f67e10384ab51263d8a8/preflight.py) and its [local dependency, `run.py`](https://github.com/israeldi/creativepack-optimize-action/blob/864792503a6531a41191f67e10384ab51263d8a8/run.py).
- [Original sample ZIP](https://github.com/israeldi/flamingo-api-examples/blob/6f95153e74b07fbcd7096901bf0541426a34c107/sample-creative.zip), 809,389 bytes; SHA-256 `2fa23f52cd2fc2bf44dd7b6b3731b13818846c43e285e35ada1659c316822bcc`.

The preflight reads and checks the archive without extracting it or executing its HTML/JavaScript. To inspect your own ZIP, replace the input path and choose the complete-ZIP budget required by your destination.

## Optional next step: separate hosted optimization

The local preflight is free. Hosted optimization through the GitHub Action is a separate operation requiring a CreativePack RapidAPI subscription, your private app key, and authorization to transmit the chosen ZIP. [Compare current plans and limits](https://rapidapi.com/IsraelDiego/api/creativepack/pricing) before making a processing request. A request can consume allowance even if the output remains over budget; plan charges and any platform fees apply under the current provider terms.

Inspect the returned report and creative before shipping. An output may remain over budget, and balanced mode can change image colors. See the [Action usage and limitations](../README.md) for the processing workflow.

This is an original illustrative sample demonstration from publisher Israel Diego, made with AI assistance in the product, presentation and copy. It contains no customer or employer data. The walkthrough presents actual local inspection results through explanatory graphics. No hosted optimization, optimized output ZIP, measured savings or ad-network approval is demonstrated.

# Check one HTML5 ad ZIP against several delivery limits

The same creative can fit one placement and miss another. Compare the **complete ZIP** with each documented byte limit before deciding which placements need a new build. This example uses CreativePack’s existing [local preflight](../../preflight.py) for every comparison. It does not submit the ZIP to a processor.

## Run two checks on the published fictional sample

From a cloned CreativePack repository with Python 3.10 or later, run:

```sh
python3 examples/placement-budgets/check_placements.py tests/fixtures/sample-creative.zip \
  --placement compact=1400 \
  --placement standard=1600
```

| Illustrative placement | Complete ZIP | Limit | Bytes to remove | Preflight status |
| --- | ---: | ---: | ---: | --- |
| Compact | 1,481 bytes | 1,400 bytes | 81 | `candidate_for_optimization` |
| Standard | 1,481 bytes | 1,600 bytes | 0 | `already_within_budget` |

The original already meets the standard limit. The compact result identifies a PNG/JPEG candidate for inspection and says how many bytes would have to come out. A candidate status does not establish that optimization will save those 81 bytes. Verify the final complete ZIP against the compact limit before using it there.

For a boundary check using this same ZIP, a 1,480-byte placement is one byte over budget, while a 1,481-byte placement fits exactly. The ZIP contains a 145-byte HTML member and a 1,108-byte PNG member; together they account for 1,253 bytes, not the 1,481-byte delivered file. The remaining 228 bytes are archive structure overhead in this stored fixture. Check the complete ZIP size, not just the member sizes. These boundary figures come from inspecting the published ZIP and its central directory; they do not measure an optimization run.

For a real build, replace the names and limits with those from your placement requirements. Use a unique label for each placement and enter the limit in **bytes**. A successful command means the report was written to standard output. Use each row’s `status` to decide whether its ZIP meets the placement limit.

When several placements accept the same creative and file format, first test the same original ZIP against all their limits. If any require optimization, choose the strictest applicable target for a single authorized attempt. Then compare the **verified returned ZIP itself** against all placement limits; a successful 1,370-byte result would meet both illustrative limits above, while a 1,450-byte result would still miss the compact limit. These are hypothetical returned sizes, not measured optimizer results. Keep the unchanged original for placements where it already works, and inspect functional and visual acceptance separately for each placement. Do not automatically retry or make a separate paid request for every label.

For repeated builds, run this read-only command after packaging and retain the report. The [conditional CI recipe](../../docs/ci-budget-gate.md) explains how to enforce one selected limit and decide whether a hosted processing request is warranted.

[Follow changes to this example in an Atom reader](https://github.com/israeldi/creativepack-optimize-action/commits/main/examples/placement-budgets.atom).

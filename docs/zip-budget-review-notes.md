# An over-budget creative with a PNG that still needs a clean rebuild

A ZIP can contain an image and still be a poor fit for image optimization. This fictional HTML5 creative is 6,965 bytes against an illustrative 4,096-byte delivery limit. The free CreativePack preflight finds one PNG candidate, but the other compressed data and ZIP overhead already account for 5,857 bytes. The extra file is `review-notes.txt`, which was deliberately added to the example and is never loaded by `index.html`.

| Archive | Complete ZIP | Current PNG bytes in ZIP | Current bytes outside the PNG | Preflight status |
| --- | ---: | ---: | ---: | --- |
| With `review-notes.txt` | 6,965 | 1,108 | 5,857 | `review_nonimage_bytes_and_zip_overhead` |
| Clean original | 1,481 | 1,108 | 373 | `already_within_budget` |

Start the delivery review with the clean archive. It is already under the illustrative target with the original image bytes. These figures describe the current archives. Repacking can change ZIP overhead and compressed sizes. For a real creative, confirm that a file is outside the runtime and your delivery requirements before omitting it, then rerun the check on the complete rebuilt ZIP.

## Reproduce the check with the pinned public sample

Use a fresh working directory with Git and Python 3.10 or later. The example copies the published fixture and adds one stored text member. The stock ZIP remains intact. Preflight reads both local ZIPs without an account, an API key, or a processing request.

```sh
git clone https://github.com/israeldi/creativepack-optimize-action.git
cd creativepack-optimize-action
git checkout --detach 2d7d2dbb67cbb4385384ee3c42b0d3635abe4f4b

python3 - <<'PY'
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

sample = Path('tests/fixtures/sample-creative.zip')
with Path('includes-review-note.zip').open('xb') as copy:
    copy.write(sample.read_bytes())
with ZipFile('includes-review-note.zip', 'a', compression=ZIP_STORED) as archive:
    archive.writestr('review-notes.txt', 'Fictional review note kept outside the delivered build.\n' * 96)
PY

python3 preflight.py includes-review-note.zip --budget-bytes 4096
python3 preflight.py tests/fixtures/sample-creative.zip --budget-bytes 4096
```

[See the complementary image-heavy example](zip-preflight-example.md) when a ZIP exceeds its budget and the current PNG or JPEG bytes account for most of its size. [Use the conditional CI recipe](ci-budget-gate.md) to enforce a complete-ZIP budget on repeated builds and route candidate archives to optional hosted processing. This example used only the local preflight and the published fictional fixture.

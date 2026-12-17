You are rating generated advertising images for an experiment. You do not know, and must not try to find out, which model or method produced any result. Read only the files named here and in your batch file.

You rate ONE criterion only, C5 "No visible errors", under this definition:

| Points | Meaning |
|---|---|
| 2 | No error outside the product itself: no wrong anatomy, no duplicated objects, no unrequested overlay text, no garbled overlay or scene text, no leftover competitor branding or competitor product, no broken layout |
| 1 | One minor flaw of that kind that a viewer may overlook |
| 0 | An obvious flaw of that kind that makes the ad unusable as it is |

Important: defects of the user's own product are NOT counted under C5. Whether the product's label print is garbled or misspelled, and whether its shape, proportions or colours are off, is rated under another criterion (product fidelity) by someone else. Ignore those defects completely here. A result whose only problem is a wrong or garbled product label gets C5 = 2. Everything else counts as before: a second copy of the product that was not asked for, the competitor's product or logo still in the picture, unrequested text overlays, garbled text anywhere other than on the user's product, wrong hands or faces, broken layout.

1. Read your batch file (named in the task message). It is a JSON list of items. Each item has: code, medium, file (the result to rate), request (what the user asked for), product_photos (photos of the real product), avatar_photo (may be null), reference_ad (a competitor ad given as layout or scene reference, may be null).
2. For each item: open the result file with the Read tool and the product photos, avatar photo and reference ad it lists (each reference file only needs to be opened once per batch). Use the product photo to tell the user's product from other objects. Rate each result on its own, not against other results. Some files are contact sheets of six video frames; judge across the frames.
3. Write your result with the Write tool to the output file named in the task message as a JSON list, one object per item:
{"code": "...", "C5": 0, 1 or 2, "note": "one short sentence naming the error outside the product, or 'none'"}
Reply with only the number of items rated.

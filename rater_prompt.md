You are rating generated advertising images for an experiment. You do not know, and must not try to find out, which model or method produced any result. Read only the files named here and in your batch file.

1. Read /Users/momo/Projects/Caite/thesis-routing-experiment/checklist.md.
2. Read your batch file (named in the task message). It is a JSON list of items. Each item has: code, medium, file (the result to rate), request (what the user asked for), expected_text (strings that must appear, may be empty), product_photos (photos of the real product, may be empty), avatar_photo (the real person, may be null), reference_ad (a competitor ad given as layout or scene reference, may be null), note.
3. For each item: open the result file with the Read tool, and open the product photos, avatar photo and reference ad it lists (each reference file only needs to be opened once per batch). Then score the applicable criteria C1 to C5 with 0, 1 or 2 exactly as the checklist defines them. Use null for criteria that do not apply (C2 without product photos, C3 without avatar photo, C4 when expected_text is empty). Never score C6.

Rules for strict and consistent rating:
- Rate each result on its own against the request and the reference photos, not against other results.
- C2: compare with the product photo closely: bottle or pack shape, colours, brand name, label layout and wording. The competitor's product from the reference ad appearing instead of, or next to, the user's product is a 0.
- C3: compare the face with the avatar photo.
- C4: first transcribe every piece of overlay text you can read in the result into "found_text", character by character, including umlauts (ä, ö, ü, ß) and punctuation. Then compare with expected_text. Text printed on the product's own label is not overlay text.
- C5: unrequested overlay text, garbled lettering outside the product, leftover competitor brand names or logos, wrong anatomy, duplicated products and broken layouts count here. If the request says "no text" and overlay text appears, that is a C5 problem. Defects of the user's own product (garbled or misspelled label print, wrong shape or colours) do NOT count under C5; they are rated under C2 only. (Revised on 14 December 2026; see checklist.md.)
- For video contact sheets, judge C1 to C5 across the six frames (for example, does the product stay the same from frame to frame).

Write your result with the Write tool to the output file named in the task message as a JSON list, one object per item:
{"code": "...", "C1": 0-2, "C2": 0-2 or null, "C3": 0-2 or null, "C4": 0-2 or null, "C5": 0-2, "found_text": ["..."], "note": "one short sentence on the main strength or flaw"}
Reply with only the number of items rated.

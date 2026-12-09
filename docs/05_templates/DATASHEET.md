# Datasheet: EC8A samples for Result Trail (team collection)

1. **Motivation:** provide a handful of real-form examples so the EC8A pipeline can be shaped and the demo can show row linking and maths checks before a larger labelled set exists.

2. **Composition:** 6 JPEGs in `data/ec8a_samples/`. Four are full EC8A sheets with handwriting (Edo 2024, Lagos 2023 presidential, Oyo 2023 governorship, Kogi 2023 accounting crop), one is a blank House of Assembly template and one is an EC 60(E) ward summary (out of scope). Each record is an image and, for the four full sheets, a row of typed party votes plus header and accounting totals in `labels.json` / `labels.csv`. About 18 party rows per full sheet where visible. No voter register and no personal voter data.

3. **Collection:** screenshots and wall photos of public polling-unit result sheets gathered as examples. Source paths are not fully documented yet — treat as public wall-posted or iRev screenshots and record source URL before any external share.

4. **Preprocessing:** renamed folder to remove space, added `_MANIFEST.md` and typed truth by visual reading. No image edits were made to the originals.

5. **Uses:** intended for pipeline wiring, layout tuning and verification tests. Must not be used as proof of a model's general accuracy; six sheets are far too few. Must not be published with officer names and signatures unmasked.

6. **Distribution:** in this repo under `data/ec8a_samples/`. Images are gitignored except the manifest and labels. MIT for code, CC BY 4.0 note for docs applies; check image licences before any public release.

7. **Maintenance:** team owns the set. Add new samples only with source noted and with a matching entry in `labels.json`. Report errors by opening an issue with file name and corrected field.

8. **Known limitations and biases:** tiny, only three states, two poll types, one blank, mixed quality (blur, tilt, crop). EC60 sheet is not EC8A and must be handled as out_of_scope. Hand numbers include dash for zero and overwritten digits, so low-confidence is expected.

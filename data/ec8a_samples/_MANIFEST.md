# EC8A samples — manifest (team work, not organiser starter)

Folder: `data/ec8a_samples`  (renamed from `data/EC8A example images` on 09 Dec 2026 to remove space)

Source: six JPEGs collected as public examples of INEC result sheets. They appear to be photos or iRev screenshots of real polling unit results, so officer names and signatures are visible. Treat as public documents and mask identities in any published demo.

| File | Type | Dimensions | What it tests | Note |
|---|---|---|---|---|
| Screenshot-of-iRev-sample-after.jpg | EC8A crop | 894x444 | Header + 8-line accounting only | Party table not visible; truncation test |
| unnamed.jpg | EC8A full | 720x999 | 18-party governorship (Edo 2024) | Best quality; main OCR test |
| th.jpg | EC8A blank template | 474x460 | Empty House of Assembly form | Layout detection only |
| th (1).jpg | EC8A full | 474x612 | 18-party presidential (Lagos 2023) | Blur and wood background; robustness test |
| 17031104_bd71d4cb38494fc09f12915c4771a8b2_jpeg_jpeg5259a04e68e6529a7069875b16530be2.jpg | EC8A full | 540x720 | 16-party governorship (Oyo 2023) | Tilted; deskew test |
| 7835648_img20180922181753_jpeg6c75d55b920255ad79f123dc269bf59c.jpg | EC 60(E) | 780x1040 | Ward summary with 47 candidates | NOT EC8A; out of scope for training |

All files are JPEG with FF D8 header. No bounding boxes or typed labels were supplied with the samples. Ground truth is in `labels.json` and `labels.csv` created during audit.

Do NOT run `tools/generate_synthetic_data.py` without review — it would overwrite `data/synthetic` and, if pointed at this folder, could wipe these samples. The generator and the current FAQ file already drifted (see main audit).

Privacy: every handwritten sheet shows presiding officer name and signature. Retain raw images for internal review but blur or crop those fields before public screenshots or video.

# Step 4: Match the scan to the 3D model

To find exactly where the scanner stood, we need spots that appear in both the
scan and the drawing of the 3D model. Each match links a pixel to a point in 3D.

**How it works**

- **CLAHE** brings out detail in dark and bright areas alike.
- **SIFT** finds spots that stand out, and describes the pattern around each one.
- **Nearby only:** the drawing already nearly lines up with the scan, so we only look
  within 60 pixels of each spot. This is what makes the dark, shaded scan M4 work.
- **Ratio test:** a match is kept only if the best candidate is clearly better
  than the second best. If two spots look alike, we can't tell which is right.

**Run it**

    python -m step4_match.match N1

**Result for N1:** 290 matches. The two pictures are typically 10 pixels apart.

Each line joins the same spot in the scan (top) and the 3D model (bottom). A few
lines are clearly wrong. The next step deals with those.

![Picture made by match.py](N1_matches.png)

[Back to the main page](../README.md)

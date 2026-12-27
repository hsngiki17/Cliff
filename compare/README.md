# Compare with the authors' map

The authors published their own mineral map of this cliff. They used their own
software and a slower, more exact method. This step checks our map against theirs.

**Run it** (after minerals)

    python -m compare.compare

It downloads their map by itself. The published zip is 10 GB, but the code reads only
the 150 MB it needs, by asking the website for parts of the file.

**Result**

- We compared 155,962 points where both maps name a marble. They name the **same
  marble 89% of the time**. Guessing by luck would give 51%.
- The place of the dip typically differs by 3.7 nm. The scanner's own steps are about
  5 nm.
- The authors name eight spots in their notebook. Our map fits all of them:

| Spot | Their dip | Our dip |
|---|---|---|
| Dolomite marble, east | 2330 nm | 2319 nm |
| Dolomite marble, west | 2325 nm | 2322 nm |
| Calcite marble, east | 2337 nm | 2338 nm |
| Calcite marble, west | 2345 nm | 2337 nm |
| Graphite marble | 2341 nm | 2339 nm |
| Tremolite marble | 2308 nm | 2308 nm |
| Dark shale, east | no dip | no dip |
| Dark shale, west | no dip | no dip |

**What to be careful with**

- This compares two maps made from the same scans. It shows that our steps work, not
  that either map is right about the rock.
- Our map shows more calcite in the lower left, where theirs often has no clear dip.
- Tremolite is a third mineral. Our map has no name for it and calls it dolomite.

![Picture made by compare.py](compare.png)

[Back to the main page](../README.md)

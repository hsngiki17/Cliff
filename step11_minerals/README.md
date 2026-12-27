# Step 11: Map the minerals

Minerals swallow light at their own wavelengths, which leaves a dip in the colours.
This step finds the dip at every point and uses its place to name the rock.

| Rock | Where the dip is |
|---|---|
| Dolomite marble | near 2320 nm |
| Calcite marble | near 2340 nm |

Our eyes can't tell these two marbles apart easily. The scanner can, from a
difference of 20 nm.

**How it works**

- **Draw a line over the dip:** it goes from one shoulder to the other and shows how
  the colours would look without a dip. The dip is how far they fall below it.
- **Find the deepest place:** the sensor has steps of about 5 nm. A curve through the
  deepest step and its two neighbours tells us where between the steps the dip is.
- **Name the rock:** below 2330 nm is dolomite, above it is calcite. A dip under 10%
  is too weak to name.

The authors fit bell-shaped curves to the dips instead. That is more exact, but it
needs a big computer. This takes seconds.

**Run it** (after step 10)

    python -m step11_minerals.minerals

**Result:** 36% of the points are dolomite marble, 37% are calcite marble, and 27%
have no clear dip.

**What to be careful with**

- About 1 point in 9 has its dip within 5 nm of the border, so its name is
  less certain. Many of these may be a mix of both.
- A third mineral, tremolite, has its dip near 2310 nm. Our map calls it dolomite.

![Picture made by minerals.py](minerals.png)

[Back to the main page](../README.md)

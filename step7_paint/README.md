# Step 7: Put the 450 colours onto the 3D model

We know where the scanner stood, so we know which pixel looks at each 3D point.
Now each point can take the 450 numbers of its pixel. The result is called a
**hypercloud**: a 3D model where every point has a full curve of light.

**How it works**

- **Hidden points are skipped.** A point more than 50 m behind the nearest rock in
  its pixel couldn't be seen, so it must not take that pixel's colours.
- **Gaps are handled.** Rock has no gaps, but a cloud of points does. A far point
  could peek through one, so we also check the 8 pixels around it.
- **The rock must face the scanner.** Each point's direction tells us that.
- **Only the link is stored.** Copying 450 numbers onto 1.6 million points would
  take 3 GB. Many points share a pixel, so we store which pixel each one uses.

**Run it**

    python -m step7_paint.paint N1

**Result for N1:** 1,586,263 of 2,336,326 points got 450 colours, from 160,007
pixels.

The view is from a place where the scanner never stood. Grey rock was outside the
scan or hidden from it.

![Picture made by paint.py](N1_painted.png)

[Back to the main page](../README.md)

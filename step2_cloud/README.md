# Step 2: Read the 3D model

The 3D model of the cliff is a **point cloud**: millions of points in space. Each
has a position, a colour, and the direction its patch of rock faces. This step
reads it and draws it from above, like a map.

**How it works**

- The top of the `.ply` file is plain text that lists what each point stores.
- The rest is raw numbers, which numpy reads in one go.

**Run it**

    python -m step2_cloud.cloud N1

**Result for N1:** 2,336,326 points, covering about 2.9 x 3.5 km and 839 m of
height. The scanner stood 2.1 to 3.4 km away from the cliff.

The colour is height above sea level. The red triangle is the scanner.

![Picture made by cloud.py](N1_map.png)

[Back to the main page](../README.md)

# Step 5: Find where the scanner stood

With enough matches, only one position and direction makes all the 3D points land
on their pixels. Finding it is called the **PnP** problem (Perspective-n-Point).

**How it works**

- The rotating scanner's pixels are turned into those of a normal camera, because
  OpenCV only knows normal cameras.
- **RANSAC** throws out wrong matches. It solves the camera from a few random
  matches, counts how many others agree, repeats, and keeps the best.
- We match and solve three times. The first search is wide (60 pixels), because the
  rough guess can be far off. The next two look closer (25 pixels).

**Run it**

    python -m step5_pose.pose N1

**Result for N1:** 385 of 464 matches agree, with an average error of 1.2 pixels.
The solved position is 5 m from the rough guess.

Each red line shows how far a 3D point lands from its true pixel, before and
after.

![Picture made by pose.py](N1_solved.png)

The same picture for the shaded scan: [M4](M4_solved.png)

[Back to the main page](../README.md)

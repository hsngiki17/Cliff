# Step 10: Join the scans together

Scans M1, M2 and M3 show the same mountain from different places, and they share
one 3D model. This step joins them into one.

**How it works**

- **Shared points:** because every scan is tied to the same 3D points, finding the
  overlap is easy. It is the points that two scans both saw.
- **Matching brightness:** M1 and M2 are scaled so that shared points are as bright
  as in M3. Photo apps do the same when they stitch a panorama.
- **Closer scans count more:** from twice as far away, a pixel covers four times as
  much rock and shows less detail. So the weight is 1 / distance squared.
- **Dead sensor cells:** a few cells of the sensor are dead, so one row misses one
  wavelength. It is filled from the wavelengths next to it.

The authors also give closer scans more weight. Matching the brightness first is
our own addition.

**Run it** (after steps 5 and 7 to 9 for N1, M4, M1, M2 and M3)

    python -m step10_merge.merge

**Result:** 5,280,920 of 7,266,619 points now have a colour, more than any single
scan gave.

**A fair test:** the scans were taken from different places at different times. If
our steps are right, they should find the same minerals in the same rocks. We
compared how deep the dip near 2335 nm is at every shared point:

| Scans | Shared points | Agreement (1 is perfect) |
|---|---|---|
| M1 and M3 | 830,066 | 0.64 |
| M2 and M3 | 561,538 | 0.76 |

![Picture made by merge.py](merged.png)

[Back to the main page](../README.md)

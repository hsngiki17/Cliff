# Step 8: Remove the haze

The cliff is kilometres away. On its way to the scanner, light also bounces off
the air in between. That is why far mountains look pale and blue. The scanner adds
this light to every pixel, so we estimate it and take it away.

**How it works**

- **Dark object subtraction:** rock in deep shade should be nearly black. The light
  we still get from the darkest 0.5% of pixels must mostly come from the air.
- **More distance means more haze.** We work out the haze for 1 km of air, then
  take away more of it from rock that is further away.
- **N2 and M1 borrow their haze** from N1 and M4, because they have too little
  shade. The authors measure it in every scan, so this part is different.

**Run it**

    python -m step8_haze.haze N1

**Result for N1:** about 35% of the blue light came from the air, 13% of the red
and 1% of the infrared.

**Limit:** shaded rock isn't perfectly black, because it gets some light from the
sky. So this takes away a little too much, mostly in the blue.

![Picture made by haze.py](N1_haze.png)

[Back to the main page](../README.md)

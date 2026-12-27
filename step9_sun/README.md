# Step 9: Correct for sun and shade

A white rock in the shade can look darker than a black rock in the sun. To compare
rocks, we need the rock's own colour, called its **reflectance**: the light that
came back, divided by the light that fell on it.

**How it works**

- **Sun angle:** rock that faces the sun gets the most light. The 3D model tells us
  which way each patch of rock faces.
- **Shadows:** we look at the cliff from the sun. Rock hidden behind other rock is
  in shadow. Games draw shadows this way too.
- **Brightness of the sun:** the authors put a white panel in the scan. We know it
  reflects about 90% of the light, so it tells us how bright the light was.
- **Brightness of the sky:** the same kinds of rock are found in the sun and in the
  shade. The right sky is the one that gives both the same typical colour.
- **Water in the air** blocks some wavelengths almost completely. We drop those.

The authors find shadows by their blue tint. Working them out from the 3D model is
our own choice.

**Run it**

    python -m step9_sun.sun N1

**Result for N1:** the link between brightness and sunlight falls from 0.81 to
-0.06. So brightness no longer depends on how the sun hit the rock.

**Limits**

- Some deep shade is too dark to measure. It is black in the picture.
- N2, M1, M2 and M3 are almost fully sunlit, and there the correction overshoots:
  the link goes from between 0.07 and 0.26 to between -0.19 and -0.44. The shape of
  each curve, which is what tells minerals apart, is barely affected by that.

![Picture made by sun.py](N1_sun.png)

[Back to the main page](../README.md)

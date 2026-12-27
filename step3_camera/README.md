# Step 3: Model the scanner

Where does a 3D point land in the picture? A normal camera takes the whole
picture at once. This scanner stands on a tripod and **turns**, taking one thin
column of pixels at a time, so it needs its own model.

**How it works**

- **Column:** how far the scanner had turned (0.084 degrees per column).
- **Row:** how far up or down, as in a normal camera (32.3 degrees in total).
- **Hiding what's behind:** far points are painted first and near points last, so
  near rock covers what is behind it.

**Run it**

    python -m step3_camera.camera N1

**Result for N1:** the drawing covers 37% of the picture, using 173,443 points.

The top picture is the real scan. The bottom one is the 3D model, drawn from the
authors' rough guess of the scanner's position. They look alike but don't line up
yet.

![Picture made by camera.py](N1_rough_view.png)

[Back to the main page](../README.md)

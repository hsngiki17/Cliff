# Step 6: Test the camera fairly

Measuring the error on the same matches we solved with is like marking an exam with
the questions already in the notes. So we hide some matches, solve without them,
and measure the error on the hidden ones.

This test is an addition. It isn't part of the authors' tutorial.

**How it works**

- A quarter of the matches is hidden, 40 times, with different ones each time.
- Whole neighbourhoods are hidden together. SIFT often finds the same spot in red,
  green and blue, and seeing one copy would make the test too easy.

**Run it**

    python -m step6_check.check N1

**Result for N1:** the typical error is 0.99 pixels on the matches we used and 1.00
on the hidden ones. The solved position moves by about 5 m between tests.

The two lines almost touch, so the camera works on matches it never saw.

![Picture made by check.py](N1_check.png)

[Back to the main page](../README.md)

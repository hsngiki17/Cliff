# Step 1: Read the scan

A phone photo stores 3 numbers per pixel: red, green and blue. This scan stores
**450**, one for each narrow slice of light from violet (379 nm) to infrared
(2502 nm). This step reads that file and turns it into normal pictures.

**How it works**

- A small text file (`.hdr`) says how big the scan is and how it is stored.
- The big file (`.dat`) stays on disk. `numpy.memmap` reads only the parts we
  ask for, so an 845 MB scan doesn't have to fit in memory.
- We pick three wavelengths and show them as red, green and blue.

**Run it**

    python -m step1_scan.scan N1

**Result for N1:** 1188 x 395 pixels, 450 wavelengths.

The top picture is what our eyes would see. The bottom one uses infrared light,
where different rock types stand out.

![Picture made by scan.py](N1_scan.png)

[Back to the main page](../README.md)

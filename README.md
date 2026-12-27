# Cliff

A camera on a tripod scanned a cliff in Greenland from more than 2 km away. It
recorded 450 colours of light, most of them invisible to our eyes. Different
minerals reflect that light differently, so the scan can show what the rock is
made of.

The scan is a flat picture, but the cliff is not flat. This project works out where
each pixel sits on a 3D model of the cliff.

It is a rebuild, in plain Python, of a published workflow by Lorenz et al. (2022).

## Steps

Each folder holds one step: the code, a short explanation and the picture it makes.

| Step | What it does | Result for scan N1 |
|---|---|---|
| [1. Scan](step1_scan) | Read the 450-colour scan | 1188 x 395 pixels, 450 wavelengths |
| [2. Cloud](step2_cloud) | Read the 3D model | 2.3 million points |
| [3. Camera](step3_camera) | Model the rotating scanner | 37% of the picture covered |
| [4. Match](step4_match) | Find the same spots in both | 290 matches |
| [5. Pose](step5_pose) | Find where the scanner stood | 1.2 pixels average error |
| [6. Check](step6_check) | Test it on hidden matches | 1.2 pixels typical error |
| [7. Paint](step7_paint) | Put the 450 colours onto the 3D points | 1.6 million points painted |
| [8. Haze](step8_haze) | Take away the light that comes from the air | 35% of the blue light was haze |
| [9. Sun](step9_sun) | Correct for sunlight and shade | Link between brightness and sunlight: 0.81 to -0.06 |
| [10. Merge](step10_merge) | Join three overlapping scans | 5.3 million points in one model |
| [11. Minerals](step11_minerals) | Tell two marbles apart by their colours | 36% dolomite, 37% calcite |

Still to come: compare the map with the authors' own result.

## Run it

    pip install -r requirements.txt
    python -m step1_scan.scan N1

The data isn't in this repo because it is several gigabytes. Download it from
[RODARE](https://doi.org/10.14278/rodare.1814) and put the scans (`.hdr` and
`.dat`) and the 3D models (`topo_*.ply`) in a folder called `data`. If your data is
somewhere else, put its path in the environment variable `CLIFF_DATA`.

Run the steps in order. The scans are N1, N2, M1, M2, M3 and M4.

## Credits

- **Data and original workflow:** Lorenz, S. et al. (2022), *Three-Dimensional,
  Km-Scale Hyperspectral Data of Well-Exposed Zn-Pb Mineralization at Black Angel
  Mountain, Greenland*, Data 7(8), 104.
  [Paper](https://doi.org/10.3390/data7080104),
  [data](https://doi.org/10.14278/rodare.1814) (CC BY 4.0).
- **The authors' own software:** [hylite](https://github.com/hifexplo/hylite).

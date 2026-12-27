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
| [Scan](scan) | Read the 450-colour scan | 1188 x 395 pixels, 450 wavelengths |
| [Cloud](cloud) | Read the 3D model | 2.3 million points |
| [Camera](camera) | Model the rotating scanner | 37% of the picture covered |
| [Match](match) | Find the same spots in both | 290 matches |
| [Pose](pose) | Find where the scanner stood | 1.2 pixels average error |
| [Check](check) | Test it on hidden matches | 1.2 pixels typical error |
| [Paint](paint) | Put the 450 colours onto the 3D points | 1.6 million points painted |
| [Haze](haze) | Take away the light that comes from the air | 35% of the blue light was haze |
| [Sun](sun) | Correct for sunlight and shade | Link between brightness and sunlight: 0.81 to -0.06 |
| [Merge](merge) | Join three overlapping scans | 5.3 million points in one model |
| [Minerals](minerals) | Tell two marbles apart by their colours | 36% dolomite, 37% calcite |

Still to come: compare the map with the authors' own result.

## Run it

    pip install -r requirements.txt
    python -m scan.scan N1

The data isn't in this repo because it is several gigabytes. Download it from
[RODARE](https://doi.org/10.14278/rodare.1814) and put the scans (`.hdr` and
`.dat`) and the 3D models (`topo_*.ply`) in a folder called `data`. If your data is
somewhere else, put its path in the environment variable `CLIFF_DATA`.

Run the steps in the order of the table above. The scans are N1, N2, M1, M2, M3 and M4.

## Credits

- **Data and original workflow:** Lorenz, S. et al. (2022), *Three-Dimensional,
  Km-Scale Hyperspectral Data of Well-Exposed Zn-Pb Mineralization at Black Angel
  Mountain, Greenland*, Data 7(8), 104.
  [Paper](https://doi.org/10.3390/data7080104),
  [data](https://doi.org/10.14278/rodare.1814) (CC BY 4.0).
- **The authors' own software:** [hylite](https://github.com/hifexplo/hylite).

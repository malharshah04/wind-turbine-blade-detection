# Wind Turbine Blade Detection from Drone Video

Finds wind turbine blades in drone video with a trained YOLO model, then works out the angle of each blade. The repository also holds the CAD drawing of the drone frame.

## How it works

```mermaid
flowchart LR
    V[Drone video] --> F[Resize each frame]
    F --> Y[YOLO model best.pt]
    Y --> B[Box around each blade]
    B --> E[Find edges and lines]
    E --> A[Blade angle]
    A --> S[Show box, angle and FPS]
```

## Libraries

Listed in `requirements.txt`:

| Library | Used for |
| :-- | :-- |
| ultralytics | Running the YOLO model |
| opencv-python | Reading video and finding lines |
| numpy | Calculations |
| PyYAML | Reading the class names |

## Start the project

You need Python 3.9 or newer.

```bash
git clone https://github.com/malharshah04/wind-turbine-blade-detection.git
cd wind-turbine-blade-detection
pip install -r requirements.txt
python malhar/main.py
```

A window opens with the detections. Press `q` to close it. To use your own video, replace `malhar/video.mp4`. There is no database to set up.

## Project structure

```
malhar/main.py            Detection program
malhar/best.pt            Trained model used by the program
malhar/windmill/best.pt   A second trained model
malhar/data.yaml          Class name and dataset details
malhar/video.mp4          Sample video
frame1.dwg                Drone frame drawing (AutoCAD)
video1.mp4                Project video
```

## Credits

The model was trained on the [wind turbine blades dataset](https://universe.roboflow.com/bachelor-project-tbg9g/wind-turbine-blades-qjptd/dataset/2) from Roboflow Universe, licensed CC BY 4.0.

---

<p align="center">Made with love ❤️ by <a href="https://github.com/malharshah04">Malhar Shah</a></p>

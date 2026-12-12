# MedScope Camera Capture Utility

A lightweight desktop application built with **Python, OpenCV, and Tkinter** for real-time USB microscope and camera inspection, proportional live-feed scaling, and one-click timestamped image capture.

![Application Preview](assets/UI.png)

## Key Technical Features
* **Multi-Camera Device Switching:** Dynamically switch between connected USB microscopes and webcams (`Index 0–3`) using OpenCV DirectShow (`CAP_DSHOW`) on Windows with cross-platform fallback.
* **Proportional Aspect-Ratio Scaling:** Automatically resizes high-resolution (`1920x1080`) live video streams to fit any window dimension without stretching or distortion.
* **Native OS Directory Resolution:** Uses Windows `SHGetKnownFolderPath` via `ctypes` to locate the localized user `Pictures` directory automatically, saving full-resolution PNG snapshots with ISO-style timestamps.
* **PyInstaller Ready:** Includes `sys._MEIPASS` resource path resolution for bundling into standalone `.exe` executables with custom organization logos.

## Tech Stack
* **Language:** Python 3.14
* **Computer Vision:** OpenCV (`cv2`)
* **GUI & Image Processing:** Tkinter, Pillow (`PIL`)

## How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/nerurora-collab/medical-camera/
   cd medical-camera
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python main.py
   ```

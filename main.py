import ctypes
from datetime import datetime
import os
import platform
import sys
import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk


def resource_path(relative_path):
  """Get absolute path to resource, works for dev and for PyInstaller."""
  try:
    base_path = sys._MEIPASS
  except Exception:
    base_path = os.path.abspath(".")
  return os.path.join(base_path, relative_path)


def get_pictures_dir():
  """Get the native OS Pictures folder path (Windows Known Folder API with cross-platform fallback)."""
  if platform.system() == "Windows":
    guid = ctypes.create_string_buffer(
        b"\x30\x81\xe2\x33\x1e\x4e\x76\x46\x83\x5a\x98\x39\x5c\x3b\xc3\xbb"
    )
    p_path = ctypes.c_wchar_p()
    shell32 = ctypes.windll.shell32
    ole32 = ctypes.windll.ole32

    if shell32.SHGetKnownFolderPath(guid, 0, None, ctypes.byref(p_path)) == 0:
      pictures_path = p_path.value
      ole32.CoTaskMemFree(p_path)
      return pictures_path

  return os.path.join(os.path.expanduser("~"), "Pictures")


class CameraApp:

  def __init__(self, window):
    self.window = window
    self.window.title("MedScope Camera Capture")
    self.window.geometry("900x700")

    self.save_dir = get_pictures_dir()
    os.makedirs(self.save_dir, exist_ok=True)

    # Top Control Bar (Camera Selector)
    top_frame = tk.Frame(window)
    top_frame.pack(side=tk.TOP, pady=(10, 5))

    tk.Label(top_frame, text="Indice de camara:", font=("Arial", 10)).pack(
        side=tk.LEFT, padx=5
    )
    self.cam_var = tk.StringVar(value="0")
    self.cam_selector = ttk.Combobox(
        top_frame,
        textvariable=self.cam_var,
        values=["0", "1", "2", "3"],
        width=5,
        state="readonly",
    )
    self.cam_selector.pack(side=tk.LEFT, padx=5)
    self.cam_selector.bind("<<ComboboxSelected>>", self.change_camera)

    # Bottom Control Bar
    bottom_frame = tk.Frame(window)
    bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=10)

    # Row for Optional Brand Logos + Capture Button
    button_row = tk.Frame(bottom_frame)
    button_row.pack(pady=(0, 5))

    # Left Logo Placeholder (Optional)
    self.logo_left_img = self.load_logo(
        resource_path(os.path.join("assets", "logo_left.png")), target_height=60
    )
    if self.logo_left_img:
      tk.Label(button_row, image=self.logo_left_img).pack(side=tk.LEFT, padx=20)

    # Capture Button in the Center
    self.capture_btn = tk.Button(
        button_row,
        text="Tomar Foto",
        font=("Arial", 14, "bold"),
        bg="#28a745",
        fg="white",
        padx=20,
        pady=10,
        command=self.take_picture,
    )
    self.capture_btn.pack(side=tk.LEFT, padx=10)

    # Right Logo Placeholder (Optional)
    self.logo_right_img = self.load_logo(
        resource_path(os.path.join("assets", "logo_right.png")),
        target_height=60,
    )
    if self.logo_right_img:
      tk.Label(button_row, image=self.logo_right_img).pack(
          side=tk.LEFT, padx=20
      )

    # Status Label underneath the button row
    self.status_label = tk.Label(
        bottom_frame, text=f"Foto guardada en: {self.save_dir}", font=("Arial", 9)
    )
    self.status_label.pack()

    # Expandable Video Container
    self.video_container = tk.Frame(window, bg="black")
    self.video_container.pack(
        side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5
    )

    self.video_label = tk.Label(self.video_container, bg="black")
    self.video_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    self.cap = None
    self.current_frame = None
    self.open_camera(0)
    self.update_frame()
    self.window.protocol("WM_DELETE_WINDOW", self.on_close)

  def load_logo(self, path, target_height=50):
    """Loads and scales an image proportionally to match the button height."""
    if not os.path.exists(path):
      return None
    img = Image.open(path)
    aspect_ratio = img.width / img.height
    new_width = int(target_height * aspect_ratio)
    img = img.resize((new_width, target_height), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)

  def open_camera(self, index):
    if self.cap is not None and self.cap.isOpened():
      self.cap.release()

    backend = cv2.CAP_DSHOW if platform.system() == "Windows" else cv2.CAP_ANY
    self.cap = cv2.VideoCapture(index, backend)
    if not self.cap.isOpened():
      self.status_label.config(text=f"No se encontro camara en el indice: {index}")
      return

    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    self.status_label.config(
        text=f"Conectado (Camara {index}) | Folder: {self.save_dir}"
    )

  def change_camera(self, event=None):
    self.open_camera(int(self.cam_var.get()))

  def update_frame(self):
    if self.cap is not None and self.cap.isOpened():
      ret, frame = self.cap.read()
      if ret:
        self.current_frame = frame

        container_w = self.video_container.winfo_width()
        container_h = self.video_container.winfo_height()

        if container_w > 10 and container_h > 10:
          frame_h, frame_w = frame.shape[:2]
          scale = min(container_w / frame_w, container_h / frame_h)
          new_w = max(1, int(frame_w * scale))
          new_h = max(1, int(frame_h * scale))

          display_frame = cv2.resize(
              frame, (new_w, new_h), interpolation=cv2.INTER_AREA
          )
          rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
          img = ImageTk.PhotoImage(Image.fromarray(rgb_frame))

          self.video_label.imgtk = img
          self.video_label.configure(image=img)

    self.window.after(15, self.update_frame)

  def take_picture(self):
    if self.current_frame is not None:
      timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
      filename = os.path.join(self.save_dir, f"captura_{timestamp}.png")
      cv2.imwrite(filename, self.current_frame)
      self.status_label.config(text=f"Guardado en: {filename}")

  def on_close(self):
    if self.cap is not None and self.cap.isOpened():
      self.cap.release()
    self.window.destroy()


if __name__ == "__main__":
  root = tk.Tk()
  app = CameraApp(root)
  root.mainloop()
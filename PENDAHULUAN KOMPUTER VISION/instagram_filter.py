import cv2
import numpy as np
from tkinter import Tk, Label, Button, Scale, HORIZONTAL, filedialog, Frame, Canvas, NW, StringVar, OptionMenu, Checkbutton, BooleanVar, Entry
from PIL import Image, ImageTk, ImageFont, ImageDraw

# Fungsi filter dasar
def apply_grayscale(img, intensity=1.0):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    return cv2.addWeighted(img, 1.0 - intensity, gray, intensity, 0)


def apply_sepia(img, intensity=1.0):
    kernel = np.array([[0.272, 0.534, 0.131],
                       [0.349, 0.686, 0.168],
                       [0.393, 0.769, 0.189]])
    sepia = cv2.transform(img, kernel)
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)
    return cv2.addWeighted(img, 1.0 - intensity, sepia, intensity, 0)


def apply_negative(img, intensity=1.0):
    neg = 255 - img
    return cv2.addWeighted(img, 1.0 - intensity, neg, intensity, 0)


def apply_brightness(img, intensity=1.0):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = hsv[:, :, 2] * (1 + intensity)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
    bright = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return bright


def apply_vignette(img, intensity=1.0):
    rows, cols = img.shape[:2]
    # create vignette mask using gaussian kernels
    kernel_x = cv2.getGaussianKernel(cols, cols/2)
    kernel_y = cv2.getGaussianKernel(rows, rows/2)
    kernel = kernel_y * kernel_x.T
    mask = kernel / kernel.max()
    mask = 1 - intensity * (1 - mask)
    vignette = np.copy(img)
    for i in range(3):
        vignette[:, :, i] = vignette[:, :, i] * mask
    return vignette.astype(np.uint8)


def apply_blur(img, intensity=1.0):
    # intensity 0..1, map to kernel size 1..51
    k = int(intensity * 50) // 2 * 2 + 1
    if k < 1:
        k = 1
    return cv2.GaussianBlur(img, (k, k), 0)


def add_border_and_watermark(img, border_size=10, watermark_text="Watermark"):
    h, w = img.shape[:2]
    bordered = cv2.copyMakeBorder(img, border_size, border_size, border_size, border_size,
                                  cv2.BORDER_CONSTANT, value=[255, 255, 255])
    cv2.putText(bordered, watermark_text, (border_size + 10, h + border_size - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    return bordered


def resize_for_display(img, max_size=200):
    h, w = img.shape[:2]
    scale = max_size / max(h, w)
    return cv2.resize(img, (int(w * scale), int(h * scale)))


def add_text_overlay(img, text="💥", font_size=40):
    # Tambahkan teks di tengah gambar
    h, w = img.shape[:2]
    result = img.copy()
    font = cv2.FONT_HERSHEY_BOLD
    
    # Hitung ukuran teks
    text_size = cv2.getTextSize(text, font, font_size/30, 2)[0]
    
    # Posisi text di tengah
    x = (w - text_size[0]) // 2
    y = (h + text_size[1]) // 2
    
    # Tambahkan background semi-transparent untuk teks
    overlay = result.copy()
    cv2.rectangle(overlay, 
                  (x - 10, y - text_size[1] - 10),
                  (x + text_size[0] + 10, y + 10),
                  (0, 0, 0), -1)
    result = cv2.addWeighted(result, 0.7, overlay, 0.3, 0)
    
    # Tulis teks dengan warna putih/kuning
    cv2.putText(result, text, (x, y), font, font_size/30, (0, 255, 255), 2)
    return result


class InstagramFilterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Instagram Filter Sederhana")

        self.image = None
        self.filtered = None

        self.filter_names = ["grayscale", "sepia", "negative", "brightness", "vignette", "blur"]
        self.selected_filter = StringVar(value=self.filter_names[0])
        self.intensity = 0.5
        self.use_text = False
        self.text_input = StringVar(value="FILTER")

        btn_load = Button(root, text="Load Foto", command=self.load_image)
        btn_load.pack(pady=5)

        # preview grid
        self.preview_frame = Frame(root)
        self.preview_frame.pack()
        self.canvas_list = []
        for i in range(2):
            for j in range(3):
                c = Canvas(self.preview_frame, width=200, height=200)
                c.grid(row=i, column=j, padx=5, pady=5)
                self.canvas_list.append(c)

        control_frame = Frame(root)
        control_frame.pack(pady=10)
        Label(control_frame, text="Pilih Filter:").grid(row=0, column=0)
        opt = OptionMenu(control_frame, self.selected_filter, *self.filter_names, command=self.apply_current_filter)
        opt.grid(row=0, column=1)

        Label(control_frame, text="Intensitas:").grid(row=1, column=0)
        self.scale = Scale(control_frame, from_=0, to=1, resolution=0.01, orient=HORIZONTAL, command=self.on_scale)
        self.scale.set(self.intensity)
        self.scale.grid(row=1, column=1)

        # text input untuk custom text
        Label(control_frame, text="Teks di Gambar:").grid(row=2, column=0)
        self.text_entry = Entry(control_frame, textvariable=self.text_input, width=20)
        self.text_entry.grid(row=2, column=1)
        self.text_entry.bind("<KeyRelease>", lambda e: self.apply_current_filter(None))

        # checkbox untuk tambahkan text
        from tkinter import Checkbutton, BooleanVar
        self.text_var = BooleanVar(value=False)
        chk = Checkbutton(root, text="Tambahkan Teks ke Gambar", variable=self.text_var, command=self.on_text_toggle)
        chk.pack()

        btn_save = Button(root, text="Simpan Hasil", command=self.save_image)
        btn_save.pack(pady=5)

    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")])
        if not path:
            return
        self.image = cv2.imread(path)
        self.show_previews()
        self.apply_current_filter(None)

    def show_previews(self):
        if self.image is None:
            return
        for idx, name in enumerate(self.filter_names):
            func = getattr(self, f"filter_{name}")
            preview = func(self.image, intensity=0.5)
            # Tambahkan teks ke preview jika diaktifkan
            if self.use_text:
                preview = add_text_overlay(preview, text=self.text_input.get())
            preview = resize_for_display(preview)
            preview = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
            img = ImageTk.PhotoImage(Image.fromarray(preview))
            self.canvas_list[idx].image = img
            self.canvas_list[idx].create_image(0, 0, anchor=NW, image=img)

    def on_scale(self, val):
        self.intensity = float(val)
        self.apply_current_filter(None)

    def on_text_toggle(self):
        self.use_text = self.text_var.get()
        self.show_previews()  # Refresh preview grid
        self.apply_current_filter(None)

    def apply_current_filter(self, val):
        if self.image is None:
            return
        name = self.selected_filter.get()
        func = getattr(self, f"filter_{name}")
        self.filtered = func(self.image, intensity=self.intensity)
        if self.use_text:
            self.filtered = add_text_overlay(self.filtered, text=self.text_input.get())
        self.show_filtered()

    def show_filtered(self):
        if self.filtered is None:
            return
        disp = resize_for_display(self.filtered, max_size=400)
        disp = cv2.cvtColor(disp, cv2.COLOR_BGR2RGB)
        img = ImageTk.PhotoImage(Image.fromarray(disp))
        if hasattr(self, 'result_label'):
            self.result_label.config(image=img)
            self.result_label.image = img
        else:
            self.result_label = Label(self.root, image=img)
            self.result_label.image = img
            self.result_label.pack(pady=5)

    def save_image(self):
        if self.filtered is None:
            return
        final = self.filtered.copy()
        final = add_border_and_watermark(final, border_size=20, watermark_text="@copilot")
        save_path = filedialog.asksaveasfilename(defaultextension=".jpg",
                                                 filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")])
        if not save_path:
            return
        # simpan kualitas optimal
        cv2.imwrite(save_path, final, [int(cv2.IMWRITE_JPEG_QUALITY), 100])
        print("Disimpan di", save_path)

    # wrapper filter methods untuk dynamic lookup
    def filter_grayscale(self, img, intensity=1.0):
        return apply_grayscale(img, intensity)
    def filter_sepia(self, img, intensity=1.0):
        return apply_sepia(img, intensity)
    def filter_negative(self, img, intensity=1.0):
        return apply_negative(img, intensity)
    def filter_brightness(self, img, intensity=1.0):
        return apply_brightness(img, intensity)
    def filter_vignette(self, img, intensity=1.0):
        return apply_vignette(img, intensity)
    def filter_blur(self, img, intensity=1.0):
        return apply_blur(img, intensity)


if __name__ == "__main__":
    root = Tk()
    app = InstagramFilterApp(root)
    root.mainloop()

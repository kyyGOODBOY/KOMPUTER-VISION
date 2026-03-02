import cv2
import numpy as np
from tkinter import Tk, Label, Button, Scale, HORIZONTAL, filedialog, Frame, Canvas, NW, StringVar, OptionMenu, Checkbutton, BooleanVar, Entry, Scrollbar, VERTICAL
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


def apply_vintage(img, intensity=1.0):
    """Terapkan efek vintage dengan tone kekuningan dan contrast berkurang"""
    # Convert ke LAB color space untuk manipulasi yang lebih baik
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    
    # Sepia-like tone (shift color channels)
    lab[:, :, 1] += 15 * intensity  # Red shift
    lab[:, :, 2] -= 10 * intensity  # Blue shift
    lab[:, :, 1] = np.clip(lab[:, :, 1], 0, 255)
    lab[:, :, 2] = np.clip(lab[:, :, 2], 0, 255)
    
    # Convert kembali ke BGR
    vintage = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)
    
    # Kurangi contrast sedikit (efek antik)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    vintage = cv2.morphologyEx(vintage, cv2.MORPH_OPEN, kernel)
    
    # Tambahkan sedikit brightness
    hsv = cv2.cvtColor(vintage, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = hsv[:, :, 2] * (1 + intensity * 0.15)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
    vintage = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    # Blend dengan original
    return cv2.addWeighted(img, 1.0 - intensity, vintage, intensity, 0)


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


def add_text_overlay(img, text="FILTER", font_size=1.2, v_pos="center", h_pos="center"):
    """Tambahkan teks custom dengan posisi yang dapat disesuaikan
    v_pos: 'top', 'center', 'bottom'
    h_pos: 'left', 'center', 'right'
    """
    if img is None or text == "":
        return img
        
    h, w = img.shape[:2]
    result = img.copy()
    font = cv2.FONT_HERSHEY_SIMPLEX
    thickness = 3
    
    # Hitung ukuran teks
    text_size, baseline = cv2.getTextSize(text, font, font_size, thickness)
    text_width = text_size[0]
    text_height = text_size[1]
    
    # Hitung posisi berdasarkan parameter
    # Horizontal position
    if h_pos == "left":
        x = 40
    elif h_pos == "right":
        x = w - text_width - 40
    else:  # center
        x = (w - text_width) // 2
    
    # Vertical position
    if v_pos == "top":
        y = text_height + 40
    elif v_pos == "bottom":
        y = h - 30
    else:  # center
        y = (h // 2) + (text_height // 2)
    
    # Pastikan koordinat valid
    x = max(20, min(x, w - text_width - 20))
    y = max(text_height + 20, min(y, h - 20))
    
    # Tambahkan background semi-transparent
    overlay = result.copy()
    cv2.rectangle(overlay, 
                  (max(0, x - 20), max(0, y - text_height - 20)),
                  (min(w, x + text_width + 20), min(h, y + 20)),
                  (0, 0, 0), -1)
    result = cv2.addWeighted(result, 0.7, overlay, 0.3, 0)
    
    # Tulis teks dengan warna kuning (BGR format)
    cv2.putText(result, text, (x, y), font, font_size, (0, 255, 255), thickness)
    return result


class InstagramFilterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Instagram Filter Sederhana - Dengan Custom Text")
        self.root.geometry("1200x900")

        self.image = None
        self.filtered = None

        self.filter_names = ["grayscale", "sepia", "negative", "brightness", "vignette", "blur", "vintage"]
        self.selected_filter = StringVar(value=self.filter_names[0])
        self.intensity = 0.5
        self.use_text = False
        self.text_input = StringVar(value="FILTER")
        self.text_v_pos = StringVar(value="center")  # Vertical position: top, center, bottom
        self.text_h_pos = StringVar(value="center")  # Horizontal position: left, center, right

        # ===== MAIN CANVAS dengan SCROLLBAR =====
        main_canvas = Canvas(root, highlightthickness=0)
        scrollbar = Scrollbar(root, orient=VERTICAL, command=main_canvas.yview)
        scrollable_frame = Frame(main_canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)

        # Bind mouse wheel untuk scroll
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)

        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ===== BUTTON LOAD FOTO =====
        btn_load = Button(scrollable_frame, text="📂 Load Foto", command=self.load_image, font=("Arial", 12, "bold"))
        btn_load.pack(pady=10)

        # ===== PREVIEW GRID untuk semua filter =====
        label_preview = Label(scrollable_frame, text="Preview Semua Filter:", font=("Arial", 12, "bold"))
        label_preview.pack(pady=5)

        self.preview_frame = Frame(scrollable_frame)
        self.preview_frame.pack(pady=10)
        self.canvas_list = []
        # Grid 3x3 untuk 7 filter + 2 kosong (atau 2x4 = 8 cells untuk 7 filter)
        for i in range(2):  # 2 rows
            for j in range(4):  # 4 columns
                c = Canvas(self.preview_frame, width=180, height=180, bg='gray')
                c.grid(row=i, column=j, padx=5, pady=5)
                self.canvas_list.append(c)
        # Kita hanya gunakan 7 dari 8 canvas untuk ke-7 filter

        # ===== CONTROL FRAME =====
        label_control = Label(scrollable_frame, text="\n⚙️ Pengaturan Filter:", font=("Arial", 12, "bold"))
        label_control.pack(pady=5)

        control_frame = Frame(scrollable_frame, relief="sunken", bd=2)
        control_frame.pack(pady=10, padx=10, fill="both")

        # Filter selection
        filter_frame = Frame(control_frame)
        filter_frame.pack(pady=5, padx=10, fill="x")
        Label(filter_frame, text="Pilih Filter:", font=("Arial", 10)).pack(side="left", padx=5)
        opt = OptionMenu(filter_frame, self.selected_filter, *self.filter_names, command=self.apply_current_filter)
        opt.pack(side="left", padx=5)

        # Intensity slider
        intensity_frame = Frame(control_frame)
        intensity_frame.pack(pady=5, padx=10, fill="x")
        Label(intensity_frame, text="Intensitas:", font=("Arial", 10)).pack(side="left", padx=5)
        self.scale = Scale(intensity_frame, from_=0, to=1, resolution=0.01, orient=HORIZONTAL, command=self.on_scale, length=200)
        self.scale.set(self.intensity)
        self.scale.pack(side="left", padx=5)
        self.intensity_label = Label(intensity_frame, text="0.50", font=("Arial", 10))
        self.intensity_label.pack(side="left", padx=5)

        # Text input
        text_frame = Frame(control_frame)
        text_frame.pack(pady=5, padx=10, fill="x")
        Label(text_frame, text="Teks di Gambar:", font=("Arial", 10)).pack(side="left", padx=5)
        self.text_entry = Entry(text_frame, textvariable=self.text_input, width=30, font=("Arial", 10))
        self.text_entry.pack(side="left", padx=5)
        self.text_entry.bind("<KeyRelease>", lambda e: self.on_text_change())

        # Text position controls
        position_frame = Frame(control_frame)
        position_frame.pack(pady=5, padx=10, fill="x")
        Label(position_frame, text="📍 Posisi Teks:", font=("Arial", 10)).pack(side="left", padx=5)
        
        Label(position_frame, text="Vertikal:", font=("Arial", 9)).pack(side="left", padx=2)
        v_pos_menu = OptionMenu(position_frame, self.text_v_pos, "top", "center", "bottom", command=lambda x: self.on_position_change())
        v_pos_menu.pack(side="left", padx=2)
        
        Label(position_frame, text="Horizontal:", font=("Arial", 9)).pack(side="left", padx=2)
        h_pos_menu = OptionMenu(position_frame, self.text_h_pos, "left", "center", "right", command=lambda x: self.on_position_change())
        h_pos_menu.pack(side="left", padx=2)

        # Text toggle checkbox
        self.text_var = BooleanVar(value=False)
        chk_frame = Frame(control_frame)
        chk_frame.pack(pady=5, padx=10, fill="x")
        chk = Checkbutton(chk_frame, text="✏️ Tambahkan Teks Custom ke Gambar", variable=self.text_var, command=self.on_text_toggle, font=("Arial", 10))
        chk.pack(side="left", padx=5)

        # ===== PREVIEW HASIL =====
        label_result = Label(scrollable_frame, text="\n👁️ Preview Hasil Filter:", font=("Arial", 12, "bold"))
        label_result.pack(pady=5)

        # ===== SAVE BUTTON =====
        btn_save = Button(scrollable_frame, text="💾 Simpan Hasil", command=self.save_image, font=("Arial", 12, "bold"), bg="#4CAF50", fg="white")
        btn_save.pack(pady=10)

        # Result label (ditampilkan di bawah)
        self.result_label = Label(scrollable_frame, bg="light gray", width=50, height=20)
        self.result_label.pack(pady=10, padx=10)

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
            if self.use_text and self.text_input.get().strip():
                preview = add_text_overlay(preview, text=self.text_input.get().strip(), 
                                          v_pos=self.text_v_pos.get(), h_pos=self.text_h_pos.get())
            preview = resize_for_display(preview)
            preview = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
            img = ImageTk.PhotoImage(Image.fromarray(preview))
            self.canvas_list[idx].image = img
            self.canvas_list[idx].create_image(0, 0, anchor=NW, image=img)

    def on_scale(self, val):
        self.intensity = float(val)
        self.intensity_label.config(text=f"{self.intensity:.2f}")
        self.apply_current_filter(None)

    def on_text_toggle(self):
        self.use_text = self.text_var.get()
        print(f"Text toggle: {self.use_text}")  # DEBUG
        if self.image is not None:
            self.show_previews()  # Refresh preview grid
            self.apply_current_filter(None)

    def on_position_change(self):
        """Update preview saat posisi teks berubah"""
        if self.use_text and self.image is not None:
            self.show_previews()
            self.apply_current_filter(None)

    def on_text_change(self):
        # Update preview saat user mengetik teks
        if self.use_text and self.image is not None:
            self.show_previews()
            self.apply_current_filter(None)

    def apply_current_filter(self, val):
        if self.image is None:
            return
        name = self.selected_filter.get()
        func = getattr(self, f"filter_{name}")
        self.filtered = func(self.image, intensity=self.intensity)
        if self.use_text and self.text_input.get().strip():
            self.filtered = add_text_overlay(self.filtered, text=self.text_input.get().strip(),
                                            v_pos=self.text_v_pos.get(), h_pos=self.text_h_pos.get())
        self.show_filtered()

    def show_filtered(self):
        if self.filtered is None:
            return
        try:
            disp = resize_for_display(self.filtered, max_size=350)
            disp_rgb = cv2.cvtColor(disp, cv2.COLOR_BGR2RGB)
            img_array = Image.fromarray(disp_rgb)
            img = ImageTk.PhotoImage(img_array)
            self.result_label.config(image=img)
            self.result_label.image = img
        except Exception as e:
            print(f"Error showing filtered image: {e}")

    def save_image(self):
        if self.image is None:
            return
        
        # Regenerasi gambar dengan filter dan teks terkini
        name = self.selected_filter.get()
        func = getattr(self, f"filter_{name}")
        final = func(self.image, intensity=self.intensity)
        
        # Tambahkan text jika diaktifkan dengan posisi terkini
        if self.use_text and self.text_input.get().strip():
            final = add_text_overlay(final, text=self.text_input.get().strip(),
                                    v_pos=self.text_v_pos.get(), h_pos=self.text_h_pos.get())
        
        # Add border dan watermark
        final = add_border_and_watermark(final, border_size=20, watermark_text="@instagram_filter")
        
        save_path = filedialog.asksaveasfilename(defaultextension=".jpg",
                                                 filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")])
        if not save_path:
            return
        # simpan kualitas optimal
        cv2.imwrite(save_path, final, [int(cv2.IMWRITE_JPEG_QUALITY), 100])
        print("✅ Disimpan di:", save_path)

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
    def filter_vintage(self, img, intensity=1.0):
        return apply_vintage(img, intensity)


if __name__ == "__main__":
    root = Tk()
    app = InstagramFilterApp(root)
    root.mainloop()

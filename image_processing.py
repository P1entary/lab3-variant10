from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw


def draw_cross(image, orientation, color):
    if orientation not in ("vertical", "horizontal"):
        raise ValueError("Выберите вертикальное или горизонтальное направление.")
    

    result = image.convert("RGB").copy()
    width, height = result.size
    if width == 0 or height == 0:
        raise ValueError("Изображение пустое.")

    draw = ImageDraw.Draw(result)
    center_x = width // 2
    center_y = height // 2
    thickness = max(1, min(width, height) // 25)
    half = thickness // 2

    if orientation == "vertical":
        # Длинная часть креста идет сверху вниз.
        draw.rectangle(
            (center_x - half, 0, center_x + (thickness - 1) // 2, height - 1),
            fill=color,
        )
        # Короткая перекладина проходит через середину изображения.
        arm_length = max(thickness, width // 4)
        arm_half = arm_length // 2
        draw.rectangle(
            (
                center_x - arm_half,
                center_y - half,
                center_x + (arm_length - 1) // 2,
                center_y + (thickness - 1) // 2,
            ),
            fill=color,
        )
    else:
        # Длинная часть креста идет слева направо.
        draw.rectangle(
            (0, center_y - half, width - 1, center_y + (thickness - 1) // 2),
            fill=color,
        )
        # Короткая перекладина проходит через середину изображения.
        arm_length = max(thickness, height // 4)
        arm_half = arm_length // 2
        draw.rectangle(
            (
                center_x - half,
                center_y - arm_half,
                center_x + (thickness - 1) // 2,
                center_y + (arm_length - 1) // 2,
            ),
            fill=color,
        )

    return result


def save_color_histogram(image, file_path, title):
    """Сохраняет график распределения красного, зеленого и синего каналов."""
    histogram = image.convert("RGB").histogram()
    values = range(256)

    plt.figure(figsize=(8, 4.5))
    plt.plot(values, histogram[0:256], color="red", label="Красный")
    plt.plot(values, histogram[256:512], color="green", label="Зеленый")
    plt.plot(values, histogram[512:768], color="blue", label="Синий")
    plt.title(title)
    plt.xlabel("Значение цвета")
    plt.ylabel("Количество пикселей")
    plt.xlim(0, 255)
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.tight_layout()

    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(file_path, dpi=140)
    plt.close()

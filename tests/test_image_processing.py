from PIL import Image

from image_processing import draw_cross, save_color_histogram


def test_vertical_cross():
    image = Image.new("RGB", (100, 80), "white")

    result = draw_cross(image, "vertical", "#ff0000")

    assert result.getpixel((50, 0)) == (255, 0, 0)
    assert image.getpixel((50, 0)) == (255, 255, 255)


def test_horizontal_cross():
    image = Image.new("RGB", (100, 80), "white")

    result = draw_cross(image, "horizontal", "#0000ff")

    assert result.getpixel((0, 40)) == (0, 0, 255)


def test_save_histogram(tmp_path):
    image = Image.new("RGB", (100, 80), "white")
    file_path = tmp_path / "histogram.png"

    save_color_histogram(image, file_path, "Test")

    assert file_path.exists()
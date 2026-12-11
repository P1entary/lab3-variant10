import io
import os
import random
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from fastapi.templating import Jinja2Templates
from PIL import Image, UnidentifiedImageError

from image_processing import draw_cross, save_color_histogram


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
RESULT_DIR = STATIC_DIR / "results"
GRAPH_DIR = STATIC_DIR / "graphs"

# Папки для результатов создаются автоматически при запуске.
for folder in (UPLOAD_DIR, RESULT_DIR, GRAPH_DIR):
    folder.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Лабораторная работа № 3 — вариант 10")
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "lab3-local-secret-key"),
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Показывает форму загрузки изображения."""
    first_number = random.randint(1, 9)
    second_number = random.randint(1, 9)
    request.session["captcha_answer"] = str(first_number + second_number)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "captcha_question": f"{first_number} + {second_number} = ?",
            "error": "",
        },
    )


@app.post("/process", response_class=HTMLResponse)
async def process_image(
    request: Request,
    image: UploadFile = File(...),
    orientation: str = Form(...),
    color: str = Form(...),
    captcha_answer: str = Form(...),
):

    correct_answer = request.session.pop("captcha_answer", None)
    if correct_answer is None or captcha_answer.strip() != correct_answer:
        error = "Неправильный ответ на проверочный пример. Попробуйте ещё раз."
        return await show_form(request, error, 400)

    if not image.filename:
        return await show_form(request, "Выберите изображение.", 400)

    file_bytes = await image.read(8 * 1024 * 1024 + 1)
    await image.close()

    if len(file_bytes) > 8 * 1024 * 1024:
        return await show_form(request, "Размер файла не должен превышать 8 МБ.", 400)

    try:
        with Image.open(io.BytesIO(file_bytes)) as uploaded_image:
            if uploaded_image.format not in ("PNG", "JPEG", "WEBP"):
                raise ValueError("Поддерживаются форматы PNG, JPG и WEBP.")
            original_image = uploaded_image.convert("RGB")
    except (UnidentifiedImageError, OSError):
        return await show_form(request, "Не удалось открыть изображение.", 400)
    except ValueError as error:
        return await show_form(request, str(error), 400)

    try:
        result_image = draw_cross(original_image, orientation, color)
    except ValueError as error:
        return await show_form(request, str(error), 400)

    file_id = uuid.uuid4().hex
    original_path = UPLOAD_DIR / f"{file_id}_original.png"
    result_path = RESULT_DIR / f"{file_id}_result.png"
    original_graph_path = GRAPH_DIR / f"{file_id}_original.png"
    result_graph_path = GRAPH_DIR / f"{file_id}_result.png"

    original_image.save(original_path)
    result_image.save(result_path)
    save_color_histogram(
        original_image, original_graph_path, "Распределение цветов исходного изображения"
    )
    save_color_histogram(
        result_image, result_graph_path, "Распределение цветов нового изображения"
    )

    direction_name = "вертикальный" if orientation == "vertical" else "горизонтальный"

    return templates.TemplateResponse(
        request=request,
        name="result.html",
        context={
            "original_image": request.url_for("static", path=f"/uploads/{original_path.name}"),
            "result_image": request.url_for("static", path=f"/results/{result_path.name}"),
            "original_graph": request.url_for("static", path=f"/graphs/{original_graph_path.name}"),
            "result_graph": request.url_for("static", path=f"/graphs/{result_graph_path.name}"),
            "direction_name": direction_name,
            "color": color,
        },
    )


async def show_form(request: Request, error: str, status_code: int):
    first_number = random.randint(1, 9)
    second_number = random.randint(1, 9)
    request.session["captcha_answer"] = str(first_number + second_number)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "captcha_question": f"{first_number} + {second_number} = ?",
            "error": error,
        },
        status_code=status_code,
    )

"""ReleasePulse API: REST-шар між дашбордом і PostgreSQL."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .db import rows
from .routers import artists, charts, genres, promo, quality
from .schemas import ErrorResponse

ERRORS = {400: "bad_request", 404: "not_found", 422: "validation_error", 500: "internal_error",
          503: "db_unavailable"}

app = FastAPI(
    title="ReleasePulse API",
    version="1.0.0",
    description="Аналітика музичного стрімінгу та ефективності релізів: чарти Spotify, "
                "метадані Deezer і промо-кампанії лейблу.",
    responses={c: {"model": ErrorResponse, "description": n} for c, n in ERRORS.items() if c != 404},
)
for r in (charts, genres, artists, promo, quality):
    app.include_router(r.router)


@app.exception_handler(StarletteHTTPException)
async def http_error(_: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code,
                        content={"error": ERRORS.get(exc.status_code, "error"), "detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    msg = "; ".join(f"{'.'.join(map(str, e['loc'][1:]))}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=422, content={"error": "validation_error", "detail": msg})


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": "internal_error", "detail": str(exc)[:200]})


def custom_openapi():
    """Спільні відповіді з помилками виносяться в components/responses і підключаються через $ref."""
    if app.openapi_schema:
        return app.openapi_schema
    from fastapi.openapi.utils import get_openapi
    spec = get_openapi(title=app.title, version=app.version, description=app.description, routes=app.routes)
    names = {"400": "BadRequest", "404": "NotFound", "422": "ValidationError", "500": "InternalError",
             "503": "DbUnavailable"}
    err = {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}
    spec["components"]["responses"] = {
        names[c]: {"description": d, "content": err} for c, d in
        [("400", "Некоректні параметри (невідомий регіон, date_from > date_to)"),
         ("404", "Ресурс не знайдено"), ("422", "Помилка валідації типів параметрів"),
         ("500", "Внутрішня помилка сервера"), ("503", "База даних недоступна")]}
    for ops in spec["paths"].values():
        for op in ops.values():
            for code in list(op["responses"]):
                if code in names:
                    op["responses"][code] = {"$ref": f"#/components/responses/{names[code]}"}
    spec["components"]["schemas"].pop("HTTPValidationError", None)
    spec["components"]["schemas"].pop("ValidationError", None)
    app.openapi_schema = spec
    return spec


app.openapi = custom_openapi


@app.get("/health", tags=["Службові"], summary="Перевірка стану API і БД")
def health():
    regions = rows("meta_filters")
    return {"status": "ok", "regions": len(regions), "chart_entries": sum(r["entries"] for r in regions)}

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {"service": "CloudTasks", "version": "0.3.0"}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/about")
def about():
    return {
        "service": "CloudTasks",
        "purpose": "Учебный сервис управления задачами",
        "stage": "Первое серверное приложение",
    }


@router.get("/info")
def project_info():
    return {
        "project": "CloudTasks",
        "author": "aibekmusabek3-del",
        "lesson": 4,
        "description": "Учебный сервис управления задачами",
    }

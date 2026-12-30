import datetime as dt
import re
from pathlib import Path
from fastapi import APIRouter, Depends, Request, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.models.models import Log

from ..dal import get_attend_db
from ..models.users_models import User
from .login_router import get_current_user

# шаблони Jinja2
templates = Jinja2Templates(directory="app/templates")

router = APIRouter()

# ----------------------- list of open discs

@router.get("/disc/list")
async def get_disc_list(
    request: Request, 
    user: User=Depends(get_current_user)
):
    """ 
    Досліджує папку /data/public.
    Обирає ті папки, в яких є файл stud_filter.txt з рег. виразом, якому відповідає рядок user.username.
    """
    path = "/data/public"
    dirs = []
    for directory in Path(path).iterdir():
        if not directory.is_dir():
            continue

        # відкидає папку, що не вдповідає імені користувача 
        filter_path = directory / "stud_filter.txt"
        if filter_path.is_file():
            pattern = filter_path.read_text(encoding="utf-8")
            if re.search(pattern, user.username) is None:
                continue

        dirs.append(directory.name)

    return templates.TemplateResponse(request, "disc/list.html", {"dirs": dirs})


# ------------------- Лог перегляду лекцій (JSON)

@router.post("/disc/log")
async def post_disc_log (
    request: Request,
    user: User=Depends(get_current_user),
    db: Session = Depends(get_attend_db),
):
    body = await request.body()
    log = Log(username=user.username,
              when=dt.datetime.now(),
              body=body.decode('utf-8'))
    db.add(log)
    db.commit()

    print(log)
    return Response(status_code=204)


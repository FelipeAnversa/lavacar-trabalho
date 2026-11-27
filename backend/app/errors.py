from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as HTTPErro


def resposta(codigo: int, msg: str, detalhes=None):
    erro = {"codigo": codigo, "mensagem": msg}
    if detalhes:
        erro["detalhes"] = detalhes
    return JSONResponse({"erro": erro}, status_code=codigo)


def registrar(app: FastAPI):
    """Erros sempre em JSON: {"erro": {"codigo", "mensagem", "detalhes"?}}"""
    @app.exception_handler(HTTPErro)
    async def _http(_: Request, e):
        return resposta(e.status_code, str(e.detail))

    @app.exception_handler(RequestValidationError)
    async def _val(_: Request, e):
        det = [{"campo": ".".join(map(str, x["loc"][1:])), "mensagem": x["msg"].removeprefix("Value error, ")}
               for x in e.errors()]
        return resposta(422, "Dados inválidos", det)

    @app.exception_handler(IntegrityError)
    async def _int(_: Request, e):
        return resposta(409, "Registro duplicado ou violação de integridade")

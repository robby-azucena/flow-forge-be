from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from loguru import logger
from starlette.status import HTTP_200_OK

router = APIRouter()
tag = "Health check"


@cbv(router)
class HealthCheckerController:
    @router.get("/", tags=[tag], dependencies=[])
    def health_check(self) -> JSONResponse:
        logger.info("Health check: API is OK")
        return JSONResponse("API is OK", status_code=HTTP_200_OK)

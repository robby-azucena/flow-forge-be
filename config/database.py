from loguru import logger
from sqlalchemy import Engine, create_engine
from sqlmodel import SQLModel, Session

from config.settings import settings


class DBConn:
    def __init__(self, conn_str: str) -> None:
        self.conn_str = conn_str
        self.engine: Engine | None = None

    def get_engine(self) -> Engine:
        logger.info("DB Get Engine")
        if self.engine is None:
            logger.info("Engine is defined.")
            self.engine = create_engine(self.conn_str)

        return self.engine

    def get_session(self) -> Session:
        return Session(self.get_engine())

    def initialize(self) -> None:
        logger.info("DB Initializing...")
        SQLModel.metadata.create_all(self.get_engine())


db = DBConn(settings.DB_CONNECT_STRING)

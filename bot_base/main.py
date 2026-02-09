import warnings
from typing import Optional

from telegram import Update, BotCommand
from telegram.ext import Application
from telegram.request import HTTPXRequest

from .logger_config import check_logs, setup_logger, logger
from .error_handler import error_callback

warnings.filterwarnings("ignore")


def make_post_init(commands: Optional[list[tuple[str, str]]] = None):
    async def _post_init(app: Application):
        if commands:
            cmd_objs = [BotCommand(cmd, desc) for cmd, desc in commands]
            await app.bot.set_my_commands(cmd_objs)  # type: ignore[attr-defined]

    return _post_init


def create_app(token: str, commands: Optional[list[tuple[str, str]]] = None):
    """
    Crea una instancia de la aplicación de Telegram.

    Args:
        commands (List[str,str], optional): Lista de comandos para el bot. Defaults to None.
        token (str): Token del bot de Telegram.

    Returns:
        Application: Instancia de la aplicación de Telegram.
    """
    request = HTTPXRequest(
        connect_timeout=20,
        read_timeout=60,
        write_timeout=20,
        pool_timeout=20,
    )
    return Application.builder().token(token).request(request).post_init(make_post_init(commands)).build()


def run_bot(app: Application, id_logs: str, add_handlers=None, add_jobs=None):
    job = app.job_queue

    if add_handlers:
        add_handlers(app)
    app.add_error_handler(error_callback)

    if add_jobs:
        add_jobs(job)

    job.run_repeating(check_logs, interval=60, first=1)
    logger.warning("Application started")
    try:
        app.run_polling(allowed_updates=Update.ALL_TYPES)
    except Exception as ex:
        logger.error(ex)


def main(id_logs: str, thread_id: Optional[int], name: str, token: str,
         commands: Optional[list[tuple[str, str]]] = None,
         add_handlers=None,
         add_jobs=None) -> Application:
    setup_logger(id_logs=id_logs, thread_id=thread_id, prefix=name)
    my_app = create_app(token, commands=commands)
    run_bot(
        app=my_app,
        id_logs=id_logs,
        add_handlers=add_handlers,
        add_jobs=add_jobs
    )
    return my_app

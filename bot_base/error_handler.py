import traceback
from telegram.error import BadRequest, Conflict, NetworkError
from .logger_config import logger


async def error_callback(_, context):
    err = context.error

    # Si por lo que sea no hay error, no hagas nada
    if err is None:
        logger.warning("Error handler called with context.error=None")
        return

    if isinstance(err, BadRequest):
        logger.warning("BadRequest -> %s", err, exc_info=err)
        return

    if isinstance(err, NetworkError):
        msg = str(err)

        # ruido típico: desconexión / lectura rota
        if (
                "httpx.ReadError" in msg
                or "httpx.RemoteProtocolError" in msg
                or "Server disconnected without sending a response" in msg
        ):
            return
        # Importante: NO tirar el bot por cortes transitorios de red
        logger.warning("NetworkError -> %s", msg)
        return

    if isinstance(err, Conflict):
        # Conflict suele indicar dos instancias del bot haciendo polling
        logger.error("Conflicto -> %s", err, exc_info=err)
        return

    # Cualquier otra cosa: bug tuyo o caso raro -> error con traceback
    logger.error("Otro error -> %s", err, exc_info=err)

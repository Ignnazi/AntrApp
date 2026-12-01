from contextlib import contextmanager
from typing import Iterator

from sqlmodel import Session, SQLModel, create_engine

from .configuracion import ruta_bd
from .modelos import ConfiguracionEvaluador

_motor = None


def obtener_motor():
    global _motor
    if _motor is None:
        _motor = create_engine(
            f"sqlite:///{ruta_bd()}",
            connect_args={"check_same_thread": False},
        )
    return _motor


def reiniciar_motor() -> None:
    global _motor
    if _motor is not None:
        _motor.dispose()
    _motor = None


def iniciar_bd() -> None:
    motor = obtener_motor()
    SQLModel.metadata.create_all(motor)
    with Session(motor) as sesion:
        if sesion.get(ConfiguracionEvaluador, 1) is None:
            sesion.add(ConfiguracionEvaluador(id=1))
            sesion.commit()


@contextmanager
def ambito_sesion() -> Iterator[Session]:
    with Session(obtener_motor()) as sesion:
        yield sesion


def obtener_sesion() -> Iterator[Session]:
    with Session(obtener_motor()) as sesion:
        yield sesion

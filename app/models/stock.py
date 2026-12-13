from sqlalchemy import (
    String,
    Integer,
    Float,
    BigInteger,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class StockData(Base):

    __tablename__ = "stock_data"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    brs_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        index=True,
        nullable=False,
    )

    time: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    l18: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    l30: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    isin: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True,
    )

    cs_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cs: Mapped[str | None] = mapped_column(String(100), nullable=True)

    z: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bvol: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mv: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    eps: Mapped[float | None] = mapped_column(Float, nullable=True)
    pe: Mapped[float | None] = mapped_column(Float, nullable=True)

    tmin: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tmax: Mapped[int | None] = mapped_column(Integer, nullable=True)

    pmin: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pmax: Mapped[int | None] = mapped_column(Integer, nullable=True)

    py: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pf: Mapped[int | None] = mapped_column(Integer, nullable=True)

    pl: Mapped[int | None] = mapped_column(Integer, nullable=True)
    plc: Mapped[int | None] = mapped_column(Integer, nullable=True)
    plp: Mapped[float | None] = mapped_column(Float, nullable=True)

    pc: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pcc: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pcp: Mapped[float | None] = mapped_column(Float, nullable=True)

    tno: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tvol: Mapped[BigInteger | None] = mapped_column(BigInteger, nullable=True)
    tval: Mapped[BigInteger | None] = mapped_column(BigInteger, nullable=True)

from fastapi import (
    APIRouter,
    Depends,
    Request,
    HTTPException,
    Query,
)

from fastapi.templating import Jinja2Templates

from sqlalchemy import select, func
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.stock import StockData
from app.integrations.brsapi.client import BrsApiClient ,BrsApiError



router = APIRouter(
    prefix="/stocks",
    tags=["Stocks"],
)

templates = Jinja2Templates(
    directory="app/templates"
)


# --------------------------------------------------
# Dependencies
# --------------------------------------------------

def get_brs_client(request: Request) -> BrsApiClient:

    return request.app.state.brs_client


# --------------------------------------------------
# HTML Pages
# --------------------------------------------------

@router.get("/")
def stocks_page(
    request: Request,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    search: str | None = None,
):

    per_page = 50
    offset = (page - 1) * per_page

    query = select(StockData)

    if search:
        query = query.where(
            StockData.l18.contains(search)
            | StockData.l30.contains(search)
            | StockData.isin.contains(search)
        )

    # Total count
    count_query = select(func.count()).select_from(
        query.subquery()
    )

    total_result = db.execute(count_query)
    total = total_result.scalar_one()

    # Get stocks
    query = (
        query
        .order_by(StockData.l18)
        .offset(offset)
        .limit(per_page)
    )

    result = db.execute(query)

    stocks = result.scalars().all()

    return templates.TemplateResponse(
        request=request,
        name="stocks/index.html",
        context={
            "active_page": "stocks",
            "stocks": stocks,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page,
            "search": search or "",
        },
    )


# --------------------------------------------------
# API Routes
# --------------------------------------------------

@router.get("/api")
def get_stocks(
    db: Session = Depends(get_db),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):

    result = db.execute(
        select(StockData)
        .order_by(StockData.l18)
        .offset(offset)
        .limit(limit)
    )

    return result.scalars().all()


@router.get("/api/{brs_id}")
def get_stock(
    brs_id: int,
    db: Session = Depends(get_db),
):

    result = db.execute(
        select(StockData).where(
            StockData.brs_id == brs_id
        )
    )

    stock = result.scalar_one_or_none()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Stock not found",
        )

    return stock


# --------------------------------------------------
# Sync from BrsApi
# --------------------------------------------------


@router.post("/sync")
async def sync_stocks(
    db: Session = Depends(get_db),
    client: BrsApiClient = Depends(get_brs_client),
):
    BATCH_SIZE = 25

    try:
        # 1. Fetch stock data from BrsApi asynchronously
        stocks = await client.get_all_symbols()

        if not stocks:
            return {
                "success": True,
                "received": 0,
                "saved": 0,
                "message": "No stock data received.",
            }

        # 2. Get allowed database columns
        allowed_columns = {
            column.name
            for column in StockData.__table__.columns
        }

        # 3. Prepare and validate records
        # Using a dictionary also removes duplicate brs_id values.
        unique_rows = {}

        for stock in stocks:
            if not isinstance(stock, dict):
                continue

            brs_id = stock.get("id")
            l18 = stock.get("l18")

            if brs_id is None or l18 is None or not str(l18).strip():
                continue

            try:
                brs_id = int(brs_id)
            except (TypeError, ValueError):
                continue

            row = {
                "brs_id": brs_id,
            }

            for key, value in stock.items():
                if key in allowed_columns and key not in ("id", "brs_id"):
                    row[key] = value

            unique_rows[brs_id] = row

        rows = list(unique_rows.values())

        if not rows:
            return {
                "success": True,
                "received": len(stocks),
                "saved": 0,
                "message": "No valid stock records found.",
            }

        # 4. Prepare columns to update on conflict
        update_column_names = [
            column.name
            for column in StockData.__table__.columns
            if column.name not in ("id", "brs_id")
        ]

        # 5. Insert/update records in batches
        saved = 0

        for start in range(0, len(rows), BATCH_SIZE):
            batch = rows[start:start + BATCH_SIZE]

            statement = insert(StockData).values(batch)

            update_columns = {
                column_name: getattr(statement.excluded, column_name)
                for column_name in update_column_names
            }

            statement = statement.on_conflict_do_update(
                index_elements=["brs_id"],
                set_=update_columns,
            )

            db.execute(statement)

            saved += len(batch)

        # 6. Commit all batches in one transaction
        db.commit()

        return {
            "success": True,
            "received": len(stocks),
            "valid": len(rows),
            "saved": saved,
            "message": "Stocks synchronized successfully.",
        }

    except BrsApiError as exc:
        db.rollback()

        raise HTTPException(
            status_code=502,
            detail=str(exc),
        )

    except Exception:
        db.rollback()
        raise

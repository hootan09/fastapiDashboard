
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
from app.models.user import User
from app.security.auth import require_user, require_admin
from fastapi.responses import RedirectResponse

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
    current_user: User = Depends(require_user),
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

    count_query = select(func.count()).select_from(query.subquery())
    total = db.execute(count_query).scalar_one()

    query = (
        query
        .order_by(StockData.l18)
        .offset(offset)
        .limit(per_page)
    )

    stocks = db.execute(query).scalars().all()

    # Get flash messages
    success = request.session.pop("success", None)
    error = request.session.pop("error", None)

    return templates.TemplateResponse(
        request=request,
        name="stocks/list.html",
        context={
            "page_title": "Stocks",
            "active_page": "stocks",
            "user": current_user,
            "stocks": stocks,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page,
            "search": search or "",
            "success": success,
            "error": error,
        },
    )


# --------------------------------------------------
# API Routes
# --------------------------------------------------

@router.get("/api")
def get_stocks(
    current_user: User = Depends(require_user),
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
    current_user: User = Depends(require_user),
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
    request: Request,
    db: Session = Depends(get_db),
    client: BrsApiClient = Depends(get_brs_client),
    current_user: User = Depends(require_admin),
):
    BATCH_SIZE = 25

    try:
        stocks = await client.get_all_symbols()

        if not stocks:
            request.session["success"] = "No stock data received."
            return RedirectResponse("/stocks", status_code=303)

        allowed_columns = {
            column.name
            for column in StockData.__table__.columns
        }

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

            row = {"brs_id": brs_id}

            for key, value in stock.items():
                if key in allowed_columns and key not in ("id", "brs_id"):
                    row[key] = value

            unique_rows[brs_id] = row

        rows = list(unique_rows.values())

        if not rows:
            request.session["success"] = "No valid stock records found."
            return RedirectResponse("/stocks", status_code=303)

        update_column_names = [
            column.name
            for column in StockData.__table__.columns
            if column.name not in ("id", "brs_id")
        ]

        saved = 0

        for start in range(0, len(rows), BATCH_SIZE):
            batch = rows[start:start + BATCH_SIZE]

            statement = insert(StockData).values(batch)

            update_columns = {
                name: getattr(statement.excluded, name)
                for name in update_column_names
            }

            statement = statement.on_conflict_do_update(
                index_elements=["brs_id"],
                set_=update_columns,
            )

            db.execute(statement)
            saved += len(batch)

        db.commit()

        request.session["success"] = (
            f"Stocks synchronized successfully! "
            f"Received: {len(stocks)}, "
            f"Valid: {len(rows)}, "
            f"Saved: {saved}."
        )

    except BrsApiError as exc:
        db.rollback()
        request.session["error"] = str(exc)

    except Exception:
        db.rollback()
        request.session["error"] = "An unexpected error occurred."

    return RedirectResponse("/stocks", status_code=303)

@router.get("/detail/{brs_id}")
def stock_details(
    request: Request,
    brs_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user),
):
    stock = db.execute(
        select(StockData).where(
            StockData.brs_id == brs_id
        )
    ).scalar_one_or_none()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Stock not found",
        )

    return templates.TemplateResponse(
        request=request,
        name="stocks/detail.html",
        context={
            "page_title": f"Stock Details - {stock.l18}",
            "active_page": "stocks",
            "user": current_user,
            "stock": stock,
        },
    )
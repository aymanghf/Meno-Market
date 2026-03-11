from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi.responses import HTMLResponse
from .database import Base, engine, get_db
from . import schemas, crud
from fastapi import Form
from typing import Optional
from fastapi import Request
from fastapi import Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Debt System API")

from fastapi import Request
from fastapi.responses import RedirectResponse

@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    path = request.url.path

    open_routes = {
        "/login",
        "/create-first-admin",
        "/docs",
        "/openapi.json",
        "/favicon.ico",
    }

    if (
        path not in open_routes
        and not path.startswith("/static")
        and request.cookies.get("logged_in") != "yes"
    ):
        return RedirectResponse(url="/login", status_code=303)

    response = await call_next(request)
    return response

SESSIONS = {}


def render_page(title: str, content: str) -> str:
    html_template = """
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Meno Market - __TITLE__</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
                font-family: Tahoma, Arial, sans-serif;
                background: linear-gradient(135deg, #0f172a, #111827 45%, #0b1120);
                color: #e5e7eb;
                min-height: 100vh;
            }
            .layout { display: flex; min-height: 100vh; }
            .sidebar {
                width: 260px;
                background: rgba(15, 23, 42, 0.85);
                border-left: 1px solid rgba(255,255,255,0.08);
                padding: 28px 20px;
            }
            .brand { font-size: 24px; font-weight: 700; margin-bottom: 10px; color: #ffffff; }
            .brand-sub { font-size: 13px; color: #94a3b8; margin-bottom: 28px; }
            .nav { display: flex; flex-direction: column; gap: 10px; }
            .nav a {
                text-decoration: none;
                color: #dbeafe;
                background: rgba(255,255,255,0.04);
                border: 1px solid rgba(255,255,255,0.06);
                padding: 14px 16px;
                border-radius: 14px;
            }
            .main { flex: 1; padding: 30px; }
            .topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; gap: 16px; }
            .page-title { font-size: 30px; font-weight: 800; color: #fff; }
            .page-subtitle { color: #94a3b8; margin-top: 6px; font-size: 14px; }
            .glass {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 22px;
            }
            .section { padding: 22px; margin-bottom: 22px; }
            .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; margin-bottom: 24px; }
            .card {
                padding: 20px;
                border-radius: 22px;
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.08);
            }
            .card-label { color: #93c5fd; font-size: 13px; margin-bottom: 12px; }
            .card-value { font-size: 30px; font-weight: 800; color: #fff; }
            .card-note { margin-top: 10px; color: #94a3b8; font-size: 13px; }
            .table-wrap { overflow-x: auto; border-radius: 18px; }
            table { width: 100%; border-collapse: collapse; }
            th {
                text-align: right;
                background: rgba(59,130,246,0.12);
                color: #bfdbfe;
                font-size: 14px;
                padding: 16px;
            }
            td {
                padding: 15px 16px;
                border-bottom: 1px solid rgba(255,255,255,0.06);
                color: #e5e7eb;
                font-size: 14px;
            }
            .actions { display: flex; flex-wrap: wrap; gap: 8px; }
            .btn, button {
                display: inline-block;
                border: none;
                text-decoration: none;
                cursor: pointer;
                padding: 11px 16px;
                border-radius: 12px;
                font-size: 14px;
                font-weight: 700;
            }
            .btn-primary, button {
                background: linear-gradient(135deg, #2563eb, #4f46e5);
                color: white;
            }
            .btn-secondary {
                background: rgba(255,255,255,0.06);
                color: #e5e7eb;
                border: 1px solid rgba(255,255,255,0.08);
            }
            .btn-danger {
                background: linear-gradient(135deg, #dc2626, #ef4444);
                color: white;
            }
            .badge {
                display: inline-block;
                padding: 7px 12px;
                border-radius: 999px;
                font-size: 12px;
                font-weight: 700;
            }
            .badge-blue { background: rgba(59,130,246,0.15); color: #93c5fd; }
            .badge-green { background: rgba(16,185,129,0.15); color: #86efac; }
            .badge-red { background: rgba(239,68,68,0.15); color: #fca5a5; }
            .empty {
                padding: 20px;
                text-align: center;
                color: #94a3b8;
                border: 1px dashed rgba(255,255,255,0.12);
                border-radius: 16px;
            }
            .alert {
                padding: 16px 18px;
                border-radius: 16px;
                margin-bottom: 18px;
                font-weight: 700;
            }
            .alert-success { background: rgba(16,185,129,0.12); color: #86efac; }
            .alert-error { background: rgba(239,68,68,0.12); color: #fca5a5; }
            .field { display: flex; flex-direction: column; gap: 8px; margin-bottom: 14px; }
            .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }
            input, select {
                width: 100%;
                padding: 14px;
                border-radius: 14px;
                border: 1px solid rgba(255,255,255,0.08);
                background: rgba(255,255,255,0.05);
                color: #fff;
            }
            .search-bar { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 18px; }
        </style>
    </head>
    <body>
        <div class="layout">
            <aside class="sidebar">
                <div class="brand">Meno Market</div>
                <div class="brand-sub">نظام إدارة المناديب</div>

                <nav class="nav">
                    <a href="/panel">الرئيسية</a>
                    <a href="/agents-page">المناديب</a>
                    <a href="/products-page">الأصناف</a>
                    <a href="/users-page">المستخدمون</a>
                    <a href="/add-agent">إضافة مندوب</a>
                    <a href="/add-product-page">إضافة صنف</a>
                    <a href="/add-user">إضافة مستخدم</a>
                    <a href="/logout">تسجيل الخروج</a>
                </nav>
            </aside>

            <main class="main">
                __CONTENT__
            </main>
        </div>
    </body>
    </html>
    """
    return html_template.replace("__TITLE__", title).replace("__CONTENT__", content)

@app.get("/")
def root():
    return RedirectResponse(url="/login", status_code=303)


@app.post("/agents", response_model=schemas.AgentOut)
def create_agent(agent: schemas.AgentCreate, db: Session = Depends(get_db)):
    return crud.create_agent(db, agent)


@app.get("/agents", response_model=list[schemas.AgentOut])
def list_agents(db: Session = Depends(get_db)):
    return crud.get_agents(db)


@app.post("/products", response_model=schemas.ProductOut)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    return crud.create_product(db, product)


@app.get("/products", response_model=list[schemas.ProductOut])
def list_products(db: Session = Depends(get_db)):
    return crud.get_products(db)


@app.post("/invoices")
def create_invoice(invoice: schemas.InvoiceCreate, db: Session = Depends(get_db)):
    return crud.create_invoice(db, invoice)


@app.post("/payments")
def create_payment(payment: schemas.PaymentCreate, db: Session = Depends(get_db)):
    return crud.create_payment(db, payment)


@app.get("/agents/{agent_id}/balance")
def get_balance(agent_id: int, db: Session = Depends(get_db)):
    return crud.get_agent_balance(db, agent_id)

@app.get("/agents/{agent_id}/statement")
def get_statement(agent_id: int, db: Session = Depends(get_db)):
    return crud.get_agent_statement(db, agent_id)

@app.get("/agents/{agent_id}", response_model=schemas.AgentOut)
def get_agent(agent_id: int, db: Session = Depends(get_db)):
    return crud.get_agent_by_id(db, agent_id)


@app.put("/agents/{agent_id}", response_model=schemas.AgentOut)
def edit_agent(agent_id: int, agent: schemas.AgentUpdate, db: Session = Depends(get_db)):
    return crud.update_agent(db, agent_id, agent)


@app.get("/products/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return crud.get_product_by_id(db, product_id)


@app.put("/products/{product_id}", response_model=schemas.ProductOut)
def edit_product(product_id: int, product: schemas.ProductUpdate, db: Session = Depends(get_db)):
    return crud.update_product(db, product_id, product)

@app.get("/panel", response_class=HTMLResponse)
def panel(request: Request, db: Session = Depends(get_db)):
    agents = crud.get_agents(db)
    products = crud.get_products(db)
    recent_movements = crud.get_recent_movements(db, limit=10)

    total_balances = 0
    for agent in agents:
        balance_data = crud.get_agent_balance(db, agent.id)
        total_balances += balance_data["balance"]

    movement_rows = ""
    for move in recent_movements:
        badge = (
            '<span class="badge badge-blue">فاتورة</span>'
            if move["type"] == "invoice"
            else '<span class="badge badge-green">سداد</span>'
        )

        movement_rows += f"""
        <tr>
            <td>{move["date"] or '-'}</td>
            <td>{move["agent_name"]}</td>
            <td>{badge}</td>
            <td>{move["description"]}</td>
            <td>{move["amount"]:.2f}</td>
        </tr>
        """

    if not movement_rows:
        movement_rows = """
        <tr>
            <td colspan="5">
                <div class="empty">لا توجد حركات حتى الآن</div>
            </td>
        </tr>
        """

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">لوحة التحكم</div>
            <div class="page-subtitle">متابعة المناديب والمديونيات والسداد من مكان واحد</div>
        </div>
        <a class="btn btn-primary" href="/add-agent">+ إضافة مندوب</a>
    </div>

    <div class="cards">
        <div class="card">
            <div class="card-label">إجمالي المديونيات</div>
            <div class="card-value">{total_balances:.2f}</div>
            <div class="card-note">إجمالي الرصيد على كل المناديب</div>
        </div>

        <div class="card">
            <div class="card-label">عدد المناديب</div>
            <div class="card-value">{len(agents)}</div>
            <div class="card-note">المسجلين داخل النظام</div>
        </div>

        <div class="card">
            <div class="card-label">عدد الأصناف</div>
            <div class="card-value">{len(products)}</div>
            <div class="card-note">الأصناف المتاحة للفواتير</div>
        </div>

        <div class="card">
            <div class="card-label">آخر تحديث</div>
            <div class="card-value">Live</div>
            <div class="card-note">البيانات محدثة الآن</div>
        </div>
    </div>

    <div class="glass section">
        <div class="topbar" style="margin-bottom:16px;">
            <div>
                <div style="font-size:20px;font-weight:800;">آخر الحركات</div>
                <div class="page-subtitle">أحدث الفواتير والسداد داخل النظام</div>
            </div>
        </div>

        <div class="table-wrap">
            <table>
                <tr>
                    <th>التاريخ</th>
                    <th>المندوب</th>
                    <th>النوع</th>
                    <th>الوصف</th>
                    <th>المبلغ</th>
                </tr>
                {movement_rows}
            </table>
        </div>
    </div>
    """

    return HTMLResponse(render_page("لوحة التحكم", content))

@app.get("/agents-page", response_class=HTMLResponse)
def agents_page(q: Optional[str] = None, db: Session = Depends(get_db)):
    if q and q.strip():
        agents = crud.search_agents(db, q.strip())
    else:
        agents = crud.get_agents(db)

    rows = ""

    for a in agents:
        balance_data = crud.get_agent_balance(db, a.id)
        balance = balance_data["balance"]

        if balance > 0:
            status_badge = '<span class="badge badge-red">عليه مديونية</span>'
        else:
            status_badge = '<span class="badge badge-green">منتظم</span>'

        rows += f"""
        <tr>
            <td>{a.id}</td>
            <td>{a.name}</td>
            <td>{a.phone or '-'}</td>
            <td>{a.area or '-'}</td>
            <td>{balance:.2f}</td>
            <td>{status_badge}</td>
            <td>
                <div class="actions">
                    <a class="btn btn-danger" href="/agents/{a.id}/reset-confirm">تصفير</a>
                    <a class="btn btn-secondary" href="/agent/{a.id}/statement-page">كشف الحساب</a>
                    <a class="btn btn-secondary" href="/agent/{a.id}/add-payment-page">دفعة</a>
                    <a class="btn btn-primary" href="/agent/{a.id}/add-invoice-page">فاتورة</a>
                    <a class="btn btn-secondary" href="/agents/{a.id}/edit-page">تعديل</a>

                    <form action="/agents/{a.id}/delete" method="post" style="display:inline;">
                        <button
                            type="submit"
                            class="btn btn-danger"
                            onclick="return confirm('هل أنت متأكد من حذف المندوب؟')"
                        >
                            حذف
                        </button>
                    </form>
                </div>
            </td>
        </tr>
        """

    if not rows:
        rows = """
        <tr>
            <td colspan="7">
                <div class="empty">لا يوجد مناديب أو لا توجد نتائج مطابقة</div>
            </td>
        </tr>
        """

    q_value = q or ""

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">المناديب</div>
            <div class="page-subtitle">إدارة الحسابات ومتابعة الرصيد الحالي لكل مندوب</div>
        </div>
        <a class="btn btn-primary" href="/add-agent">+ إضافة مندوب</a>
    </div>

    <div class="glass section">
        <form method="get" action="/agents-page" class="search-bar">
            <input
                type="text"
                name="q"
                value="{q_value}"
                placeholder="ابحث بالاسم أو الهاتف أو المنطقة"
            >
            <button type="submit">بحث</button>
            <a class="btn btn-secondary" href="/agents-page">إعادة ضبط</a>
        </form>

        <div class="table-wrap">
            <table>
                <tr>
                    <th>ID</th>
                    <th>الاسم</th>
                    <th>الموبايل</th>
                    <th>المنطقة</th>
                    <th>الرصيد</th>
                    <th>الحالة</th>
                    <th>الإجراءات</th>
                </tr>
                {rows}
            </table>
        </div>
    </div>
    """

    return HTMLResponse(render_page("المناديب", content))




@app.post("/create-agent", response_class=HTMLResponse)
def create_agent_form(
    name: str = Form(...),
    phone: str = Form(None),
    address: str = Form(None),
    area: str = Form(None),
    notes: str = Form(None),
    db: Session = Depends(get_db)
):
    agent = schemas.AgentCreate(
        name=name,
        phone=phone,
        address=address,
        area=area,
        notes=notes
    )
    crud.create_agent(db, agent)

    content = """
    <div class="glass section">
        <div class="page-title" style="font-size:24px;">تم إضافة المندوب بنجاح</div>
        <div class="page-subtitle" style="margin-top:10px;">أصبح المندوب متاحًا داخل النظام</div>

        <div class="actions" style="margin-top:20px;">
            <a class="btn btn-primary" href="/agents-page">عرض المناديب</a>
            <a class="btn btn-secondary" href="/add-agent">إضافة مندوب آخر</a>
        </div>
    </div>
    """
    return render_page("تم الحفظ", content)


@app.get("/agent/{agent_id}/statement-page", response_class=HTMLResponse)
def agent_statement_page(agent_id: int, db: Session = Depends(get_db)):
    data = crud.get_agent_statement(db, agent_id)

    rows = ""
    for m in data["movements"]:
        move_type = "فاتورة" if m["type"] == "invoice" else "سداد"
        badge = '<span class="badge badge-blue">فاتورة</span>' if m["type"] == "invoice" else '<span class="badge badge-green">سداد</span>'

        rows += f"""
        <tr>
            <td>{m["date"] or "-"}</td>
            <td>{badge}</td>
            <td>{m["description"]}</td>
            <td>{m["debit"]:.2f}</td>
            <td>{m["credit"]:.2f}</td>
            <td>{m["balance"]:.2f}</td>
        </tr>
        """

    if not rows:
        rows = """
        <tr>
            <td colspan="6">
                <div class="empty">لا توجد حركات على هذا المندوب</div>
            </td>
        </tr>
        """

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">كشف الحساب</div>
            
            <div class="page-subtitle">المندوب: {data["agent_name"]}</div>
        </div>
        <div class="actions">
            <a class="btn btn-secondary" href="#" onclick="window.print()">طباعة</a>
            <a class="btn btn-primary" href="/agent/{agent_id}/add-invoice-page">إضافة فاتورة</a>
            <a class="btn btn-secondary" href="/agent/{agent_id}/add-payment-page">تسجيل دفعة</a>
        </div>
    </div>

    <div class="cards">
        <div class="card">
            <div class="card-label">إجمالي المدين</div>
            <div class="card-value">{data["total_debit"]:.2f}</div>
        </div>

        <div class="card">
            <div class="card-label">إجمالي المسدد</div>
            <div class="card-value">{data["total_credit"]:.2f}</div>
        </div>

        <div class="card">
            <div class="card-label">الرصيد النهائي</div>
            <div class="card-value">{data["final_balance"]:.2f}</div>
        </div>
    </div>

    <div class="glass section">
        <div class="table-wrap">
            <table>
                <tr>
                    <th>التاريخ</th>
                    <th>النوع</th>
                    <th>الوصف</th>
                    <th>مدين</th>
                    <th>دائن</th>
                    <th>الرصيد</th>
                </tr>
                {rows}
            </table>
        </div>
    </div>
    """

    return render_page("كشف الحساب", content)

@app.get("/agent/{agent_id}/add-payment-page", response_class=HTMLResponse)
def add_payment_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تسجيل دفعة</div>
            <div class="page-subtitle">المندوب: {agent.name}</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/agent/{agent_id}/create-payment-form" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>المبلغ</label>
                    <input type="number" step="0.01" name="amount" placeholder="اكتب مبلغ السداد">
                </div>

                <div class="field">
                    <label>ملاحظات</label>
                    <input type="text" name="notes" placeholder="مثال: دفعة أولى">
                </div>
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ الدفعة</button>
                <a class="btn btn-secondary" href="/agent/{agent_id}/statement-page">رجوع</a>
            </div>
        </form>
    </div>
    """
    return render_page("تسجيل دفعة", content)

@app.post("/agent/{agent_id}/create-payment-form", response_class=HTMLResponse)
def create_payment_form(
    agent_id: int,
    amount: float = Form(...),
    notes: str = Form(None),
    db: Session = Depends(get_db)
):
    payment = schemas.PaymentCreate(
        agent_id=agent_id,
        amount=amount,
        notes=notes
    )
    crud.create_payment(db, payment)

    content = f"""
    <div class="glass section">
        <div class="page-title" style="font-size:24px;">تم تسجيل الدفعة بنجاح</div>
        <div class="page-subtitle" style="margin-top:10px;">تم خصم المبلغ من رصيد المندوب</div>

        <div class="actions" style="margin-top:20px;">
            <a class="btn btn-primary" href="/agent/{agent_id}/statement-page">عرض كشف الحساب</a>
            <a class="btn btn-secondary" href="/agents-page">رجوع للمناديب</a>
        </div>
    </div>
    """
    return render_page("تم تسجيل الدفعة", content)
@app.get("/agent/{agent_id}/add-invoice-page", response_class=HTMLResponse)
def add_invoice_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)
    products = crud.get_products(db)

    product_options = ""
    for product in products:
        product_options += f'<option value="{product.id}">{product.name} - {product.default_price}</option>'

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">إضافة فاتورة</div>
            <div class="page-subtitle">المندوب: {agent.name}</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/agent/{agent_id}/create-invoice-form" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>الصنف</label>
                    <select name="product_id">
                        {product_options}
                    </select>
                </div>

                <div class="field">
                    <label>الكمية</label>
                    <input type="number" step="0.01" name="quantity" placeholder="اكتب الكمية">
                </div>

                <div class="field">
                    <label>سعر الوحدة</label>
                    <input type="number" step="0.01" name="unit_price" placeholder="اكتب السعر">
                </div>

                <div class="field">
                    <label>نوع العملية</label>
                    <select name="payment_type">
                        <option value="credit">أجل</option>
                        <option value="cash">نقدي</option>
                    </select>
                </div>
            </div>

            <div class="field">
                <label>ملاحظات</label>
                <input type="text" name="notes" placeholder="أي ملاحظات على الفاتورة">
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ الفاتورة</button>
                <a class="btn btn-secondary" href="/agent/{agent_id}/statement-page">رجوع</a>
            </div>
        </form>
    </div>
    """
    return render_page("إضافة فاتورة", content)

@app.post("/agent/{agent_id}/create-invoice-form", response_class=HTMLResponse)
def create_invoice_form(
    agent_id: int,
    product_id: int = Form(...),
    quantity: float = Form(...),
    unit_price: float = Form(...),
    payment_type: str = Form(...),
    notes: str = Form(None),
    db: Session = Depends(get_db)
):
    invoice = schemas.InvoiceCreate(
        agent_id=agent_id,
        payment_type=payment_type,
        notes=notes,
        items=[
            schemas.InvoiceItemCreate(
                product_id=product_id,
                quantity=quantity,
                unit_price=unit_price
            )
        ]
    )

    crud.create_invoice(db, invoice)

    content = f"""
    <div class="glass section">
        <div class="page-title" style="font-size:24px;">تم حفظ الفاتورة بنجاح</div>
        <div class="page-subtitle" style="margin-top:10px;">تمت إضافة الحركة إلى حساب المندوب</div>

        <div class="actions" style="margin-top:20px;">
            <a class="btn btn-primary" href="/agent/{agent_id}/statement-page">عرض كشف الحساب</a>
            <a class="btn btn-secondary" href="/agents-page">رجوع للمناديب</a>
        </div>
    </div>
    """
    return render_page("تم حفظ الفاتورة", content)

@app.get("/add-product-page", response_class=HTMLResponse)
def add_product_page():
    content = """
    <div class="topbar">
        <div>
            <div class="page-title">إضافة صنف جديد</div>
            <div class="page-subtitle">أضف الصنف وسعره الافتراضي لاستخدامه في الفواتير</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/create-product-form" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>اسم الصنف</label>
                    <input name="name" placeholder="مثال: كرتونة عصير">
                </div>

                <div class="field">
                    <label>الكود</label>
                    <input name="code" placeholder="مثال: A01">
                </div>

                <div class="field">
                    <label>الوحدة</label>
                    <input name="unit" placeholder="مثال: كرتونة">
                </div>

                <div class="field">
                    <label>السعر الافتراضي</label>
                    <input type="number" step="0.01" name="default_price" placeholder="150">
                </div>
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ الصنف</button>
                <a class="btn btn-secondary" href="/panel">رجوع</a>
            </div>
        </form>
    </div>
    """
    return render_page("إضافة صنف", content)

@app.post("/create-product-form", response_class=HTMLResponse)
def create_product_form(
    name: str = Form(...),
    code: str = Form(None),
    unit: str = Form(None),
    default_price: float = Form(...),
    db: Session = Depends(get_db)
):
    product = schemas.ProductCreate(
        name=name,
        code=code,
        unit=unit,
        default_price=default_price
    )
    crud.create_product(db, product)

    content = """
    <div class="glass section">
        <div class="page-title" style="font-size:24px;">تم إضافة الصنف بنجاح</div>
        <div class="page-subtitle" style="margin-top:10px;">يمكنك الآن استخدامه داخل الفواتير</div>

        <div class="actions" style="margin-top:20px;">
            <a class="btn btn-primary" href="/add-product-page">إضافة صنف آخر</a>
            <a class="btn btn-secondary" href="/panel">العودة للرئيسية</a>
        </div>
    </div>
    """
    return render_page("تم الحفظ", content)

@app.get("/agents-page", response_class=HTMLResponse)
def agents_page(q: Optional[str] = None, db: Session = Depends(get_db)):
    if q and q.strip():
        agents = crud.search_agents(db, q.strip())
    else:
        agents = crud.get_agents(db)

    rows = ""
    for a in agents:
        balance_data = crud.get_agent_balance(db, a.id)
        balance = balance_data["balance"]

        if balance > 0:
            status_badge = '<span class="badge badge-red">عليه مديونية</span>'
        else:
            status_badge = '<span class="badge badge-green">منتظم</span>'

        rows += f"""
        <tr>
            <td>{a.id}</td>
            <td>{a.name}</td>
            <td>{a.phone or '-'}</td>
            <td>{a.area or '-'}</td>
            <td>{balance:.2f}</td>
            <td>{status_badge}</td>
            <td>
    <div class="actions">
        <a class="btn btn-secondary" href="/agent/{a.id}/statement-page">كشف الحساب</a>
        <a class="btn btn-secondary" href="/agent/{a.id}/add-payment-page">دفعة</a>
        <a class="btn btn-primary" href="/agent/{a.id}/add-invoice-page">فاتورة</a>
        <a class="btn btn-secondary" href="/agents/{a.id}/edit-page">تعديل</a>

        <form action="/agents/{a.id}/delete" method="post" style="display:inline;">
            <button type="submit" onclick="return confirm('هل أنت متأكد من حذف المندوب؟')">حذف</button>
        </form>
    </div>
</td>
        </tr>
        """

    if not rows:
        rows = """
        <tr>
            <td colspan="7">
                <div class="empty">لا يوجد نتائج مطابقة</div>
            </td>
        </tr>
        """

    q_value = q or ""

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">المناديب</div>
            <div class="page-subtitle">إدارة الحسابات ومتابعة الرصيد الحالي لكل مندوب</div>
        </div>
        <a class="btn btn-primary" href="/add-agent">+ إضافة مندوب</a>
    </div>

    <div class="glass section">
        <form method="get" action="/agents-page" class="search-bar">
            <input type="text" name="q" value="{q_value}" placeholder="ابحث بالاسم أو الهاتف أو المنطقة">
            <button type="submit">بحث</button>
            <a class="btn btn-secondary" href="/agents-page">إعادة ضبط</a>
        </form>

        <div class="table-wrap">
            <table>
                <tr>
                    <th>ID</th>
                    <th>الاسم</th>
                    <th>الموبايل</th>
                    <th>المنطقة</th>
                    <th>الرصيد</th>
                    <th>الحالة</th>
                    <th>الإجراءات</th>
                </tr>
                {rows}
            </table>
        </div>
    </div>
    """

    return render_page("المناديب", content)

@app.get("/products-page", response_class=HTMLResponse)
def products_page(db: Session = Depends(get_db)):
    products = crud.get_products(db)

    rows = ""
    for p in products:
        rows += f"""
        <tr>
            <td>{p.id}</td>
            <td>{p.name}</td>
            <td>{p.code or '-'}</td>
            <td>{p.unit or '-'}</td>
            <td>{p.default_price:.2f}</td>
            <td>
                <div class="actions">
                    <a class="btn btn-secondary" href="/products/{p.id}/edit-page">تعديل</a>

                    <form action="/products/{p.id}/delete" method="post" style="display:inline;">
                        <button
                            type="submit"
                            class="btn btn-danger"
                            onclick="return confirm('هل أنت متأكد من حذف الصنف؟')"
                        >
                            حذف
                        </button>
                    </form>
                </div>
            </td>
        </tr>
        """

    if not rows:
        rows = """
        <tr>
            <td colspan="6">
                <div class="empty">لا توجد أصناف حتى الآن</div>
            </td>
        </tr>
        """

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">أصناف Meno Market</div>
            <div class="page-subtitle">إدارة الأصناف والأسعار الافتراضية</div>
        </div>
        <a class="btn btn-primary" href="/add-product-page">+ إضافة صنف</a>
    </div>

    <div class="glass section">
        <div class="table-wrap">
            <table>
                <tr>
                    <th>ID</th>
                    <th>الاسم</th>
                    <th>الكود</th>
                    <th>الوحدة</th>
                    <th>السعر</th>
                    <th>الإجراءات</th>
                </tr>
                {rows}
            </table>
        </div>
    </div>
    """

    return HTMLResponse(render_page("الأصناف", content))

@app.get("/products/{product_id}/edit-page", response_class=HTMLResponse)
def edit_product_page(product_id: int, db: Session = Depends(get_db)):
    product = crud.get_product_by_id(db, product_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تعديل صنف</div>
            <div class="page-subtitle">تحديث بيانات الصنف</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/products/{product_id}/edit-form" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>اسم الصنف</label>
                    <input name="name" value="{product.name}">
                </div>

                <div class="field">
                    <label>الكود</label>
                    <input name="code" value="{product.code or ''}">
                </div>

                <div class="field">
                    <label>الوحدة</label>
                    <input name="unit" value="{product.unit or ''}">
                </div>

                <div class="field">
                    <label>السعر الافتراضي</label>
                    <input type="number" step="0.01" name="default_price" value="{product.default_price}">
                </div>
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ التعديل</button>
                <a class="btn btn-secondary" href="/products-page">رجوع</a>
            </div>
        </form>
    </div>
    """
    return render_page("تعديل صنف", content)

@app.post("/products/{product_id}/edit-form", response_class=HTMLResponse)
def edit_product_form(
    product_id: int,
    name: str = Form(...),
    code: str = Form(None),
    unit: str = Form(None),
    default_price: float = Form(...),
    db: Session = Depends(get_db)
):
    product_data = schemas.ProductUpdate(
        name=name,
        code=code,
        unit=unit,
        default_price=default_price
    )

    crud.update_product(db, product_id, product_data)

    content = """
    <div class="alert alert-success">تم تعديل الصنف بنجاح</div>
    <div class="glass section">
        <div class="actions">
            <a class="btn btn-primary" href="/products-page">العودة إلى الأصناف</a>
        </div>
    </div>
    """
    return render_page("تم التعديل", content)

@app.get("/login", response_class=HTMLResponse)
def login_page():
    content = """
    <div style="max-width:480px;margin:60px auto;">
        <div class="glass section">
            <div class="page-title" style="font-size:26px;">تسجيل الدخول</div>
            <div class="page-subtitle" style="margin-bottom:20px;">ادخل إلى لوحة التحكم</div>

            <form action="/login" method="post">
                <div class="field">
                    <label>اسم المستخدم</label>
                    <input name="username" placeholder="admin">
                </div>

                <div class="field">
                    <label>كلمة المرور</label>
                    <input type="password" name="password" placeholder="••••••••">
                </div>

                <div class="actions" style="margin-top:16px;">
                    <button type="submit">دخول</button>
                </div>
            </form>
        </div>
    </div>
    """
    return render_page("تسجيل الدخول", content)

@app.post("/login", response_class=HTMLResponse)
def do_login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = crud.authenticate_user(db, username, password)

    if user:
        response = RedirectResponse(url="/panel", status_code=303)
        response.set_cookie("logged_in", "yes", httponly=True, samesite="lax")
        response.set_cookie("username", user.username, httponly=True, samesite="lax")
        response.set_cookie("role", user.role, httponly=True, samesite="lax")
        return response

    content = """
    <div style="max-width:420px;margin:60px auto;">
        <div class="alert alert-error">اسم المستخدم أو كلمة المرور غير صحيحة</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-primary" href="/login">المحاولة مرة أخرى</a>
            </div>
        </div>
    </div>
    """
    return HTMLResponse(render_page("فشل الدخول", content))

@app.get("/", response_class=HTMLResponse)
def root():
    content = """
    <div style="max-width:700px;margin:80px auto;text-align:center;">
        <div class="page-title">DebtFlow</div>
        <div class="page-subtitle" style="margin-top:12px;">
            نظام حديث لإدارة مديونيات المناديب
        </div>

        <div class="actions" style="justify-content:center;margin-top:28px;">
            <a class="btn btn-primary" href="/login">تسجيل الدخول</a>
            <a class="btn btn-secondary" href="/panel">دخول مباشر للتجربة</a>
        </div>
    </div>
    """
    return render_page("DebtFlow", content)

@app.get("/agents/{agent_id}/edit-page", response_class=HTMLResponse)
def edit_agent_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تعديل مندوب</div>
            <div class="page-subtitle">تحديث بيانات المندوب</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/agents/{agent_id}/edit-form" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>اسم المندوب</label>
                    <input name="name" value="{agent.name}">
                </div>

                <div class="field">
                    <label>رقم الموبايل</label>
                    <input name="phone" value="{agent.phone or ''}">
                </div>

                <div class="field">
                    <label>العنوان</label>
                    <input name="address" value="{agent.address or ''}">
                </div>

                <div class="field">
                    <label>المنطقة</label>
                    <input name="area" value="{agent.area or ''}">
                </div>
            </div>

            <div class="field">
                <label>ملاحظات</label>
                <input name="notes" value="{agent.notes or ''}">
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ التعديل</button>
                <a class="btn btn-secondary" href="/agents-page">رجوع</a>
            </div>
        </form>
    </div>
    """
    return HTMLResponse(render_page("تعديل مندوب", content))

@app.post("/agents/{agent_id}/edit-form", response_class=HTMLResponse)
def edit_agent_form(
    agent_id: int,
    name: str = Form(...),
    phone: str = Form(None),
    address: str = Form(None),
    area: str = Form(None),
    notes: str = Form(None),
    db: Session = Depends(get_db)
):
    agent_data = schemas.AgentUpdate(
        name=name,
        phone=phone,
        address=address,
        area=area,
        notes=notes
    )

    crud.update_agent(db, agent_id, agent_data)

    content = """
    <div class="alert alert-success">تم تعديل بيانات المندوب بنجاح</div>
    <div class="glass section">
        <div class="actions">
            <a class="btn btn-primary" href="/agents-page">العودة إلى المناديب</a>
        </div>
    </div>
    """
    return HTMLResponse(render_page("تم التعديل", content))

@app.post("/agents/{agent_id}/delete", response_class=HTMLResponse)
def delete_agent_form(agent_id: int, db: Session = Depends(get_db)):

    try:
        crud.delete_agent(db, agent_id)

        message = """
        <div class="alert alert-success">
        تم حذف المندوب بنجاح
        </div>
        """

    except Exception as e:

        message = f"""
        <div class="alert alert-error">
        {str(e)}
        </div>
        """

    content = f"""
    {message}

    <div class="glass section">
        <a class="btn btn-primary" href="/agents-page">العودة إلى المناديب</a>
    </div>
    """

    return HTMLResponse(render_page("حذف مندوب", content))

@app.get("/agents/{agent_id}/edit-page", response_class=HTMLResponse)
def edit_agent_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تعديل مندوب</div>
            <div class="page-subtitle">تحديث بيانات المندوب</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/agents/{agent_id}/edit-form" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>اسم المندوب</label>
                    <input name="name" value="{agent.name}">
                </div>

                <div class="field">
                    <label>رقم الموبايل</label>
                    <input name="phone" value="{agent.phone or ''}">
                </div>

                <div class="field">
                    <label>العنوان</label>
                    <input name="address" value="{agent.address or ''}">
                </div>

                <div class="field">
                    <label>المنطقة</label>
                    <input name="area" value="{agent.area or ''}">
                </div>
            </div>

            <div class="field">
                <label>ملاحظات</label>
                <input name="notes" value="{agent.notes or ''}">
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ التعديل</button>
                <a class="btn btn-secondary" href="/agents-page">رجوع</a>
            </div>
        </form>
    </div>
    """

    return HTMLResponse(render_page("تعديل مندوب", content))

@app.post("/agents/{agent_id}/edit-form", response_class=HTMLResponse)
def edit_agent_form(
    agent_id: int,
    name: str = Form(...),
    phone: str = Form(None),
    address: str = Form(None),
    area: str = Form(None),
    notes: str = Form(None),
    db: Session = Depends(get_db)
):
    agent_data = schemas.AgentUpdate(
        name=name,
        phone=phone,
        address=address,
        area=area,
        notes=notes
    )

    crud.update_agent(db, agent_id, agent_data)

    content = """
    <div class="alert alert-success">تم تعديل بيانات المندوب بنجاح</div>
    <div class="glass section">
        <div class="actions">
            <a class="btn btn-primary" href="/agents-page">العودة إلى المناديب</a>
        </div>
    </div>
    """

    return HTMLResponse(render_page("تم التعديل", content))

@app.get("/agents/{agent_id}/reset-confirm", response_class=HTMLResponse)
def reset_agent_confirm_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)
    balance_data = crud.get_agent_balance(db, agent_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تصفير حساب مندوب</div>
            <div class="page-subtitle">هذه العملية ستحذف كل الفواتير والدفعات الخاصة بالمندوب</div>
        </div>
    </div>

    <div class="glass section">
        <div class="alert alert-error">
            تحذير: أنت على وشك تصفير كل بيانات الحساب للمندوب <strong>{agent.name}</strong>
            <br><br>
            الرصيد الحالي: <strong>{balance_data["balance"]:.2f}</strong>
            <br>
            بعد التصفير سيتم حذف كل الحركات نهائيًا.
        </div>

        <form action="/agents/{agent_id}/reset" method="post">
            <div class="actions" style="margin-top:20px;">
                <button type="submit" class="btn btn-danger">
                    تأكيد تصفير الحساب
                </button>
                <a class="btn btn-secondary" href="/agents-page">إلغاء</a>
            </div>
        </form>
    </div>
    """

    return HTMLResponse(render_page("تأكيد تصفير الحساب", content))

@app.get("/agents/{agent_id}/reset-confirm", response_class=HTMLResponse)
def reset_agent_confirm_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)
    balance_data = crud.get_agent_balance(db, agent_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تصفير حساب مندوب</div>
            <div class="page-subtitle">هذه العملية ستحذف كل الفواتير والدفعات الخاصة بالمندوب</div>
        </div>
    </div>

    <div class="glass section">
        <div class="alert alert-error">
            تحذير: أنت على وشك تصفير كل بيانات الحساب للمندوب <strong>{agent.name}</strong>
            <br><br>
            الرصيد الحالي: <strong>{balance_data["balance"]:.2f}</strong>
            <br>
            بعد التصفير سيتم حذف كل الحركات نهائيًا.
        </div>

        <form action="/agents/{agent_id}/reset" method="post">
            <div class="actions" style="margin-top:20px;">
                <button type="submit" class="btn btn-danger">
                    تأكيد تصفير الحساب
                </button>
                <a class="btn btn-secondary" href="/agents-page">إلغاء</a>
            </div>
        </form>
    </div>
    """

    return HTMLResponse(render_page("تأكيد تصفير الحساب", content))

@app.get("/agents/{agent_id}/reset-confirm", response_class=HTMLResponse)
def reset_agent_confirm_page(agent_id: int, db: Session = Depends(get_db)):
    agent = crud.get_agent_by_id(db, agent_id)
    balance_data = crud.get_agent_balance(db, agent_id)

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">تصفير حساب مندوب</div>
            <div class="page-subtitle">هذه العملية ستحذف كل الفواتير والدفعات الخاصة بالمندوب</div>
        </div>
    </div>

    <div class="glass section">
        <div class="alert alert-error">
            تحذير: أنت على وشك تصفير كل بيانات الحساب للمندوب <strong>{agent.name}</strong>
            <br><br>
            الرصيد الحالي: <strong>{balance_data["balance"]:.2f}</strong>
            <br>
            بعد التصفير سيتم حذف كل الحركات نهائيًا.
        </div>

        <form action="/agents/{agent_id}/reset" method="post">
            <div class="actions" style="margin-top:20px;">
                <button type="submit" class="btn btn-danger">تأكيد تصفير الحساب</button>
                <a class="btn btn-secondary" href="/agents-page">إلغاء</a>
            </div>
        </form>
    </div>
    """

    return HTMLResponse(render_page("تأكيد تصفير الحساب", content))

@app.post("/agents/{agent_id}/reset", response_class=HTMLResponse)
def reset_agent_form(agent_id: int, db: Session = Depends(get_db)):
    try:
        crud.reset_agent_account(db, agent_id)

        content = """
        <div class="alert alert-success">
            تم تصفير حساب المندوب بنجاح وحذف جميع الفواتير والدفعات المرتبطة به
        </div>

        <div class="glass section">
            <div class="actions">
                <a class="btn btn-primary" href="/agents-page">العودة إلى المناديب</a>
            </div>
        </div>
        """
    except Exception as e:
        content = f"""
        <div class="alert alert-error">
            حدث خطأ أثناء تصفير الحساب: {str(e)}
        </div>

        <div class="glass section">
            <div class="actions">
                <a class="btn btn-secondary" href="/agents-page">العودة</a>
            </div>
        </div>
        """

    return HTMLResponse(render_page("تصفير الحساب", content))

@app.get("/add-agent", response_class=HTMLResponse)
def add_agent_page():
    content = """
    <div class="topbar">
        <div>
            <div class="page-title">إضافة مندوب جديد</div>
            <div class="page-subtitle">سجّل بيانات المندوب داخل النظام</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/create-agent" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>اسم المندوب</label>
                    <input name="name" placeholder="مثال: محمد أحمد">
                </div>

                <div class="field">
                    <label>رقم الموبايل</label>
                    <input name="phone" placeholder="010xxxxxxxx">
                </div>

                <div class="field">
                    <label>العنوان</label>
                    <input name="address" placeholder="مثال: المنصورة">
                </div>

                <div class="field">
                    <label>المنطقة</label>
                    <input name="area" placeholder="مثال: حي الجامعة">
                </div>
            </div>

            <div class="field">
                <label>ملاحظات</label>
                <input name="notes" placeholder="أي ملاحظات إضافية">
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ المندوب</button>
                <a class="btn btn-secondary" href="/agents-page">رجوع</a>
            </div>
        </form>
    </div>
    """
    return HTMLResponse(render_page("إضافة مندوب", content))

@app.post("/create-agent", response_class=HTMLResponse)
def create_agent_form(
    name: str = Form(...),
    phone: str = Form(None),
    address: str = Form(None),
    area: str = Form(None),
    notes: str = Form(None),
    db: Session = Depends(get_db)
):
    agent = schemas.AgentCreate(
        name=name,
        phone=phone,
        address=address,
        area=area,
        notes=notes
    )

    crud.create_agent(db, agent)

    content = """
    <div class="alert alert-success">تم إضافة المندوب بنجاح</div>
    <div class="glass section">
        <div class="actions">
            <a class="btn btn-primary" href="/agents-page">عرض المناديب</a>
            <a class="btn btn-secondary" href="/add-agent">إضافة مندوب آخر</a>
        </div>
    </div>
    """
    return HTMLResponse(render_page("تم الحفظ", content))

@app.post("/products/{product_id}/delete", response_class=HTMLResponse)
def delete_product_form(product_id: int, db: Session = Depends(get_db)):
    try:
        crud.delete_product(db, product_id)

        content = """
        <div class="alert alert-success">تم حذف الصنف بنجاح</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-primary" href="/products-page">العودة إلى الأصناف</a>
            </div>
        </div>
        """
    except Exception as e:
        content = f"""
        <div class="alert alert-error">حدث خطأ أثناء حذف الصنف: {str(e)}</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-secondary" href="/products-page">رجوع</a>
            </div>
        </div>
        """

    return HTMLResponse(render_page("حذف صنف", content))

@app.get("/login", response_class=HTMLResponse)
def login_page():
    content = """
    <div style="max-width:420px;margin:60px auto;">
        <div class="glass section">
            <div class="page-title" style="font-size:26px;">تسجيل الدخول</div>
            <div class="page-subtitle" style="margin-bottom:20px;">Meno Market</div>

            <form action="/login" method="post">
                <div class="field">
                    <label>اسم المستخدم</label>
                    <input name="username" placeholder="admin">
                </div>

                <div class="field">
                    <label>كلمة المرور</label>
                    <input type="password" name="password" placeholder="••••••••">
                </div>

                <div class="actions" style="margin-top:16px;">
                    <button type="submit">دخول</button>
                </div>
            </form>
        </div>
    </div>
    """
    return HTMLResponse(render_page("تسجيل الدخول", content))

@app.post("/login", response_class=HTMLResponse)
def do_login(username: str = Form(...), password: str = Form(...)):
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        response = RedirectResponse(url="/panel", status_code=303)
        response.set_cookie("logged_in", "yes", httponly=True, samesite="lax")
        return response

    content = """
    <div style="max-width:420px;margin:60px auto;">
        <div class="alert alert-error">اسم المستخدم أو كلمة المرور غير صحيحة</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-primary" href="/login">المحاولة مرة أخرى</a>
            </div>
        </div>
    </div>
    """
    return HTMLResponse(render_page("فشل الدخول", content))

@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("logged_in")
    response.delete_cookie("username")
    response.delete_cookie("role")
    return response

@app.get("/add-user", response_class=HTMLResponse)
def add_user_page(request: Request):
    admin_check = require_admin(request)
    if admin_check:
        return admin_check

    content = """
    <div class="topbar">
        <div>
            <div class="page-title">إضافة مستخدم جديد</div>
            <div class="page-subtitle">إنشاء حساب للموظفين أو المديرين</div>
        </div>
    </div>

    <div class="glass section">
        <form action="/create-user" method="post">
            <div class="form-grid">
                <div class="field">
                    <label>الاسم الكامل</label>
                    <input name="full_name" placeholder="مثال: أحمد محمد">
                </div>

                <div class="field">
                    <label>اسم المستخدم</label>
                    <input name="username" placeholder="مثال: ahmed">
                </div>

                <div class="field">
                    <label>كلمة المرور</label>
                    <input type="password" name="password" placeholder="••••••••">
                </div>

                <div class="field">
                    <label>الصلاحية</label>
                    <select name="role">
                        <option value="admin">مدير</option>
                        <option value="employee">موظف</option>
                    </select>
                </div>
            </div>

            <div class="actions" style="margin-top:16px;">
                <button type="submit">حفظ المستخدم</button>
                <a class="btn btn-secondary" href="/panel">رجوع</a>
            </div>
        </form>
    </div>
    """
    return HTMLResponse(render_page("إضافة مستخدم", content))

@app.get("/users-page", response_class=HTMLResponse)
def users_page(request: Request, db: Session = Depends(get_db)):
    admin_check = require_admin(request)
    if admin_check:
        return admin_check

    users = crud.get_users(db)

    rows = ""
    for u in users:
        role_text = "مدير" if u.role == "admin" else "موظف"

        rows += f"""
        <tr>
            <td>{u.id}</td>
            <td>{u.full_name}</td>
            <td>{u.username}</td>
            <td>{role_text}</td>
            <td>{"نشط" if u.is_active else "موقوف"}</td>
            <td>
                <form action="/users/{u.id}/delete" method="post" style="display:inline;">
                    <button
                        type="submit"
                        class="btn btn-danger"
                        onclick="return confirm('هل أنت متأكد من حذف المستخدم؟')"
                    >
                        حذف
                    </button>
                </form>
            </td>
        </tr>
        """

    if not rows:
        rows = """
        <tr>
            <td colspan="6">
                <div class="empty">لا يوجد مستخدمون حتى الآن</div>
            </td>
        </tr>
        """

    content = f"""
    <div class="topbar">
        <div>
            <div class="page-title">المستخدمون</div>
            <div class="page-subtitle">إدارة حسابات الدخول للنظام</div>
        </div>
        <a class="btn btn-primary" href="/add-user">+ إضافة مستخدم</a>
    </div>

    <div class="glass section">
        <div class="table-wrap">
            <table>
                <tr>
                    <th>ID</th>
                    <th>الاسم</th>
                    <th>اسم المستخدم</th>
                    <th>الصلاحية</th>
                    <th>الحالة</th>
                    <th>الإجراءات</th>
                </tr>
                {rows}
            </table>
        </div>
    </div>
    """
    return HTMLResponse(render_page("المستخدمون", content))



@app.get("/create-first-admin")
def create_first_admin(db: Session = Depends(get_db)):
    try:
        existing = crud.get_user_by_username(db, "admin")
        if existing:
            return {"message": "admin already exists"}

        user = schemas.UserCreate(
            username="admin",
            password="1234",
            full_name="Main Admin",
            role="admin"
        )

        crud.create_user(db, user)
        return {"message": "first admin created"}

    except Exception as e:
        return {"error": str(e), "type": str(type(e))}
    
    
@app.post("/create-user", response_class=HTMLResponse)
def create_user_form(
    request: Request,
    full_name: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    db: Session = Depends(get_db)
):
    admin_check = require_admin(request)
    if admin_check:
        return admin_check

    try:
        user = schemas.UserCreate(
            full_name=full_name,
            username=username,
            password=password,
            role=role
        )
        crud.create_user(db, user)

        content = """
        <div class="alert alert-success">تم إنشاء المستخدم بنجاح</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-primary" href="/users-page">عرض المستخدمين</a>
                <a class="btn btn-secondary" href="/add-user">إضافة مستخدم آخر</a>
            </div>
        </div>
        """
    except Exception as e:
        content = f"""
        <div class="alert alert-error">حدث خطأ: {str(e)}</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-secondary" href="/add-user">رجوع</a>
            </div>
        </div>
        """

    return HTMLResponse(render_page("إضافة مستخدم", content))


def require_admin(request: Request):
    role = request.cookies.get("role")
    if role != "admin":
        content = """
        <div class="alert alert-error">غير مسموح لك بدخول هذه الصفحة</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-secondary" href="/panel">العودة للرئيسية</a>
            </div>
        </div>
        """
        return HTMLResponse(render_page("ممنوع", content))
    return None

@app.post("/users/{user_id}/delete", response_class=HTMLResponse)
def delete_user_form(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    admin_check = require_admin(request)
    if admin_check:
        return admin_check

    try:
        current_username = request.cookies.get("username")
        crud.delete_user(db, user_id, current_username=current_username)

        content = """
        <div class="alert alert-success">تم حذف المستخدم بنجاح</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-primary" href="/users-page">العودة إلى المستخدمين</a>
            </div>
        </div>
        """
    except Exception as e:
        content = f"""
        <div class="alert alert-error">حدث خطأ: {str(e)}</div>
        <div class="glass section">
            <div class="actions">
                <a class="btn btn-secondary" href="/users-page">رجوع</a>
            </div>  
        </div>
        """

    return HTMLResponse(render_page("حذف مستخدم", content))
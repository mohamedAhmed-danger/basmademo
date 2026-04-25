import sqlite3
import random
from datetime import datetime, timedelta
from database.schema import get_connection, init_db

random.seed(42)

# ── helpers ──────────────────────────────────────────────────────────────────
def rand_date(start="2022-01-01", end="2024-12-31"):
    s = datetime.strptime(start, "%Y-%m-%d")
    e = datetime.strptime(end, "%Y-%m-%d")
    return (s + timedelta(days=random.randint(0, (e - s).days))).strftime("%Y-%m-%d")

def rand_phone():
    return f"+20 1{random.randint(0,2)}{random.randint(10000000,99999999)}"

# ── seed data ─────────────────────────────────────────────────────────────────
DEPARTMENTS = [
    ("Sales",       850000),
    ("Marketing",   600000),
    ("Operations",  700000),
    ("HR",          400000),
    ("Finance",     500000),
    ("Warehouse",   350000),
]

SUPPLIERS = [
    ("GlowSource Int'l",  "Sara Hamed",    "sara@glowsource.com",   rand_phone(), "France",  "Paris",  4.8),
    ("Natura Essentials", "Ahmed Youssef", "ahmed@natura.com",      rand_phone(), "Italy",   "Milan",  4.5),
    ("BeautyBase Co",     "Lena Kim",      "lena@beautybase.com",   rand_phone(), "South Korea","Seoul",4.7),
    ("AromaWorld",        "Karim Nasser",  "karim@aromaworld.com",  rand_phone(), "Egypt",   "Cairo",  4.2),
    ("PureFormula Labs",  "Claire Dubois", "claire@pureformula.com",rand_phone(), "Germany", "Berlin", 4.6),
    ("EcoBeauty Supply",  "Nour Salem",    "nour@ecobeauty.com",    rand_phone(), "UAE",     "Dubai",  4.3),
    ("LuxeDerm",          "Yasmin Farouk", "yasmin@luxederm.com",   rand_phone(), "UK",      "London", 4.9),
]

CATEGORIES_DATA = [
    (1, "Skincare",    "Face and body skin products", None),
    (2, "Makeup",      "Color cosmetics",             None),
    (3, "Haircare",    "Hair treatment products",     None),
    (4, "Fragrance",   "Perfumes and body sprays",    None),
    (5, "Body Care",   "Body lotions and scrubs",     None),
    (6, "Face Serum",  "Concentrated face serums",    1),
    (7, "Moisturizer", "Face moisturizers",           1),
    (8, "Sunscreen",   "SPF protection",              1),
    (9, "Foundation",  "Face base makeup",            2),
    (10,"Lip Products","Lipstick, gloss, liner",      2),
    (11,"Eye Makeup",  "Mascara, eyeshadow, liner",   2),
    (12,"Shampoo",     "Hair cleansing",              3),
    (13,"Hair Mask",   "Deep conditioning",           3),
    (14,"Eau de Parfum","Long-lasting fragrance",     4),
    (15,"Body Lotion", "Daily moisturizing lotion",   5),
]

PRODUCTS_DATA = [
    # name, sku, cat_id, sup_id, brand, cost, price, weight
    ("Vitamin C Brightening Serum",    "SKN-001", 6,  1, "GlowLab",     12.5, 28.99,  30),
    ("Hyaluronic Acid Serum",          "SKN-002", 6,  5, "PureForm",    10.0, 24.99,  30),
    ("Retinol Night Serum",            "SKN-003", 6,  7, "LuxeDerm",    18.0, 42.00,  30),
    ("Niacinamide 10% Serum",          "SKN-004", 6,  5, "PureForm",     9.5, 22.00,  30),
    ("Daily Glow Moisturizer",         "SKN-005", 7,  1, "GlowLab",     11.0, 26.00,  50),
    ("Hydrating Gel Cream",            "SKN-006", 7,  2, "NaturaSkin",   8.0, 19.99,  50),
    ("Anti-Aging Day Cream",           "SKN-007", 7,  7, "LuxeDerm",    20.0, 49.99,  50),
    ("SPF 50 Sunscreen Fluid",         "SKN-008", 8,  3, "BeautyShield",14.0, 32.00,  50),
    ("SPF 30 Tinted Sunscreen",        "SKN-009", 8,  3, "BeautyShield",12.0, 27.99,  50),
    ("Matte Finish Foundation",        "MKP-001", 9,  2, "NaturaColor", 15.0, 34.99,  30),
    ("Dewy Glow Foundation",           "MKP-002", 9,  2, "NaturaColor", 15.0, 34.99,  30),
    ("Full Coverage Concealer",        "MKP-003", 9,  6, "EcoGlow",      8.0, 18.99,  10),
    ("Classic Red Lipstick",           "MKP-004",10,  4, "AromaBeauty",  5.0, 14.99,   5),
    ("Nude Matte Lipstick",            "MKP-005",10,  4, "AromaBeauty",  5.0, 14.99,   5),
    ("Plumping Lip Gloss",             "MKP-006",10,  6, "EcoGlow",      4.0, 11.99,   8),
    ("Volumizing Mascara",             "MKP-007",11,  3, "BeautyBase",   7.0, 17.99,  10),
    ("Eyeshadow Palette 12-Pan",       "MKP-008",11,  2, "NaturaColor", 18.0, 39.99, 200),
    ("Liquid Eyeliner",                "MKP-009",11,  6, "EcoGlow",      5.0, 12.99,  10),
    ("Nourishing Shampoo",             "HAR-001",12,  4, "AromaHair",    6.0, 15.99, 400),
    ("Keratin Repair Shampoo",         "HAR-002",12,  5, "PureForm",     9.0, 21.99, 400),
    ("Argan Oil Hair Mask",            "HAR-003",13,  1, "GlowLab",     11.0, 25.99, 200),
    ("Protein Hair Mask",              "HAR-004",13,  5, "PureForm",    10.0, 23.99, 200),
    ("Rose Oud Eau de Parfum",         "FRG-001",14,  4, "AromaWorld",  22.0, 59.99,  50),
    ("Jasmine Dreams EDP",             "FRG-002",14,  7, "LuxeDerm",    30.0, 79.99,  50),
    ("Citrus Fresh Body Spray",        "FRG-003",14,  4, "AromaWorld",   7.0, 18.99, 150),
    ("Shea Butter Body Lotion",        "BDY-001",15,  6, "EcoBeauty",    7.0, 16.99, 400),
    ("Aloe Vera Soothing Lotion",      "BDY-002",15,  4, "AromaWorld",   5.0, 12.99, 400),
    ("Coffee Body Scrub",              "BDY-003",15,  4, "AromaWorld",   8.0, 19.99, 300),
    ("Collagen Boost Serum",           "SKN-010", 6,  7, "LuxeDerm",    22.0, 52.00,  30),
    ("Brightening Eye Cream",          "SKN-011", 7,  1, "GlowLab",     14.0, 33.99,  15),
]

JOB_TITLES = {
    "Sales":      ["Sales Manager","Sales Executive","Account Manager","Sales Associate"],
    "Marketing":  ["Marketing Manager","Content Creator","Brand Analyst","Social Media Specialist"],
    "Operations": ["Operations Manager","Logistics Coordinator","Supply Chain Analyst"],
    "HR":         ["HR Manager","Recruiter","HR Specialist","Payroll Officer"],
    "Finance":    ["Finance Manager","Accountant","Financial Analyst","Bookkeeper"],
    "Warehouse":  ["Warehouse Manager","Stock Controller","Inventory Clerk","Packer"],
}

FIRST_NAMES = ["Nour","Sara","Ahmed","Yasmin","Karim","Laila","Omar","Hana",
               "Tarek","Rania","Hassan","Dina","Khalid","Mona","Youssef","Aisha",
               "Mahmoud","Fatima","Ibrahim","Rana","Samer","Heba","Wael","Noha",
               "Sherif","Mariam","Adel","Salma","Fares","Nadia"]
LAST_NAMES  = ["Hassan","Ali","Mohamed","Ibrahim","Khalil","Saad","Nasser","Farouk",
               "Salem","Youssef","Mansour","Aziz","Gamal","Lotfi","Ramadan","Zaki",
               "Sayed","Amin","Kamal","Fathi","Soliman","Badawi","Taha","Sharif",
               "Ismail","Gomaa","Mostafa","Ragab","Hatem","Barakat"]
CITIES      = ["Cairo","Alexandria","Giza","Luxor","Aswan","Sharm El Sheikh",
               "Hurghada","Mansoura","Tanta","Zagazig","Suez","Port Said"]
SKIN_TYPES  = ["oily","dry","combination","sensitive","normal"]
STATUSES    = ["pending","processing","shipped","delivered","delivered","delivered","cancelled"]
PAY_METHODS = ["cash","card","online","online","card"]

def seed_db():
    init_db()
    conn = get_connection()
    cur  = conn.cursor()

    # check if already seeded
    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] > 0:
        print("⚠️  Database already seeded. Skipping.")
        conn.close()
        return

    # ── departments ──────────────────────────────────────────────────────────
    dept_ids = {}
    for name, budget in DEPARTMENTS:
        cur.execute("INSERT INTO departments(name,budget) VALUES(?,?)", (name, budget))
        dept_ids[name] = cur.lastrowid

    # ── suppliers ────────────────────────────────────────────────────────────
    sup_ids = []
    for row in SUPPLIERS:
        cur.execute("""INSERT INTO suppliers(name,contact_name,email,phone,country,city,rating)
                       VALUES(?,?,?,?,?,?,?)""", row)
        sup_ids.append(cur.lastrowid)

    # ── categories ───────────────────────────────────────────────────────────
    for cat_id, name, desc, parent in CATEGORIES_DATA:
        cur.execute("INSERT INTO categories(category_id,name,description,parent_id) VALUES(?,?,?,?)",
                    (cat_id, name, desc, parent))

    # ── products + inventory ─────────────────────────────────────────────────
    prod_ids = []
    warehouses = ["A1","A2","B1","B2","C1","C2"]
    for name, sku, cat_id, sup_id, brand, cost, price, weight in PRODUCTS_DATA:
        cur.execute("""INSERT INTO products(name,sku,category_id,supplier_id,brand,unit_cost,unit_price,weight_g)
                       VALUES(?,?,?,?,?,?,?,?)""", (name,sku,cat_id,sup_id,brand,cost,price,weight))
        pid = cur.lastrowid
        prod_ids.append((pid, price, cost))
        qty = random.randint(10, 300)
        cur.execute("INSERT INTO inventory(product_id,quantity,reorder_level,warehouse_loc) VALUES(?,?,?,?)",
                    (pid, qty, random.randint(10,30), random.choice(warehouses)))

    # ── employees ─────────────────────────────────────────────────────────────
    emp_ids = []
    used_emails = set()
    for dept_name, dept_id in dept_ids.items():
        titles = JOB_TITLES[dept_name]
        n_emps = random.randint(4, 8)
        for _ in range(n_emps):
            fn = random.choice(FIRST_NAMES)
            ln = random.choice(LAST_NAMES)
            email = f"{fn.lower()}.{ln.lower()}{random.randint(1,99)}@glamora.com"
            while email in used_emails:
                email = f"{fn.lower()}.{ln.lower()}{random.randint(100,999)}@glamora.com"
            used_emails.add(email)
            salary = round(random.uniform(4000, 20000), 2)
            cur.execute("""INSERT INTO employees(first_name,last_name,email,phone,department_id,job_title,salary,hire_date)
                           VALUES(?,?,?,?,?,?,?,?)""",
                        (fn, ln, email, rand_phone(), dept_id,
                         random.choice(titles), salary, rand_date("2019-01-01","2024-06-01")))
            emp_ids.append(cur.lastrowid)

    # ── customers ─────────────────────────────────────────────────────────────
    cust_ids = []
    used_cemails = set()
    for i in range(80):
        fn = random.choice(FIRST_NAMES)
        ln = random.choice(LAST_NAMES)
        email = f"{fn.lower()}{i}@gmail.com"
        while email in used_cemails:
            email = f"{fn.lower()}{i}_{random.randint(1,99)}@gmail.com"
        used_cemails.add(email)
        cur.execute("""INSERT INTO customers(first_name,last_name,email,phone,city,skin_type,loyalty_points,joined_date)
                       VALUES(?,?,?,?,?,?,?,?)""",
                    (fn, ln, email, rand_phone(), random.choice(CITIES),
                     random.choice(SKIN_TYPES), random.randint(0, 2000),
                     rand_date("2021-01-01","2024-12-31")))
        cust_ids.append(cur.lastrowid)

    # ── orders + order_items + sales ──────────────────────────────────────────
    monthly_data = {}
    for _ in range(200):
        cust_id = random.choice(cust_ids)
        emp_id  = random.choice(emp_ids)
        odate   = rand_date("2023-01-01","2024-12-31")
        status  = random.choice(STATUSES)
        disc    = random.choice([0, 0, 0, 5, 10])
        city    = random.choice(CITIES)
        cur.execute("""INSERT INTO orders(customer_id,employee_id,order_date,status,shipping_city,discount_pct)
                       VALUES(?,?,?,?,?,?)""",
                    (cust_id, emp_id, odate, status, city, disc))
        order_id = cur.lastrowid

        # 1-4 items per order
        n_items  = random.randint(1, 4)
        chosen   = random.sample(prod_ids, min(n_items, len(prod_ids)))
        total    = 0.0
        total_cost = 0.0
        for pid, price, cost in chosen:
            qty      = random.randint(1, 5)
            item_disc = random.choice([0, 0, 5])
            line_price = price * qty * (1 - item_disc/100)
            total    += line_price
            total_cost += cost * qty
            cur.execute("""INSERT INTO order_items(order_id,product_id,quantity,unit_price,discount_pct)
                           VALUES(?,?,?,?,?)""",
                        (order_id, pid, qty, price, item_disc))
            # update inventory
            cur.execute("UPDATE inventory SET quantity = MAX(0, quantity - ?) WHERE product_id = ?",
                        (qty, pid))

        # sale record
        if status in ("shipped","delivered"):
            tax   = round(total * 0.14, 2)
            cur.execute("""INSERT INTO sales(order_id,sale_date,total_amount,tax_amount,payment_method,is_returned)
                           VALUES(?,?,?,?,?,?)""",
                        (order_id, odate, round(total,2), tax,
                         random.choice(PAY_METHODS), 1 if random.random() < 0.05 else 0))
            month = odate[:7]
            if month not in monthly_data:
                monthly_data[month] = {"rev":0,"cost":0,"orders":0,"cust":set()}
            monthly_data[month]["rev"]    += total + tax
            monthly_data[month]["cost"]   += total_cost
            monthly_data[month]["orders"] += 1
            monthly_data[month]["cust"].add(cust_id)

    # ── revenue reports ───────────────────────────────────────────────────────
    for month, d in sorted(monthly_data.items()):
        profit = d["rev"] - d["cost"]
        cur.execute("""INSERT INTO revenue_reports(report_month,total_revenue,total_cost,gross_profit,orders_count,new_customers)
                       VALUES(?,?,?,?,?,?)""",
                    (month, round(d["rev"],2), round(d["cost"],2),
                     round(profit,2), d["orders"], len(d["cust"])))

    conn.commit()
    conn.close()

    # print row counts
    conn2 = get_connection()
    tables = ["departments","employees","suppliers","categories","products",
              "inventory","customers","orders","order_items","sales","revenue_reports"]
    total_rows = 0
    for t in tables:
        n = conn2.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        total_rows += n
        print(f"  {t:20s}: {n} rows")
    conn2.close()
    print(f"\n✅ Seeding complete — {total_rows} total rows inserted.")

if __name__ == "__main__":
    seed_db()

import datetime
from datetime import datetime
from flask import Flask, flash, request, render_template, session, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
from google import genai
from functools import wraps
from sqlalchemy import or_ 

app = Flask(__name__)
app.secret_key = "secretkey123"


# (Configurations)
client = genai.Client(api_key="AIzaSyBS5EocSKreWPrArRkHhCNGLYtyXwWZK4M")
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///users.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    password = db.Column(db.String(100))
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name_ar = db.Column(db.String(100))
    name_en = db.Column(db.String(100))
    price = db.Column(db.Float)
    image = db.Column(db.String(100))
    category = db.Column(db.String(50)) 
    tags = db.Column(db.Text)         

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(100))
    name = db.Column(db.String(100))
    username = db.Column(db.String(100))
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)

class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    shipping_name = db.Column(db.String(100))
    shipping_phone = db.Column(db.String(20))     
    shipping_location = db.Column(db.String(100))  
    shipping_address = db.Column(db.String(200))
    card_holder = db.Column(db.String(100))
    items = db.Column(db.Text)
    total_amount = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.now)

# (admin required)حماية الأدمن

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("is_admin"):
            return "Admin Only!", 403
        return f(*args, **kwargs)
    return decorated_function


# (data)البيانات والترجمة

texts = {
    "ar": {
        "title": "متجر العماني", "search": "بحث", "placeholder": "ابحث عن أصالة عمان...", "trending": "المنتجات",
        "admin_panel": "لوحة تحكم الأدمن", "back_to_shop": "العودة للمتجر", "users": "المستخدمين",
        "reviews": "التعليقات", "username": "اسم المستخدم", "role": "الصلاحية", "actions": "إجراءات",
        "delete": "حذف", "is_admin": "أدمن", "is_user": "مستخدم عادي"
    },
    "en": {
        "title": "Omani Store", "search": "Search", "placeholder": "Search heritage...", "trending": "Products",
        "admin_panel": "Admin Dashboard", "back_to_shop": "Back to Shop", "users": "Users",
        "reviews": "Reviews", "username": "Username", "role": "Role", "actions": "Actions",
        "delete": "Delete", "is_admin": "Admin", "is_user": "Customer"
    }
}
initial_data = [ 
    {"Name_ar":"لبان عماني","Name_en":"Omani Frankincense","Price":8,"Image":"images/Frankincense.jpg","Cat":"perfume","Tags":"لبان، حوجري، بخور، هدية، ريحة، طيب، تذكار، عماني, frankincense, incense, perfume, gift, scent"},
    {"Name_ar":"سلة من سعف النخيل","Name_en":"Palm Frond Basket","Price":4,"Image":"images/basket.jpg","Cat":"home","Tags":"بيت، ديكور، سعف، تراث، هدية, basket, palm, home decor, traditional, craft"},
    {"Name_ar":"حلوى عمانية","Name_en":"Omani Halwa","Price":6,"Image":"images/Halwa.webp","Cat":"food","Tags":"أكل، حلو، ضيافة، مناسبة، عرس، هدية, halwa, sweets, dessert, food, gift"},
    {"Name_ar":"خنجر عماني","Name_en":"Omani Khanjar","Price":120,"Image":"images/khanjar.jpg","Cat":"male","Tags":"رسمي، عرس، فخم، رجال، فضة،  تذكار, khanjar, dagger, male, traditional, luxury"},
    {"Name_ar":"دشداشة عمانية","Name_en":"Omani Dishdasha","Price":20,"Image":"images/dishdasha.jpg","Cat":"male","Tags":"لبس، ملابس، رجال، رسمي، كشخة, dishdasha, clothing, male, traditional dress"},
    {"Name_ar":"كمة عمانية","Name_en":"Omani Kumma","Price":5,"Image":"images/kumma.jpg","Cat":"male","Tags":"لبس، ملابس، رجال، رأس، تقليدي, kumma, cap, male, traditional, hat"},
    {"Name_ar":"فضة تقليدية","Name_en":"Traditional Silver Jewelry","Price":45,"Image":"images/silver.jpg","Cat":"female","Tags":"نساء، بنات، حريم، هدية، عرس، فخامة, silver, jewelry, female, luxury, gift"},
    {"Name_ar":"مبخرة عمانية","Name_en":"Omani Incense Burner","Price":12,"Image":"images/mabkhara.jpg","Cat":"perfume","Tags":"بخور، بيت، زينة، هدية، طيب, incense burner, mabkhara, home, perfume, gift"},
    {"Name_ar":"تمور عمانية","Name_en":"Omani Dates","Price":4,"Image":"images/dates.jpg","Cat":"food","Tags":"أكل، صحي، تمر، ضيافة، رمضان, dates, food, healthy, ramadan, sweet"},
    {"Name_ar":"سجادة عمانية","Name_en":"Handmade Omani Carpet","Price":60,"Image":"images/carpet.jpg","Cat":"home","Tags":"بيت، سجاد، ديكور، فخم، تراث, carpet, rug, home, handmade, traditional"},
    {"Name_ar":"ماء ورد","Name_en":"Omani Rose Water","Price":7,"Image":"images/rose.jpg","Cat":"perfume","Tags":"ورد، عطر، ريحة، هدية، تجميل, rose water, perfume, fragrance, beauty"},
    {"Name_ar":"طقم قهوة عماني","Name_en":"Omani Coffee Set","Price":35,"Image":"images/dallah.jpg","Cat":"coffee","Tags":"قهوة، دلة، ضيافة، مجلس، كرم, coffee, dallah, cups, hospitality, arabic coffee"},
    {"Name_ar":"فناجين","Name_en":"Omani Cups","Price":6,"Image":"images/cups.jpg","Cat":"coffee","Tags":"قهوة، فناجين، ضيافة، مجلس, cups, coffee, hospitality"},
    {"Name_ar":"عسل جبلي","Name_en":"Omani Honey","Price":12,"Image":"images/honey.jpg","Cat":"food","Tags":"عسل، صحي، طبيعي، أكل، علاج, honey, natural, food, healthy, medicine"},
    {"Name_ar":"عود عماني","Name_en":"Omani Oud","Price":25,"Image":"images/oud.jpg","Cat":"perfume","Tags":"عود، بخور، عطر، هدية، فاخر, oud, perfume, incense, luxury, fragrance"},
    {"Name_ar":"سيف عماني","Name_en":"Omani Sword","Price":150,"Image":"images/sword.jpg","Cat":"male","Tags":"سيف، سلاح، تراث، رجال، زينة, sword, weapon, traditional, male, heritage"},
    {"Name_ar":"صندوق تراثي","Name_en":"Omani Box","Price":18,"Image":"images/box.jpg","Cat":"home","Tags":"صندوق، هدية، تخزين، ديكور, box, storage, gift, home, traditional"},
    {"Name_ar":"حصير","Name_en":"Omani Mat","Price":9,"Image":"images/mat.jpg","Cat":"home","Tags":"حصير، بيت، أرضية، تقليدي, mat, rug, home, traditional, floor"},
    {"Name_ar":"مخور عماني","Name_en":"Omani Makhour","Price":25,"Image":"images/Makhour.jpg","Cat":"female","Tags":"نساء، لبس، ملابس، بنات، عرس, makhour, female, dress, clothing, traditional"},
    {"Name_ar":"لبس عماني","Name_en":"Omani Dress","Price":30,"Image":"images/Omanidress.jpg","Cat":"female","Tags":"لبس، ملابس، تقليدي، عماني، نساء, dress, female, clothing, traditional, oman, fashion"}
]


@app.route("/")
def home():
    lang = request.args.get("lang", session.get("lang", "en"))
    session["lang"] = lang

    q = request.args.get("product", "").strip().lower()
    query = Product.query

    if q:
        words = q.split()
        exact_match = (
            Product.name_ar.ilike(q) |
            Product.name_en.ilike(q)
        )

        query = query.filter(
            or_(
                Product.name_ar.ilike(f"%{q}%"),
                Product.name_en.ilike(f"%{q}%"),
                Product.category.ilike(f"%{q}%"),
                Product.tags.ilike(f"%{q}%")
            )
        ).order_by(exact_match.desc())

    products = query.all()

    return render_template(
        "index.html",
        t=texts[lang],
        lang=lang,
        products=products
    )
@app.route("/admin")
@admin_required
def admin_dashboard():

    lang = session.get("lang", "ar")

    users = User.query.all()
    products = Product.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).all()

    # --- 1. تحليل مبيعات المنتجات ---
    item_counts = {}

    for order in orders:

        if order.items:

            items_list = [i.strip() for i in order.items.split(',')]

            for item in items_list:

                product = Product.query.filter(
    (Product.name_en == item) |
    (Product.name_ar == item)
).first()

                # إذا وجد المنتج نعرض حسب لغة الأدمن
                if product:
                    display_name = (
                        product.name_ar
                        if lang == "ar"
                        else product.name_en
                    )
                else:
                    display_name = item

                # عدّاد المبيعات
                item_counts[display_name] = (
                    item_counts.get(display_name, 0) + 1
                )

    # تحويل البيانات للرسم البياني
    sales_labels = list(item_counts.keys())
    sales_values = list(item_counts.values())

    # --- 2. بيانات الزوار ---
    visitor_labels = ["Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"]

    visitor_data = [45, 80, 65, 120, 95, 150, 210]

    return render_template(
        "admin.html",
        users=users,
        products=products,
        orders=orders,
        lang=lang,
        t=texts[lang],
        sales_labels=sales_labels,
        sales_values=sales_values,
        visitor_labels=visitor_labels,
        visitor_data=visitor_data
    )
# دالة حذف مستخدم
@app.route("/delete_user/<int:id>")
@admin_required
def delete_user(id):
    user = User.query.get(id)
    if user and not user.is_admin: # منع حذف الأدمن لنفسه
        db.session.delete(user)
        db.session.commit()
    return redirect(url_for("admin_dashboard"))

# دالة الزوار (تحديث للأرقام لتبدو حقيقية)
import random
# داخل دالة admin_dashboard عدلي الجزء الخاص بـ visitor_data ليكون:
# visitor_data = [random.randint(40, 60), random.randint(70, 90), random.randint(50, 70), random.randint(100, 130), random.randint(90, 110), random.randint(140, 170), random.randint(200, 250)]

# دالة حذف طلب من سجل المبيعات
@app.route("/delete_order/<int:id>")
@admin_required
def delete_order(id):
    order = Order.query.get(id)
    if order:
        db.session.delete(order)
        db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/delete_product/<int:id>")
@admin_required
def delete_product(id):
    p = Product.query.get(id)
    if p:
        db.session.delete(p)
        db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/add_product", methods=["POST"])
@admin_required
def add_product():
    n_ar = request.form.get("name_ar")
    n_en = request.form.get("name_en")
    prc = request.form.get("price")
    ct = request.form.get("cat") 
    tg = request.form.get("tags")
    img = request.form.get("image")

    try:
        new_p = Product(
            name_ar=n_ar, 
            name_en=n_en, 
            price=float(prc), 
            image=img, 
            category=ct, 
            tags=tg
        )
        db.session.add(new_p)
        db.session.commit()
    except Exception as e:
        print(f"Error adding product: {e}")
        db.session.rollback()


    db.session.add(new_p)
    db.session.commit()

    return redirect(url_for("admin_dashboard"))

@app.route("/edit_product/<int:id>", methods=["GET", "POST"])
@admin_required # حماية لكي لا يدخل غير الأدمن
def edit_product(id):
    lang = session.get("lang", "ar")
    # 1. جلب بيانات المنتج من قاعدة البيانات باستخدام الـ ID
    product = Product.query.get_or_404(id)

    if request.method == "POST":
        # 2. تحديث البيانات بناءً على ما كتبه الأدمن في الخانات
        product.name_ar = request.form.get("name_ar")
        product.name_en = request.form.get("name_en")
        product.price = float(request.form.get("price"))
        product.category = request.form.get("cat")
        product.tags = request.form.get("tags")
        product.image = request.form.get("image")
        
        try:
            db.session.commit() # حفظ التغييرات
            return redirect(url_for("admin_dashboard"))
        except Exception as e:
            db.session.rollback()
            return f"Error updating product: {e}"

    # عند فتح الصفحة (GET)، نرسل بيانات المنتج الحالية لكي تظهر في الخانات
    return render_template("edit_product.html", p=product, lang=lang, t=texts[lang])


@app.route("/add_review", methods=["POST"])
def add_review():
    if "username" not in session:
        return jsonify({"success": False, "error": "يجب تسجيل الدخول أولاً"}), 401
    
    try:
        # استلام البيانات من الجافا سكريبت
        p_name = request.form.get("name")
        u_name = session.get("username")
        rate = request.form.get("rating")
        comm = request.form.get("comment")

        # حفظ التعليق في قاعدة البيانات
        new_review = Review(
            product_name=p_name,
            username=u_name,
            rating=int(rate),
            comment=comm
        )
        db.session.add(new_review)
        db.session.commit()
        
        return jsonify({"success": True})
    except Exception as e:
        print(f"Error adding review: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# --- 3. دالة جلب التعليقات (Get Reviews) ---
@app.route("/get_reviews/<product_name>")
def get_reviews(product_name):
    try:
        # جلب كل التعليقات الخاصة بهذا المنتج
        reviews = Review.query.filter_by(product_name=product_name).all()
        
        # تحويلها لقائمة JSON
        output = []
        for r in reviews:
            output.append({
                "username": r.username,
                "rating": r.rating,
                "comment": r.comment
            })
        return jsonify(output)
    except Exception as e:
        print(f"Error fetching reviews: {e}")
        return jsonify([]) # إرجاع قائمة فارغة عند الخطأ

@app.route("/login", methods=["GET", "POST"])
def login():
    lang = session.get("lang", "ar")
    if request.method == "POST":
        u = User.query.filter_by(username=request.form.get("username"), password=request.form.get("password")).first()
        if u:
            session.update({"user_id": u.id, "username": u.username, "is_admin": u.is_admin})
            return redirect(url_for("admin_dashboard" if u.is_admin else "home"))
        return f"<script>alert('Error'); window.location.href='/login';</script>"
    return render_template("login.html", lang=lang)

@app.route("/register", methods=["GET", "POST"])
def register():
    lang = session.get("lang", "ar")
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        if password != confirm_password:
            msg = "كلمات المرور غير متطابقة!" if lang == "ar" else "Passwords do not match!"
            return f"<script>alert('{msg}'); window.location.href='/register';</script>"

        if User.query.filter_by(username=username).first():
            msg = "اسم المستخدم مأخوذ مسبقاً!" if lang == "ar" else "Username is already taken!"
            return f"<script>alert('{msg}'); window.location.href='/register';</script>"

        new_user = User(
    username=username,
    password=password,
    phone=phone
)
        db.session.add(new_user)
        db.session.commit()
        
        msg = "تم التسجيل بنجاح! يمكنك تسجيل الدخول الآن" if lang == "ar" else "Registration successful! You can login now"
        return f"<script>alert('{msg}'); window.location.href='/login';</script>"

    return render_template("register.html", lang=lang)

@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():
    p = Product.query.filter_by(name_ar=request.form["name"]).first()
    if p:
        cart = session.get("cart", [])
        cart.append({
            "Name_ar": p.name_ar, 
            "Name_en": p.name_en, 
            "Price": p.price, 
            "Image": p.image
        })
        session["cart"] = cart
        session.modified = True
    return redirect("/")

@app.route("/cart")
def cart():
    lang = session.get("lang", "ar")
    items = session.get("cart", [])
    total = sum(i["Price"] for i in items)
    
    # هذه هي النقطة المهمة جداً!
    is_logged_in = "username" in session 
    
    return render_template("cart.html", items=items, total=total, lang=lang, t=texts[lang], is_logged_in=is_logged_in)

@app.route("/shipping", methods=["GET", "POST"])
def shipping():
    if "username" not in session: 
        return redirect(url_for('login'))
        
    lang = session.get("lang", "ar")
    
    if request.method == "POST":
        # قمنا بتغيير الاسم هنا إلى temp_shipping ليتطابق مع دالة الدفع
        session["temp_shipping"] = {
            "name": request.form.get("name"),
            "phone": request.form.get("phone"),
            "location": request.form.get("location"),
            "address": request.form.get("address")
        }
        return redirect(url_for("checkout"))
    
    return render_template("shipping.html", lang=lang)

@app.route("/checkout")
def checkout():
    if "username" not in session:
        return redirect(url_for("login"))
    
    cart = session.get("cart", [])
    # حساب الإجمالي من السلة
    total_price = sum(float(item.get("Price", 0)) for item in cart)
    
    lang = session.get("lang", "ar")
    # نرسل total_price إلى القالب باسم total
    return render_template("checkout.html", lang=lang, t=texts[lang], total=total_price)

@app.route("/process_payment", methods=["POST"])
def process_payment():

    cart = session.get("cart", [])

    # جلب بيانات الشحن من الجلسة
    shipping = session.get("temp_shipping", {})

    if not cart:
        return jsonify({
            "status": "error",
            "message": "Cart is empty"
        })

    try:

        # حساب الإجمالي
        total = sum(float(item.get("Price", 0)) for item in cart)

        # المنتجات حسب اللغة
        product_list_str = ", ".join([item.get("Name_en", "") for item in cart])

        # إنشاء الطلب
        new_order = Order(

            username=session.get("username", "Guest"),

            shipping_name=shipping.get("name", "N/A"),

            shipping_phone=shipping.get("phone", "N/A"),

            shipping_location=shipping.get("location", "N/A"),

            shipping_address=shipping.get("address", "N/A"),

            card_holder=request.form.get("card_name", "Unknown"),

            items=product_list_str,

            total_amount=total
        )

        db.session.add(new_order)
        db.session.commit()

        # تفريغ السلة
        session.pop("cart", None)
        session.pop("shipping_info", None)

        return jsonify({
            "status": "success"
        })

    except Exception as e:

        print("PAYMENT ERROR:", e)

        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": str(e)
        })
    
@app.route("/remove/<int:index>")
def remove(index):
    cart = session.get("cart", [])
    if 0 <= index < len(cart):
        cart.pop(index) 
    session["cart"] = cart
    session.modified = True 
    return redirect(url_for("cart"))

import re

def detect_language(text):
    if re.search(r'[\u0600-\u06FF]', text):
        return "Arabic"
    return "English"

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.form.get("message", "").strip()

    products = Product.query.limit(30).all()

    product_text = "\n".join([
        f"- ID:{p.id} | {p.name_ar} ({p.name_en}) | Price:{p.price} OMR | Category:{p.category} | Description:{p.tags}"
        for p in products
    ])

    # Detect user language
    user_lang = detect_language(user_message)

    if user_lang == "Arabic":
        language_rule = """
Reply ONLY in Arabic.
Never reply in English unless the user explicitly requests English.
Never switch languages.
"""
    else:
        language_rule = """
Reply ONLY in English.
Never reply in Arabic unless the user explicitly requests Arabic.
Never switch languages.
"""

    system_prompt = f"""
You are a smart AI shopping assistant for an Omani e-commerce website.

{language_rule}

You can:
- Answer general questions.
- Explain products.
- Help users choose gifts.
- Explain Omani culture and history.
- Recommend products from the store.

Rules:
- Use the user's language only.
- Be friendly and clear.
- Do not invent products.
- If the user asks about products, only use products from the store list below.

STORE PRODUCTS:
{product_text}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config={
                "system_instruction": system_prompt
            },
            contents=user_message
        )

        return jsonify({
            "reply": response.text
        })

    except Exception as e:
        print("CHAT ERROR:", e)

        return jsonify({
            "reply": f"AI Error: {str(e)}"
        })

@app.route("/chat_add_to_cart", methods=["POST"])
def chat_add_to_cart():
    product_id = request.form.get("id")
    product = Product.query.get(product_id)
    
    if not product:
        return jsonify({"status": "error"})

    cart = session.get("cart", [])
    cart.append({
        "Name_ar": product.name_ar,
        "Name_en": product.name_en,
        "Price": float(product.price), # تأكد من تحويله لرقم هنا
        "Image": product.image
    })

    session["cart"] = cart
    session.modified = True
    return jsonify({"status": "added"})

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))

#(RUN) التشغيل والتهيئة
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username="admin").first():
            db.session.add(User(username="admin", password="123", is_admin=True))
        if Product.query.count() == 0:
            for p in initial_data:
                db.session.add(Product(
                    name_ar=p['Name_ar'], name_en=p['Name_en'], 
                    price=p['Price'], image=p['Image'], 
                    category=p['Cat'], tags=p['Tags']
                ))
            db.session.commit()
            print("✅ Database Ready with Smart Search!")
    app.run(debug=True)
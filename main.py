from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.product import Product
from database import session, engine
import database_models
from sqlalchemy.orm import Session 

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

database_models.Base.metadata.create_all(bind= engine)

@app.get("/")
def greet():
    return "Hello World"

products = [
    Product(id=1, name= "phone", description= "budget phone", price = 99, quantity= 10),
    Product(id=2, name= "phone", description= "Laptop", price = 1, quantity= 1),
    Product(id=3, name= "phone", description= "IPhone", price = 999, quantity= 5),
    Product(id=4, name= "phone", description= "Table", price = 9, quantity= 7),
]

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = session()

    count = db.query(database_models.Product).count()
    if count > 0:
        return

    for product in products:
        db.add(database_models.Product(
            name = product.name,
            description = product.description,
            price = product.price,
            quantity = product.quantity
        ))

    db.commit()    

init_db()

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
    products = db.query(database_models.Product).all()
    return products

@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    
    if product:
        return product
    
    return None

@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(
        name = product.name,
        description = product.description,
        price = product.price,
        quantity = product.quantity
    ))

    db.commit()
    return product

@app.put("/products/{product_id}")
def edit_product(product_id: int, product: Product, db: Session = Depends(get_db)):
    pdt = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    
    if pdt:
        pdt.name = product.name
        pdt.description = product.description
        pdt.price = product.price
        pdt.quantity = product.quantity

        db.commit()
        return {"success": True, "product": {
            "id": pdt.id,
            "name": pdt.name,
            "description": pdt.description,
            "price": pdt.price,
            "quantity": pdt.quantity
        }}
    
    else:
        return {"success": False}

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    pdt = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    
    if pdt:
        db.delete(pdt)
        db.commit()
        return {"success": "true"}
        
    return {"success": "false"} 
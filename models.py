from sqlalchemy import create_engine, Column, String, Integer, Boolean, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

# Cria a conexão do seu banco
db = create_engine("sqlite:///database.db")

# Cria a base do banco
Base = declarative_base()

# Cria as classes/tabelas do banco
class User(Base):
    __tablename__ = "users"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    name = Column("name", String)
    email = Column("email", String, nullable=False)
    password = Column("password", String)
    active = Column("active", Boolean)
    admin = Column("admin", Boolean, default=False)
    
    def __init__(self, name, email, password, active=True, admin=False):
        self.name = name
        self.email = email
        self.password = password
        self.active = active
        self.admin = admin

# Pedido
class Order(Base):
    __tablename__ = "orders"

    # ORDER_STATUS = (
    #     ("PENDING", "Pendente"),
    #     ("CANCELED", "Cancelado"),
    #     ("FINISHED", "Finalizado")
    # )

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    status = Column("status", String)
    user = Column("user_id", ForeignKey("users.id"))
    price = Column("price", Float)
    itens = relationship("OrderItem", cascade="all, delete")

    def __init__(self, user, status="PENDING", price=0):
        self.user = user
        self.status = status
        self.price = price

    def calculate_price(self):
        self.price = sum(item.unity_price * item.quantity for item in self.itens)

# ItensPedido
class OrderItem(Base):
    __tablename__ = "order_itens"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    quantity = Column("quantity", Integer, nullable=False)
    flavor = Column("flavor", String)
    size = Column("size", String)
    unity_price = Column("unity_price", Float)
    order = Column("order_id", ForeignKey("orders.id"))

    def __init__(self, quantity, flavor, size, unity_price, order):
        self.quantity = quantity
        self.flavor = flavor
        self.size = size
        self.unity_price = unity_price
        self.order = order
        
# Executa a criação dos metados do seu banco (cria efetivamento o banco de dados)
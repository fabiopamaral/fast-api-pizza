from fastapi import APIRouter, Depends, HTTPException
from dependencies import get_session, verify_token
from sqlalchemy.orm import Session
from schemas import OrderSchema, OrderItemSchema
from models import Order, User, OrderItem

order_router = APIRouter(prefix="/orders", tags=["order"], dependencies=[Depends(verify_token)])


@order_router.get("/")
async def orders():
    """
    Essa é a rota padrão de buscar os pedidos da nossa pizzaria
    """
    return {"mensagem": "Você acessou a rota de pedidos"}

@order_router.post("/order")
async def create_order(order_schema: OrderSchema, session: Session = Depends(get_session)):
    new_order = Order(user=order_schema.user_id)
    session.add(new_order)
    session.commit()
    return {"mensagem": f"Pedido criado com sucesso. ID do pedido {new_order.id}"}

@order_router.post("/order/cancel/{order_id}")
async def cancel_order(order_id: int, session: Session = Depends(get_session), user: User = Depends(verify_token)):

    order = session.query(Order).filter(Order.id==order_id).first()
    if not order:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    
    if not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Você não tem autorização para fazer essa modificação")
    
    order.status = "CANCELED"
    session.commit()
    return {
        "mensagem": f"Pedido número: {order.id} cancelado com sucesso",
        "pedido": order
    }

@order_router.get("/list")
async def list_orders(session: Session = Depends(get_session), user: User = Depends(verify_token)):
    if not user.admin:
        raise HTTPException(status_code=401, detail="Você não tem autoriação para fazer essa operação")
    else:
        orders = session.query(Order).all()
        return {
            "pedidos": orders
        }

@order_router.post("/order/add-item/{order_id}")
async def add_order_item(
    order_id: int,
    order_item_schema: OrderItemSchema,
    session: Session = Depends(get_session),
    user: User = Depends(get_session)):
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail="Pedido não existente")
    if not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Você não tem autorização para fazer essa modificação")
    
    order_item = OrderItem(
        order_item_schema.quantity,
        order_item_schema.flavor,
        order_item_schema.size,
        order_item_schema.unity_price,
        order_id
        )
    session.add(order_item)
    order.calculate_price()
    session.commit()
    return {
        "mensagem": "Item criado com sucesso",
        "item_id": order_item.id,
        "preco_pedido": order.price
    }
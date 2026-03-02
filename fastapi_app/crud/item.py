from sqlalchemy.orm import Session
from models.item import Item
from schemas.items import ItemCreate,ItemUpdate

def get_item(db: Session,item_id: int):
    return db.query(Item).filter(Item.id==item_id).first()
def get_items(db:Session,skip:int=0,limit:int=10):
    return db.query(Item).offset(skip).limit(limit)
def create_item(db: Session,item:ItemCreate):
    existing=db.query(Item).filter(Item.name==item.name).first()
    if existing:
        return None
    db_item=Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_item(db:Session,item_id:int, item_data: ItemUpdate):
    item=get_item(db,item_id)
    if not item:
        return None
    for key,value in item_data.model_dump(exclude_unset=False).items():
        setattr(item,key,value)
        db.commit()
        db.refresh(item)
        return item

def delete_item(db:Session,item_id: int):
    item=get_item(db,item_id)
    if not item:
        return False
    db.delete(item)
    db.commit()
    return True
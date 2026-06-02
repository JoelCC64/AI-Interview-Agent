from .db import engine
from .models import Base

if __name__ == "__main__":
    Base.metadata.drop_all(bind=engine)  
    Base.metadata.create_all(bind=engine)
    print("Base de datos creada desde cero.")

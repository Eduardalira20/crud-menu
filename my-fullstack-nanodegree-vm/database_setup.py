# Importa módulos do sistema (não usados diretamente aqui, mas comuns em scripts maiores)
import os
import sys

# Importa componentes do SQLAlchemy para criar as tabelas
from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy import create_engine

# Cria uma "base" para definirmos nossas classes/tabelas
Base = declarative_base()

# Define a tabela Restaurant
class Restaurant(Base):
    __tablename__ = 'restaurant'  # Nome da tabela no banco de dados

    # Coluna 'id' será a chave primária (identificador único de cada restaurante)
    id = Column(Integer, primary_key=True)

    # Coluna 'name' vai guardar o nome do restaurante (não pode ser vazia)
    name = Column(String(250), nullable=False)

# Define a tabela MenuItem (pratos do menu)
class MenuItem(Base):
    __tablename__ = 'menu_item'  # Nome da tabela no banco de dados

    # Coluna 'name' armazena o nome do prato (ex: "Feijoada", "Lasanha")
    name = Column(String(80), nullable=False)

    # Coluna 'id' será a chave primária (identificador único do prato)
    id = Column(Integer, primary_key=True)

    # Coluna 'description' pode guardar uma descrição do prato
    description = Column(String(250))

    # Coluna 'price' armazena o preço do prato (como texto, ex: "R$ 19.90")
    price = Column(String(8))

    # Coluna 'course' pode ser o tipo do prato (ex: "Entrada", "Principal", "Sobremesa")
    course = Column(String(250))

    # Cria uma ligação com a tabela 'restaurant' (diz a qual restaurante o prato pertence)
    restaurant_id = Column(Integer, ForeignKey('restaurant.id'))

    # Permite acessar o restaurante direto do prato (como item.restaurant.name)
    restaurant = relationship(Restaurant)

# Cria a conexão com o banco de dados SQLite chamado restaurantmenu.db
engine = create_engine('sqlite:///restaurantmenu.db')

# Cria todas as tabelas definidas acima no arquivo do banco
Base.metadata.create_all(engine)

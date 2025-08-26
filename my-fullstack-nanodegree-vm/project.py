from flask import get_flashed_messages
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database_setup import Base, Restaurant, MenuItem

app = Flask(__name__)

engine = create_engine('sqlite:///restaurantmenu.db')
Base.metadata.bind = engine

DBSession = sessionmaker(bind=engine)
session = DBSession()

@app.route('/')
def welcome():
    return """
    <h1>Bem-vindo ao Restaurante App!</h1>
    <p>Acesse <a href='/restaurants'>/restaurants</a> para ver a lista de restaurantes.</p>
    <p>Para ver o menu de um restaurante específico, acesse /restaurants/&lt;id&gt; (exemplo: /restaurants/1)</p>
    """

@app.route('/restaurants')
def restaurantsList():
    restaurants = session.query(Restaurant).all()
    output = "<h1>Lista de Restaurantes</h1>"
    output += '<a href="/restaurants/new/">Criar Novo Restaurante</a><br><br>'
    output += "<ul>"
    for r in restaurants:
        output += f"<li><a href='/restaurants/{r.id}'>{r.name}</a> | "
        output += f"<a href='/restaurants/{r.id}/edit/'>Editar</a> | "
        output += f"<a href='/restaurants/{r.id}/delete/'>Deletar</a></li>"
    output += "</ul>"
    return output

@app.route('/restaurants/<int:restaurant_id>/')
def restaurantMenu(restaurant_id):
    messages = get_flashed_messages()
    restaurant = session.query(Restaurant).filter_by(id=restaurant_id).one_or_none()
    if restaurant is None:
        return f"<h1>Restaurante com ID {restaurant_id} não encontrado.</h1>"

    items = session.query(MenuItem).filter_by(restaurant_id=restaurant.id).all()

    output = ""

    # adiciona mensagens flash no começo do output
    for msg in messages:
        output += f"<p style='color: green; font-weight: bold;'>{msg}</p>"

    # mantém seu output antigo intacto
    output += f"<h1>Menu do {restaurant.name}</h1>"
    output += f'<a href="/restaurants/{restaurant_id}/new/">Adicionar Item ao Menu</a><br><br>'
    output += "<ul>"
    for i in items:
        output += f"<li>{i.name} - R${i.price} - {i.description} | "
        output += f"<a href='/restaurants/{restaurant_id}/{i.id}/edit/'>Editar</a> | "
        output += f"<a href='/restaurants/{restaurant_id}/{i.id}/delete/'>Deletar</a></li>"
    output += "</ul>"

    return output


@app.route('/restaurants/new/', methods=['GET', 'POST'])
def newRestaurant():
    if request.method == 'POST':
        name = request.form['name']
        if name:
            new_restaurant = Restaurant(name=name)
            session.add(new_restaurant)
            session.commit()
            return redirect(url_for('restaurantsList'))
        else:
            return "Nome do restaurante é obrigatório!", 400
    else:
        return '''
            <h1>Criar Novo Restaurante</h1>
            <form method="POST">
                <input type="text" name="name" placeholder="Nome do restaurante" required>
                <input type="submit" value="Criar">
            </form>
        '''

@app.route('/restaurants/<int:restaurant_id>/edit/', methods=['GET', 'POST'])
def editRestaurant(restaurant_id):
    restaurant = session.query(Restaurant).filter_by(id=restaurant_id).one_or_none()
    if restaurant is None:
        return "Restaurante não encontrado", 404

    if request.method == 'POST':
        name = request.form['name']
        if name:
            restaurant.name = name
            session.commit()
            return redirect(url_for('restaurantsList'))
        else:
            return "Nome é obrigatório!", 400
    else:
        return f'''
            <h1>Editar Restaurante</h1>
            <form method="POST">
                <input type="text" name="name" value="{restaurant.name}" required>
                <input type="submit" value="Salvar">
            </form>
        '''

@app.route('/restaurants/<int:restaurant_id>/delete/', methods=['GET', 'POST'])
def deleteRestaurant(restaurant_id):
    restaurant = session.query(Restaurant).filter_by(id=restaurant_id).one_or_none()
    if restaurant is None:
        return "Restaurante não encontrado", 404

    if request.method == 'POST':
        session.delete(restaurant)
        session.commit()
        return redirect(url_for('restaurantsList'))
    else:
        return f'''
            <h1>Deletar Restaurante</h1>
            <p>Tem certeza que quer deletar o restaurante "{restaurant.name}"?</p>
            <form method="POST">
                <input type="submit" value="Confirmar exclusão">
            </form>
            <a href="{url_for('restaurantsList')}">Cancelar</a>
        '''

# Criar novo item no menu com preço e descrição
@app.route('/restaurants/<int:restaurant_id>/new/', methods=['GET', 'POST'])
def newMenuItem(restaurant_id):
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        description = request.form.get('description', '')  # descrição opcional
        if name and price:
            newItem = MenuItem(name=name, price=price,
                               description=description, restaurant_id=restaurant_id)
            session.add(newItem)
            session.commit()
            flash("Novo item de menu criado!")
            return redirect(url_for('restaurantMenu', restaurant_id=restaurant_id))
        else:
            return "Nome e preço são obrigatórios!", 400
    else:
        return f'''
            <h1>Criar Novo Item para Restaurante {restaurant_id}</h1>
            <form method="POST">
                Nome: <input type="text" name="name" required><br>
                Preço: <input type="text" name="price" required><br>
                Descrição: <input type="text" name="description"><br>
                <input type="submit" value="Criar">
            </form>
            <a href="{url_for('restaurantMenu', restaurant_id=restaurant_id)}">Voltar</a>
        '''

# Editar item do menu (nome, preço, descrição)
@app.route('/restaurants/<int:restaurant_id>/<int:menu_id>/edit/', methods=['GET', 'POST'])
def editMenuItem(restaurant_id, menu_id):
    item = session.query(MenuItem).filter_by(id=menu_id, restaurant_id=restaurant_id).one_or_none()
    if item is None:
        return "Item do menu não encontrado", 404

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        description = request.form.get('description', '')
        if name and price:
            item.name = name
            item.price = price
            item.description = description
            session.commit()
            return redirect(url_for('restaurantMenu', restaurant_id=restaurant_id))
        else:
            return "Nome e preço são obrigatórios!", 400
    else:
        return f'''
            <h1>Editar Item do Menu</h1>
            <form method="POST">
                Nome: <input type="text" name="name" value="{item.name}" required><br>
                Preço: <input type="text" name="price" value="{item.price}" required><br>
                Descrição: <input type="text" name="description" value="{item.description}"><br>
                <input type="submit" value="Salvar">
            </form>
            <a href="{url_for('restaurantMenu', restaurant_id=restaurant_id)}">Voltar</a>
        '''

# Deletar item do menu
@app.route('/restaurants/<int:restaurant_id>/<int:menu_id>/delete/', methods=['GET', 'POST'])
def deleteMenuItem(restaurant_id, menu_id):
    item = session.query(MenuItem).filter_by(id=menu_id, restaurant_id=restaurant_id).one_or_none()
    if item is None:
        return "Item do menu não encontrado", 404

    if request.method == 'POST':
        session.delete(item)
        session.commit()
        return redirect(url_for('restaurantMenu', restaurant_id=restaurant_id))
    else:
        return f'''
            <h1>Deletar Item do Menu</h1>
            <p>Tem certeza que quer deletar o item "{item.name}"?</p>
            <form method="POST">
                <input type="submit" value="Confirmar exclusão">
            </form>
            <a href="{url_for('restaurantMenu', restaurant_id=restaurant_id)}">Cancelar</a>
        '''

if __name__ == '__main__':
    app.secret_key = 'super_secret_key'
    app.debug = True
    app.run(host='0.0.0.0', port=3000)

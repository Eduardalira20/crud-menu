from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from database_setup import Base, Restaurant, MenuItem
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Configura o banco SQLite e cria a sessão
engine = create_engine('sqlite:///restaurantmenu.db')
Base.metadata.bind = engine
DBSession = sessionmaker(bind=engine)
session = DBSession()

class webServerHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        try:
            if self.path.endswith("/restaurants"):
                restaurants = session.query(Restaurant).all()
                output = "<html><body>"
                output += "<h1>Lista de Restaurantes</h1>"
                output += "<a href='/restaurants/new'>Adicionar Novo Restaurante</a><br><br>"

                for restaurant in restaurants:
                    output += f"{restaurant.name}<br>"
                    output += f"<a href='#'>Edit</a> | "
                    output += f"<a href='#'>Delete</a><br><br>"

                output += "</body></html>"

                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(output.encode())
                return

            elif self.path.endswith("/restaurants/new"):
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()

                form = """
                <html><body>
                    <h1>Criar Novo Restaurante</h1>
                    <form method='POST' action='/restaurants/new'>
                        <input name='name' type='text' placeholder='Nome do Restaurante' required>
                        <input type='submit' value='Criar'>
                    </form>
                </body></html>
                """
                self.wfile.write(form.encode())
                return

            else:
                self.send_error(404, "Página não encontrada {}".format(self.path))

        except Exception as e:
            print(f"Erro ao processar GET: {e}")
            self.send_error(500, "Erro interno do servidor")

    def do_POST(self):
        try:
            if self.path.endswith("/restaurants/new"):
                length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(length).decode()
                post_params = parse_qs(post_data)
                name = post_params.get('name', [''])[0]

                if name:
                    new_restaurant = Restaurant(name=name)
                    session.add(new_restaurant)
                    session.commit()

                    # Redireciona para a lista de restaurantes
                    self.send_response(303)
                    self.send_header('Location', '/restaurants')
                    self.end_headers()
                else:
                    # Nome vazio, manda erro
                    self.send_response(400)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    self.wfile.write("<html><body><h1>Nome do restaurante é obrigatório.</h1></body></html>".encode('utf-8'))

                return

            else:
                self.send_error(404, "Página não encontrada {}".format(self.path))

        except Exception as e:
            print(f"Erro ao processar POST: {e}")
            self.send_error(500, "Erro interno do servidor")

def run():
    server_address = ('', 9090)
    httpd = HTTPServer(server_address, webServerHandler)
    print("Servidor rodando... acesse http://localhost:9090/restaurants")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor finalizado pelo usuário.")
        httpd.server_close()

if __name__ == '__main__':
    run()

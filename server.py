from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from db import read_db, write_db
from utils import hash_password, verify_password, generate_token

USERS_FILE = "users.json"
TOKEN_FILE = "token.json"
BOOKS_FILE = "books.json"



class SimpleApi(BaseHTTPRequestHandler):

    #-----------COMMON------------#

    def send_json(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def get_body(self):
        length = int(self.headers.get("Content-length", 0))
        return json.loads(self.rfile.read(length)) if length else {}

    def get_token_user(self):
        token = self.headers.get("Authorization")
        tokens = read_db(TOKEN_FILE)
        return tokens.get(token)

    #-----------REGISTER-------------#

    def register(self, body):
        users = read_db(USERS_FILE)
        username = body.get("username")
        password = body.get("password")

        if not username or not password:
            return self.send_json(400, {"error": "Missing Fields"})
        if username in users:
            return self.send_json(409, {"error": "user exists"})
        
        users[username]=hash_password(password)
        write_db(USERS_FILE, users)
        self.send_json(201, {"message": "User Rigistered"})

    #------------LOGIN------------#

    def login(self, body):
        users = read_db(USERS_FILE)
        tokens = read_db(TOKEN_FILE)
        username = body.get("username")
        password = body.get("password")

        if username not in users:
            return self.send_json(402, {"error": "Invalid Crendential"})
        if not verify_password(password,users[username]):
            return self.send_json(401, {"error": "Invalid Crendential"})
        
        token = generate_token()
        tokens[token]=username
        write_db(TOKEN_FILE, tokens)
        self.send_json(200, {"token": token})

    #-------------LOGOUT------------#

    def logout(self):
        token = self.headers.get("Authorization")
        tokens = read_db(TOKEN_FILE)

        if token not in tokens:
            return self.send_json(401, {"error": "Invalid token"})
        
        del tokens[token]
        write_db(TOKEN_FILE, tokens)
        self.send_json(200, {"message": "Logged Out"})

    #---------PROTECTED BOOKS---------# 

    def get_books(self):
        user = self.get_token_user()
        if not user:
            return self.send_json(401, {"error": "Unauthorized"})
        
        books = read_db(BOOKS_FILE)
        self.send_json(200, {"user":user, "books":books})

    #----------ROUTES------------# 

    def do_POST(self):
        body = self.get_body()
        if self.path == "/register":
            self.register(body)
        elif self.path == "/login":
            self.login(body)
        elif self.path == "/logout":
            self.logout()
        else:
            self.send_json(404, {"error": "Route not found"})

    def do_GET(self):
        if self.path == "/books":
            self.get_books()
        else:
            self.send_json(404, {"error":"Route not found"})
              
if __name__ == "__main__":
    print("Server running on http://localhost:8000")
    server = HTTPServer(("localhost", 8000), SimpleApi)
    server.serve_forever()


                   


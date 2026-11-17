from flask import Flask

app = Flask(__name__)

@app.route('/')
def inicio():
    return "Bem-vindo ao Império Tech!"

if __name__ == '__main__':
    app.run(debug=True)
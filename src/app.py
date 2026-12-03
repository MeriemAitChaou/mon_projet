import os
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Hello DevSecOps - Application is running!"

if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=5000
    )

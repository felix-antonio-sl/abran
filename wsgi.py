"""
WSGI entry point para deployment con gunicorn
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()

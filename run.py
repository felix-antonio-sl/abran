from app import create_app, db
from app.models import Usuario, Reunion, Compromiso, TemaAgenda, HistorialCompromiso

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Usuario': Usuario,
        'Reunion': Reunion,
        'Compromiso': Compromiso,
        'TemaAgenda': TemaAgenda,
        'HistorialCompromiso': HistorialCompromiso
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)

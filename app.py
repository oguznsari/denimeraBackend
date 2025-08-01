from flask import Flask
from flask_cors import CORS

# İmportlar
from modules.surdurulebilirlik.denetim_form_routes import denetim_form_bp
from modules.surdurulebilirlik.rapor_kayit_routes import rapor_kayit_bp
from modules.surdurulebilirlik.rapor_liste_routes import rapor_liste_bp
from modules.surdurulebilirlik.entity_routes import entity_bp
from modules.surdurulebilirlik.rapor_pdf_routes import pdf_rapor_bp
from modules.surdurulebilirlik.grafik_data_routes import grafik_bp
from modules.surdurulebilirlik.rapor_detay_routes import rapor_detay_bp
from modules.samples.model_listele import model_listele_bp
from modules.samples.model_ekle import model_ekle_bp
from modules.product_data.kumas_ekle.kumas import kumas_bp








app = Flask(__name__)
CORS(app)

# Blueprintler
app.register_blueprint(denetim_form_bp)
app.register_blueprint(rapor_kayit_bp)
app.register_blueprint(rapor_liste_bp)
app.register_blueprint(entity_bp)
app.register_blueprint(pdf_rapor_bp)
app.register_blueprint(grafik_bp)
app.register_blueprint(rapor_detay_bp)
app.register_blueprint(model_listele_bp)
app.register_blueprint(model_ekle_bp)
app.register_blueprint(kumas_bp)







@app.route("/")
def home():
    return "Backend çalışıyor!"

if __name__ == "__main__":
    print("Flask başlatılıyor...")
    app.run(debug=True)

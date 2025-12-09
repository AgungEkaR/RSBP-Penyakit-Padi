"""
Flask Web Application - Rice Disease Expert System
Using Dempster-Shafer Method
"""

from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

# Data penyakit
DIAGNOSA = {
    'P01': {
        'nama': 'Blas/Blast (Pyricularia oryzae)',
        'keterangan': 'Blas dikenal di semua negara penanam padi dan dianggap sebagai penyakit yang paling penting. Penyakit dengan gejala yang mirip dengan pertanaman yang ditiup dengan udara panas.',
        'pengendalian': '1. Pergiliran tanaman dengan tanaman bukan padi.\n2. Penanaman varietas tahan.\n3. Perbaikan cara cocok tanam.\n4. Perawatan benih dengan fungisida anjuran.\n5. Penyemprotan tanaman dengan fungisida anjuran.'
    },
    'P02': {
        'nama': 'Bercak Coklat/Brown Spot (Helminthosporium oryzae)',
        'keterangan': 'Penyakit bercak coklat merupakan salah satu penyakit penting pada tanaman padi. Dapat menurunkan hasil mencapai 16-40%.',
        'pengendalian': 'Gunakan varietas tahan, perbaikan drainase, aplikasi fungisida sesuai anjuran.'
    },
    'P03': {
        'nama': 'Bercak Coklat Sempit (Cercospora oryzae)',
        'keterangan': 'Penyakit bercak coklat sempit telah dilaporkan menyebabkan kehilangan hasil sampai 40% di beberapa negara.',
        'pengendalian': 'Sanitasi lahan, penggunaan varietas tahan, aplikasi fungisida.'
    },
    'P04': {
        'nama': 'Hawar Pelepah/Sheath Blight (Rhizoctonia solani)',
        'keterangan': 'Penyakit hawar daun padi dapat menyebabkan kehilangan hasil sampai 25%.',
        'pengendalian': 'Pengaturan jarak tanam, pengelolaan air yang baik, aplikasi fungisida.'
    },
    'P05': {
        'nama': 'Noda Palsu/Gosong Palsu (Ustilaginoidea virens)',
        'keterangan': 'Penyakit ini dapat menurunkan kualitas benih maupun hasil padi. Jamur pathogen menghasilkan ustiloxin yang beracun.',
        'pengendalian': 'Sanitasi, penggunaan benih sehat, aplikasi fungisida saat bunting.'
    },
    'P06': {
        'nama': 'Kerdil Rumput/Grassy Stunt (Nilaparvata Lugens)',
        'keterangan': 'Virus kerdil rumput ditularkan oleh wereng coklat. Tanaman yang diinfeksi dapat hidup sampai masak tetapi tidak menghasilkan malai.',
        'pengendalian': 'Pengendalian vektor wereng coklat, penggunaan varietas tahan.'
    },
    'P07': {
        'nama': 'Kresek/Hawar Daun Bakteri (Xanthomonas oryzae)',
        'keterangan': 'Hawar daun bakteri (HDB) merupakan penyakit bakteri yang tersebar luas dan menurunkan hasil sampai 36%.',
        'pengendalian': 'Gunakan varietas tahan, hindari pemupukan N berlebihan, sanitasi.'
    },
    'P08': {
        'nama': 'Tungro',
        'keterangan': 'Tungro merupakan salah satu penyakit yang paling merusak tanaman padi di Asia Tenggara.',
        'pengendalian': 'Pengendalian vektor wereng hijau, tanam serempak, varietas tahan.'
    }
}

# Data gejala dengan bobot
GEJALA = {
    'G01': {'nama': 'Bercak pada pelepah daun', 'bobot': 0.2},
    'G02': {'nama': 'Bercak berbentuk belah ketupat pada daun dan pelepah daun', 'bobot': 0.9},
    'G03': {'nama': 'Bercak berwarna abu-abu atau agak putih dan bagian tepinya coklat/coklat kemerahan', 'bobot': 0.6},
    'G04': {'nama': 'Bercak coklat pada malai', 'bobot': 0.1},
    'G05': {'nama': 'Bercak pada daun, buku-buku/ruas, leher malai, malai dan bulir', 'bobot': 0.1},
    'G06': {'nama': 'Busuk leher pada pangkal malai dan akhirnya malai patah', 'bobot': 0.2},
    'G07': {'nama': 'Daun mati dan mengeringnya pelepah daun', 'bobot': 0.4},
    'G08': {'nama': 'Malai hampa', 'bobot': 0.1},
    'G09': {'nama': 'Bercak berwarna coklat dengan titik tengah berwarna abu-abu atau putih pada daun', 'bobot': 0.8},
    'G10': {'nama': 'Bercak berwarna hitam atau coklat gelap pada kulit gabah', 'bobot': 0.4},
    'G11': {'nama': 'Bercak muda berwarna coklat gelap atau sedikit ungu, bentuknya membulat', 'bobot': 0.4},
    'G12': {'nama': 'Bercak pada daun berbentuk oval dan merata di permukaan daun', 'bobot': 0.9},
    'G13': {'nama': 'Konidiofor dan Konidia tampak seperti beludru', 'bobot': 0.1},
    'G14': {'nama': 'Bagian tepi bercak berwarna coklat kemerah-merahan', 'bobot': 0.3},
    'G15': {'nama': 'Gejala awal berupa bercak kecil memanjang berwarna coklat', 'bobot': 0.9},
    'G16': {'nama': 'Terdapat titik abu-abu di tengah bercak', 'bobot': 0.5},
    'G17': {'nama': 'Ukuran bercak pada gabah lebih besar dan lebih pendek', 'bobot': 0.2},
    'G18': {'nama': 'Ukuran bercak pada pelepah daun dan ketiak lebih sempit daripada daun', 'bobot': 0.2},
    'G19': {'nama': 'Ukuran bercak, panjang 2-10mm dan lebar 1 mm', 'bobot': 0.2},
    'G20': {'nama': 'Bercak berwarna hijau keabu-abuan', 'bobot': 0.5},
    'G21': {'nama': 'Bercak berbentuk bulat panjang (oval) atau elips', 'bobot': 0.2},
    'G22': {'nama': 'Bercak berwarna putih keabu-abuan dan tepi berwarna coklat', 'bobot': 0.3},
    'G23': {'nama': 'bercak membentuk sklerotia berwarna coklat dan mudah lepas', 'bobot': 0.3},
    'G24': {'nama': 'Bercak pada daun bendera', 'bobot': 0.1},
    'G25': {'nama': 'Panjang Bercak 2-3 cm', 'bobot': 0.3},
    'G26': {'nama': 'Seluruh daun menjadi hawar', 'bobot': 0.9},
    'G27': {'nama': 'Bola spora berwarna kuning, licin dan ditutup oleh membran', 'bobot': 0.8},
    'G28': {'nama': 'Bola spora menutup bagian bunga', 'bobot': 0.9},
    'G29': {'nama': 'Bulir padi menjadi bola (bulatan) spora', 'bobot': 0.2},
    'G30': {'nama': 'Dalam satu malai hanya sedikit bulir yang terinfeksi', 'bobot': 0.1},
    'G31': {'nama': 'Membran pecah dan warnanya menjadi orange sampai kuning kehijauan atau hijau kehitaman', 'bobot': 0.8},
    'G32': {'nama': 'Malai yang dihasilkan kecil', 'bobot': 0.2},
    'G33': {'nama': 'Pertumbuhan tanaman terhambat dan kerdil', 'bobot': 0.4},
    'G34': {'nama': 'Daun berwarna kekuning-kuningan dengan bercak-bercak berwarna coklat', 'bobot': 0.2},
    'G35': {'nama': 'Daun menjadi pendek, sempit berwarna hijau', 'bobot': 0.8},
    'G36': {'nama': 'Jumlah anakan bertambah banyak dan tumbuhnya tegak', 'bobot': 0.9},
    'G37': {'nama': 'Tidak menghasilkan malai sama sekali', 'bobot': 0.1},
    'G38': {'nama': 'Bercak garis kebasahan pada tepi daun atau bagian daun yang luka', 'bobot': 0.8},
    'G39': {'nama': 'Daun layu menjadi busuk', 'bobot': 0.8},
    'G40': {'nama': 'Daun layu seperti tersiram air panas', 'bobot': 0.9},
    'G41': {'nama': 'Daun menjadi keriput', 'bobot': 0.5},
    'G42': {'nama': 'Gejala layu pada tanaman muda', 'bobot': 0.2},
    'G43': {'nama': 'Bulir mandul (steril)', 'bobot': 0.2},
    'G44': {'nama': 'Daun Menguning sampai jingga dari pucuk daun ke arah pangkal', 'bobot': 0.9},
    'G45': {'nama': 'Jumlah anakan berkurang', 'bobot': 0.1},
    'G46': {'nama': 'Terdapat bintik-bintik coklat kehitaman pada butir', 'bobot': 0.4},
    'G47': {'nama': 'Terlihat bintik-bintik coklat bekas tusukan serangga penular pada daun tua', 'bobot': 0.8},
    'G48': {'nama': 'Terlihat seperti mottle pada daun muda', 'bobot': 0.8}
}

# Relasi diagnosa-gejala
RELASI = {
    'P01': ['G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07', 'G08'],
    'P02': ['G09', 'G10', 'G11', 'G12', 'G13'],
    'P03': ['G14', 'G15', 'G16', 'G17', 'G18', 'G19'],
    'P04': ['G01', 'G20', 'G21', 'G22', 'G23', 'G24', 'G25', 'G26'],
    'P05': ['G27', 'G28', 'G29', 'G30', 'G31'],
    'P06': ['G32', 'G33', 'G34', 'G35', 'G36', 'G37'],
    'P07': ['G20', 'G38', 'G39', 'G40', 'G41', 'G42'],
    'P08': ['G32', 'G33', 'G43', 'G44', 'G45', 'G46', 'G47', 'G48']
}

def get_related_diagnosa(symptom_code):
    """Dapatkan diagnosa yang terkait dengan gejala"""
    related = []
    for diagnosa_code, symptoms in RELASI.items():
        if symptom_code in symptoms:
            related.append(diagnosa_code)
    return related

def dempster_shafer_calculation(selected_symptoms):
    """Implementasi algoritma Dempster-Shafer"""
    if not selected_symptoms:
        return None
    
    # Inisialisasi dengan semua diagnosa
    all_diagnosa = list(DIAGNOSA.keys())
    hasil = [{
        'arr': all_diagnosa,
        'name': ','.join(all_diagnosa),
        'value': 1.0
    }]
    
    calculation_steps = []
    
    # Proses setiap gejala
    for symptom in selected_symptoms:
        bobot = GEJALA[symptom]['bobot']
        diagnosa_terkait = get_related_diagnosa(symptom)
        
        step = {
            'symptom': symptom,
            'symptom_name': GEJALA[symptom]['nama'],
            'bobot': bobot,
            'diagnosa_terkait': diagnosa_terkait,
            'before': [h.copy() for h in hasil]
        }
        
        new_hasil = []
        
        # Kombinasi dengan Dempster-Shafer
        for item in hasil:
            # Intersection dengan diagnosa terkait
            arr1 = list(set(item['arr']) & set(diagnosa_terkait))
            if arr1:
                name1 = ','.join(arr1)
                value1 = item['value'] * bobot
                new_hasil.append({
                    'arr': arr1,
                    'name': name1,
                    'value': value1
                })
            
            # Intersection dengan semua diagnosa
            arr2 = list(set(item['arr']) & set(all_diagnosa))
            if arr2:
                name2 = ','.join(arr2)
                value2 = item['value'] * (1 - bobot)
                new_hasil.append({
                    'arr': arr2,
                    'name': name2,
                    'value': value2
                })
        
        # Normalisasi
        unik = {}
        for item in new_hasil:
            if item['name'] in unik:
                unik[item['name']]['value'] += item['value']
            else:
                unik[item['name']] = item.copy()
        
        # Hitung theta belief
        theta_belief = sum([item['value'] for item in new_hasil if not item['arr']])
        
        # Normalisasi
        if theta_belief < 1:
            for key in unik:
                if unik[key]['arr']:
                    unik[key]['value'] = unik[key]['value'] / (1 - theta_belief)
        
        hasil = list(unik.values())
        step['after'] = [h.copy() for h in hasil]
        calculation_steps.append(step)
    
    # Cari hasil terbaik
    if hasil:
        best = max(hasil, key=lambda x: x['value'])
        return {
            'best': best,
            'all_results': hasil,
            'steps': calculation_steps
        }
    
    return None

@app.route('/')
def index():
    """Halaman utama"""
    return render_template('index.html', gejala=GEJALA)

@app.route('/diagnosa', methods=['POST'])
def diagnosa():
    """Endpoint untuk melakukan diagnosis"""
    data = request.get_json()
    selected_symptoms = data.get('symptoms', [])
    show_calculation = data.get('show_calculation', False)
    
    if not selected_symptoms:
        return jsonify({
            'success': False,
            'message': 'Pilih minimal satu gejala untuk diagnosis!'
        })
    
    # Lakukan perhitungan Dempster-Shafer
    result = dempster_shafer_calculation(selected_symptoms)
    
    if not result:
        return jsonify({
            'success': False,
            'message': 'Tidak dapat melakukan diagnosis'
        })
    
    # Format hasil
    best = result['best']
    diagnosa_codes = best['arr']
    confidence = best['value'] * 100
    
    # Ambil informasi diagnosa
    diagnosa_info = []
    for code in diagnosa_codes:
        diagnosa_info.append({
            'code': code,
            'nama': DIAGNOSA[code]['nama'],
            'keterangan': DIAGNOSA[code]['keterangan'],
            'pengendalian': DIAGNOSA[code]['pengendalian']
        })
    
    # Format kemungkinan lainnya
    other_possibilities = []
    sorted_results = sorted(result['all_results'], key=lambda x: x['value'], reverse=True)
    for item in sorted_results:
        if item['arr'] and item != best:
            diseases = [DIAGNOSA[code]['nama'] for code in item['arr']]
            conf = item['value'] * 100
            other_possibilities.append({
                'nama': ', '.join(diseases),
                'confidence': round(conf, 2)
            })
    
    # Format gejala terpilih
    selected_gejala_info = []
    for symptom in selected_symptoms:
        selected_gejala_info.append({
            'code': symptom,
            'nama': GEJALA[symptom]['nama']
        })
    
    response_data = {
        'success': True,
        'selected_symptoms': selected_gejala_info,
        'diagnosis': diagnosa_info,
        'confidence': round(confidence, 2),
        'other_possibilities': other_possibilities
    }
    
    # Tambahkan perhitungan jika diminta
    if show_calculation:
        calculation_data = []
        for i, step in enumerate(result['steps'], 1):
            calc_step = {
                'step': i,
                'symptom_name': step['symptom_name'],
                'bobot': step['bobot'],
                'diagnosa_terkait': ', '.join(step['diagnosa_terkait']),
                'results': []
            }
            
            for item in step['after']:
                if item['arr']:
                    calc_step['results'].append({
                        'name': item['name'],
                        'value': round(item['value'], 4)
                    })
            
            calculation_data.append(calc_step)
        
        response_data['calculation'] = calculation_data
    
    return jsonify(response_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
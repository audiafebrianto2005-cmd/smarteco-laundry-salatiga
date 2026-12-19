"""
febrianto - Aplikasi Kasir Laundry (Web, Flask)
Sesuai laporan UTS Pemrograman Dasar - Muh. Audia Febrianto (73010260081)

Cara menjalankan:
    pip install flask
    python app.py
Lalu buka http://127.0.0.1:5000 di browser.
"""

from datetime import datetime
from flask import Flask, render_template_string, request

app = Flask(__name__)

# Tarif dasar per kg (variabel harga_per_kg)
HARGA = {"Regular": 7000, "Express": 12000}

# Riwayat transaksi (disimpan di memori selama server berjalan)
riwayat = []


def hitung_transaksi(nama_pelanggan, berat_cucian_kg, is_member, jenis_layanan):
    """Menerapkan peta logika percabangan if / elif / else dari laporan."""
    harga_per_kg = HARGA[jenis_layanan]

    if berat_cucian_kg >= 10 and is_member:
        persen_diskon = 20.0
        gratis_ongkir = True
        aturan = "≥ 10 kg & Member"
    elif berat_cucian_kg >= 10 and not is_member:
        persen_diskon = 10.0
        gratis_ongkir = True
        aturan = "≥ 10 kg & Non-Member"
    elif 5 <= berat_cucian_kg < 10 and is_member:
        persen_diskon = 10.0
        gratis_ongkir = False
        aturan = "5 – <10 kg & Member"
    elif 5 <= berat_cucian_kg < 10 and not is_member:
        persen_diskon = 5.0
        gratis_ongkir = False
        aturan = "5 – <10 kg & Non-Member"
    else:
        persen_diskon = 0.0
        gratis_ongkir = False
        aturan = "< 5 kg (tanpa diskon)"

    subtotal = berat_cucian_kg * harga_per_kg
    potongan = subtotal * persen_diskon / 100
    total = subtotal - potongan

    return {
        "no": len(riwayat) + 1,
        "waktu": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "nama": nama_pelanggan,
        "berat": berat_cucian_kg,
        "member": is_member,
        "layanan": jenis_layanan,
        "harga_per_kg": harga_per_kg,
        "subtotal": subtotal,
        "persen_diskon": persen_diskon,
        "potongan": potongan,
        "total": total,
        "gratis_ongkir": gratis_ongkir,
        "aturan": aturan,
    }


def rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


app.jinja_env.filters["rupiah"] = rupiah

HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>febrianto</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --indigo:#14304d;      /* biru tinta label cucian */
    --indigo-2:#1d4268;
    --foam:#eaf6f5;        /* busa sabun */
    --aqua:#6fd3cb;
    --cotton:#fbfdfd;
    --tag:#ffd25e;         /* tiket kuning */
    --tag-dark:#e9b72f;
    --coral:#e2573f;
    --mint:#1f9d78;
    --muted:#5d7388;
    --line:#cfe3e2;
    --display:"Bricolage Grotesque","Trebuchet MS",sans-serif;
    --body:"Figtree","Segoe UI",Roboto,Arial,sans-serif;
  }
  *{box-sizing:border-box}
  html{scroll-behavior:smooth}
  body{
    margin:0;font-family:var(--body);color:var(--indigo);
    background:
      radial-gradient(circle at 12% 8%, rgba(111,211,203,.28) 0 90px, transparent 91px),
      radial-gradient(circle at 92% 22%, rgba(111,211,203,.2) 0 140px, transparent 141px),
      radial-gradient(circle at 78% 88%, rgba(111,211,203,.18) 0 70px, transparent 71px),
      var(--foam);
    min-height:100vh;
  }
  .wrap{max-width:1080px;margin:0 auto;padding:28px 18px 50px}

  /* ---------- Kepala ---------- */
  header{display:flex;align-items:center;gap:14px;margin-bottom:26px;flex-wrap:wrap}
  .logo{width:52px;height:52px;border-radius:16px;background:var(--indigo);display:grid;place-items:center;flex:none}
  .logo svg{width:30px;height:30px}
  header h1{margin:0;font-family:var(--display);font-weight:800;font-size:clamp(1.5rem,4vw,2.2rem);letter-spacing:-.02em;line-height:1}
  header p{margin:4px 0 0;color:var(--muted);font-size:.95rem}

  .grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:22px;align-items:start}
  @media(max-width:860px){.grid{grid-template-columns:1fr}}

  /* ---------- Panel form ---------- */
  .panel{background:var(--indigo);color:#fff;border-radius:26px;padding:26px 24px 24px}
  .panel h2{font-family:var(--display);font-size:1.25rem;margin:0 0 4px;font-weight:700}
  .panel .sub{margin:0 0 18px;color:#a9c0d6;font-size:.9rem}
  label.f{display:block;font-weight:600;font-size:.88rem;margin:16px 0 7px;color:#d6e4f0}
  .inp{
    width:100%;padding:13px 14px;border-radius:14px;border:2px solid transparent;
    background:#fff;color:var(--indigo);font:inherit;font-size:1.02rem;
  }
  .inp:focus-visible{outline:none;border-color:var(--aqua);box-shadow:0 0 0 4px rgba(111,211,203,.3)}
  .weight{position:relative}
  .weight .inp{font-family:var(--display);font-size:2rem;font-weight:800;padding:10px 64px 10px 16px}
  .weight span{position:absolute;right:18px;top:50%;transform:translateY(-50%);font-weight:700;color:var(--muted)}

  .seg{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .seg input{position:absolute;opacity:0;pointer-events:none}
  .seg label{
    display:block;padding:12px 14px;border-radius:14px;background:var(--indigo-2);cursor:pointer;
    border:2px solid transparent;transition:background .15s,border-color .15s;
  }
  .seg label b{display:block;font-size:1rem}
  .seg label small{color:#a9c0d6}
  .seg input:checked + label{background:#fff;color:var(--indigo);border-color:var(--aqua)}
  .seg input:checked + label small{color:var(--muted)}
  .seg input:focus-visible + label{box-shadow:0 0 0 4px rgba(111,211,203,.4)}

  .switch{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:18px;
    background:var(--indigo-2);border-radius:14px;padding:12px 14px}
  .switch b{display:block}
  .switch small{color:#a9c0d6}
  .switch input{position:absolute;opacity:0;pointer-events:none}
  .track{width:52px;height:30px;border-radius:99px;background:#456a8e;position:relative;cursor:pointer;flex:none;transition:background .2s}
  .track::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;transition:transform .2s}
  .switch input:checked + .track{background:var(--aqua)}
  .switch input:checked + .track::after{transform:translateX(22px)}
  .switch input:focus-visible + .track{box-shadow:0 0 0 4px rgba(111,211,203,.4)}

  .btn{
    margin-top:22px;width:100%;padding:15px;border:0;border-radius:16px;cursor:pointer;
    background:var(--tag);color:var(--indigo);font:inherit;font-weight:800;font-size:1.05rem;
    box-shadow:0 5px 0 var(--tag-dark);transition:transform .1s,box-shadow .1s;
  }
  .btn:hover{filter:brightness(1.03)}
  .btn:active{transform:translateY(4px);box-shadow:0 1px 0 var(--tag-dark)}
  .btn:focus-visible{outline:3px solid var(--aqua);outline-offset:3px}

  .error{background:#fff0ec;color:#a3301c;border-left:5px solid var(--coral);padding:11px 14px;border-radius:10px;margin-bottom:6px;font-weight:600}

  /* ---------- Tabel diskon ---------- */
  .tiers{margin-top:24px;border-top:1px solid #35587a;padding-top:16px}
  .tiers h3{margin:0 0 10px;font-size:.95rem;font-weight:700;color:#d6e4f0}
  .tier-table{width:100%;border-collapse:separate;border-spacing:6px;font-size:.88rem;text-align:center}
  .tier-table th{font-weight:600;color:#a9c0d6;padding:2px 4px}
  .tier-table th.rowh{text-align:left}
  .tier-table td{background:var(--indigo-2);border-radius:10px;padding:9px 4px;transition:background .2s,color .2s}
  .tier-table td small{display:block;color:#a9c0d6;font-size:.72rem;margin-top:2px}
  .tier-table td.on{background:var(--aqua);color:var(--indigo);font-weight:800}
  .tier-table td.on small{color:var(--indigo)}

  /* ---------- Tiket / nota ---------- */
  .ticket-area h2{font-family:var(--display);font-size:1.25rem;margin:0 0 12px}
  .ticket{
    position:relative;background:var(--tag);border-radius:22px 22px 14px 14px;color:var(--indigo);
    padding:26px 24px 22px;box-shadow:0 14px 30px rgba(20,48,77,.18);
    animation:turun .35s ease-out;
  }
  @keyframes turun{from{transform:translateY(-10px) rotate(-.6deg);opacity:.2}to{transform:none;opacity:1}}
  .ticket::before{ /* lubang gantungan */
    content:"";position:absolute;top:12px;left:50%;width:18px;height:18px;margin-left:-9px;border-radius:50%;
    background:var(--foam);box-shadow:inset 0 2px 3px rgba(20,48,77,.25);
  }
  .ticket .head{text-align:center;margin-top:14px}
  .ticket .head small{font-weight:600;color:#7a5a00}
  .ticket .head .no{font-family:var(--display);font-weight:800;font-size:1.9rem;line-height:1.1}
  .ticket .who{margin:14px 0 4px;text-align:center;font-weight:700;font-size:1.1rem}
  .ticket .meta{text-align:center;color:#7a5a00;font-size:.85rem}
  .perf{border:0;border-top:3px dotted rgba(20,48,77,.45);margin:16px -24px;position:relative}
  .perf::before,.perf::after{content:"";position:absolute;top:-12px;width:21px;height:21px;border-radius:50%;background:var(--foam)}
  .perf::before{left:-10px}.perf::after{right:-10px}
  .line{display:flex;justify-content:space-between;gap:10px;padding:5px 0;font-size:.97rem}
  .line span:first-child{color:#5d4600}
  .line b.neg{color:#a3301c}
  .ship{display:inline-block;padding:2px 12px;border-radius:99px;font-weight:800;font-size:.85rem}
  .ship.ya{background:var(--mint);color:#fff}
  .ship.tidak{background:rgba(20,48,77,.12);color:var(--indigo)}
  .grand{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
  .grand span{font-weight:700}
  .grand strong{font-family:var(--display);font-weight:800;font-size:2.1rem;letter-spacing:-.02em}
  .rule{margin-top:10px;font-size:.82rem;color:#7a5a00;text-align:center}

  .empty{background:#fff;border:2px dashed var(--line);border-radius:22px;padding:34px 22px;text-align:center;color:var(--muted)}
  .empty svg{width:64px;height:64px;margin-bottom:8px}
  .empty b{display:block;color:var(--indigo);font-family:var(--display);font-size:1.15rem;margin-bottom:4px}

  /* ---------- Riwayat ---------- */
  .history{margin-top:30px;background:var(--cotton);border-radius:26px;padding:22px 22px 12px;box-shadow:0 6px 20px rgba(20,48,77,.07)}
  .history h2{font-family:var(--display);font-size:1.25rem;margin:0 0 10px}
  .scroll{overflow-x:auto}
  table.h{width:100%;border-collapse:collapse;font-size:.92rem;min-width:640px}
  table.h th{text-align:left;color:var(--muted);font-weight:600;padding:9px 8px;border-bottom:2px solid var(--line)}
  table.h td{padding:11px 8px;border-bottom:1px solid var(--line)}
  table.h tr:last-child td{border-bottom:0}
  .pill{display:inline-block;padding:2px 10px;border-radius:99px;font-size:.78rem;font-weight:700}
  .pill.m{background:#d6f2ec;color:#14654d}
  .pill.n{background:#e7edf3;color:#42586d}
  .pill.e{background:#ffe9b3;color:#7a5a00}
  .pill.r{background:#e1efff;color:#24518a}
  td.num,th.num{text-align:right}

  footer{text-align:center;color:var(--muted);font-size:.82rem;margin-top:26px}

  @media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<div class="wrap">

<header>
  <div class="logo" aria-hidden="true">
    <svg viewBox="0 0 32 32" fill="none"><path d="M5 7l6-3a5 5 0 0010 0l6 3-3 6-3-1v15H11V12l-3 1-3-6z" fill="#6fd3cb"/></svg>
  </div>
  <div>
    <h1>Smarteco-Laundry Salatiga</h1>
<title>Smarteco-Laundry Salatiga</title>
    <p>Kasir cuci pakaian: total, diskon, dan gratis ongkir terhitung otomatis.</p>
  </div>
</header>

<div class="grid">

  <!-- ===== FORM ===== -->
  <section class="panel">
    <h2>Pesanan baru</h2>
    <p class="sub">Isi data cucian, nota langsung dihitung.</p>
    {% if error %}<div class="error" role="alert">{{ error }}</div>{% endif %}

    <form method="post" id="form">
      <label class="f" for="nama">Nama pelanggan</label>
      <input class="inp" type="text" id="nama" name="nama_pelanggan" required
             value="{{ form.nama_pelanggan or '' }}" placeholder="Contoh: Budi Santoso" autocomplete="off">

      <label class="f" for="berat">Berat cucian</label>
      <div class="weight">
        <input class="inp" type="number" id="berat" name="berat_cucian_kg" step="0.1" min="0.1" required
               value="{{ form.berat_cucian_kg or '' }}" placeholder="0.0" inputmode="decimal">
        <span>kg</span>
      </div>

      <label class="f" id="lbl-layanan">Jenis layanan</label>
      <div class="seg" role="radiogroup" aria-labelledby="lbl-layanan">
        <div>
          <input type="radio" name="jenis_layanan" id="reg" value="Regular" {{ 'checked' if form.jenis_layanan != 'Express' }}>
          <label for="reg"><b>Regular</b><small>Rp 7.000 per kg</small></label>
        </div>
        <div>
          <input type="radio" name="jenis_layanan" id="exp" value="Express" {{ 'checked' if form.jenis_layanan == 'Express' }}>
          <label for="exp"><b>Express</b><small>Rp 12.000 per kg</small></label>
        </div>
      </div>

      <div class="switch">
        <div><b>Pelanggan member</b><small>Member dapat diskon lebih besar</small></div>
        <div>
          <input type="checkbox" id="member" name="is_member" {{ 'checked' if form.is_member }}>
          <label class="track" for="member" aria-label="Pelanggan member"></label>
        </div>
      </div>

      <button class="btn" type="submit">Hitung dan cetak nota</button>
    </form>

    <div class="tiers">
      <h3>Diskon yang berlaku (aktif menyala sesuai input)</h3>
      <table class="tier-table">
        <tr><th class="rowh">Berat</th><th>Non-Member</th><th>Member</th></tr>
        <tr><th class="rowh">&lt; 5 kg</th>
            <td data-b="0" data-m="0">0%</td><td data-b="0" data-m="1">0%</td></tr>
        <tr><th class="rowh">5 – &lt;10 kg</th>
            <td data-b="1" data-m="0">5%</td><td data-b="1" data-m="1">10%</td></tr>
        <tr><th class="rowh">≥ 10 kg</th>
            <td data-b="2" data-m="0">10%<small>+ gratis ongkir</small></td>
            <td data-b="2" data-m="1">20%<small>+ gratis ongkir</small></td></tr>
      </table>
    </div>
  </section>

  <!-- ===== NOTA ===== -->
  <section class="ticket-area">
    <h2>Nota cucian</h2>
    {% if hasil %}
    <article class="ticket" aria-live="polite">
      <div class="head">
        <small>Tiket cucian</small>
        <div class="no">No. {{ '%03d' % hasil.no }}</div>
      </div>
      <div class="who">{{ hasil.nama }}</div>
      <div class="meta">{{ hasil.waktu }} · {{ 'Member' if hasil.member else 'Non-Member' }} · {{ hasil.layanan }}</div>

      <hr class="perf">

      <div class="line"><span>{{ hasil.berat }} kg × {{ hasil.harga_per_kg|rupiah }}</span><b>{{ hasil.subtotal|rupiah }}</b></div>
      <div class="line"><span>Diskon {{ '%g' % hasil.persen_diskon }}%</span><b class="neg">− {{ hasil.potongan|rupiah }}</b></div>
      <div class="line"><span>Gratis ongkir</span>
        <span class="ship {{ 'ya' if hasil.gratis_ongkir else 'tidak' }}">{{ 'Ya' if hasil.gratis_ongkir else 'Tidak' }}</span></div>

      <hr class="perf">

      <div class="grand"><span>Total bayar</span><strong>{{ hasil.total|rupiah }}</strong></div>
      <div class="rule">Aturan: {{ hasil.aturan }}</div>
    </article>
    {% else %}
    <div class="empty">
      <svg viewBox="0 0 64 64" fill="none" aria-hidden="true">
        <rect x="14" y="10" width="36" height="46" rx="8" fill="#ffd25e"/>
        <circle cx="32" cy="18" r="4" fill="#eaf6f5"/>
        <path d="M22 32h20M22 40h14" stroke="#14304d" stroke-width="3" stroke-linecap="round"/>
      </svg>
      <b>Belum ada nota</b>
      Isi form di samping lalu tekan "Hitung dan cetak nota".
    </div>
    {% endif %}
  </section>
</div>

<!-- ===== RIWAYAT ===== -->
<section class="history">
  <h2>Riwayat transaksi ({{ riwayat|length }})</h2>
  {% if riwayat %}
  <div class="scroll">
  <table class="h">
    <tr><th>No</th><th>Waktu</th><th>Pelanggan</th><th>Berat</th><th>Status</th><th>Layanan</th>
        <th class="num">Diskon</th><th>Ongkir</th><th class="num">Total</th></tr>
    {% for t in riwayat|reverse %}
    <tr>
      <td>{{ '%03d' % t.no }}</td><td>{{ t.waktu }}</td><td>{{ t.nama }}</td><td>{{ t.berat }} kg</td>
      <td><span class="pill {{ 'm' if t.member else 'n' }}">{{ 'Member' if t.member else 'Non-Member' }}</span></td>
      <td><span class="pill {{ 'e' if t.layanan == 'Express' else 'r' }}">{{ t.layanan }}</span></td>
      <td class="num">{{ '%g' % t.persen_diskon }}%</td>
      <td>{{ 'Gratis' if t.gratis_ongkir else '-' }}</td>
      <td class="num"><b>{{ t.total|rupiah }}</b></td>
    </tr>
    {% endfor %}
  </table>
  </div>
  {% else %}
  <p style="color:var(--muted)">Transaksi yang sudah dicetak akan muncul di sini.</p>
  {% endif %}
</section>

<footer>UTS Pemrograman Dasar · Muh. Audia Febrianto (73010260081) · Kelas 1C · UIN Salatiga</footer>
</div>

<script>
  // Menyalakan sel diskon yang sesuai dengan berat dan status member saat diketik
  const berat = document.getElementById('berat');
  const member = document.getElementById('member');
  const cells = document.querySelectorAll('.tier-table td');

  function perbarui() {
    const kg = parseFloat((berat.value || '').replace(',', '.'));
    cells.forEach(c => c.classList.remove('on'));
    if (isNaN(kg) || kg <= 0) return;
    const band = kg >= 10 ? 2 : (kg >= 5 ? 1 : 0);
    const m = member.checked ? '1' : '0';
    const aktif = document.querySelector(`.tier-table td[data-b="${band}"][data-m="${m}"]`);
    if (aktif) aktif.classList.add('on');
  }
  berat.addEventListener('input', perbarui);
  member.addEventListener('change', perbarui);
  perbarui();
</script>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    hasil = None
    error = None
    form = {"nama_pelanggan": "", "berat_cucian_kg": "", "jenis_layanan": "Regular", "is_member": False}

    if request.method == "POST":
        form["nama_pelanggan"] = request.form.get("nama_pelanggan", "").strip()
        form["berat_cucian_kg"] = request.form.get("berat_cucian_kg", "").strip()
        form["jenis_layanan"] = request.form.get("jenis_layanan", "Regular")
        form["is_member"] = "is_member" in request.form

        try:
            berat = float(form["berat_cucian_kg"].replace(",", "."))
            if berat <= 0:
                raise ValueError
            if not form["nama_pelanggan"]:
                error = "Nama pelanggan wajib diisi."
            elif form["jenis_layanan"] not in HARGA:
                error = "Jenis layanan tidak valid."
            else:
                hasil = hitung_transaksi(
                    form["nama_pelanggan"], berat, form["is_member"], form["jenis_layanan"]
                )
                riwayat.append(hasil)
        except ValueError:
            error = "Berat cucian harus berupa angka lebih dari 0."

    return render_template_string(HTML, hasil=hasil, error=error, form=form, riwayat=riwayat)


if __name__ == "__main__":
    app.run()

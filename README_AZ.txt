MAH SYSTEMS — ilkin internet sifariş platforması

NƏ EDİR?
- Müştəri qeydiyyatsız / sifariş linki ilə müraciət göndərir.
- Admin panelində sifarişlər görünür.
- Statusu dəyişmək mümkündür.
- Müştərinin telefonuna WhatsApp söhbəti açan düymə var.
- Müştəri saytda pul ödəmir.

VACİB WHATSAPP QEYDİ
Bu versiya sifariş gələn kimi avtomatik WhatsApp mesajı göndərmir.
Admin panelində “WhatsApp aç” düyməsi ilə müştəriyə hazır mətnli söhbət açır.
Avtomatik bildiriş üçün sonradan rəsmi WhatsApp Business Platform / Cloud API,
Meta hesabı və təsdiqlənmiş nömrə qurulmalıdır.

WINDOWS-DA LOKAL SINAQ
1. Python 3.13 quraşdırılıbsa, qovluğu açın.
2. Ünvan sətrinə cmd yazıb Enter edin.
3. Bu əmrləri ardıcıl yazın:
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
4. Admin parolu üçün hash yaradın:
   py -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('BURAYA_GUCLU_PAROL_YAZ'))"
   Çıxan hash-i .env.example faylındakı ADMIN_PASSWORD_HASH dəyərinə yerləşdirmək lazımdır.
5. Bu ilk paketdə sadə lokal sınaq üçün app.py daxilində ADMIN_PASSWORD_HASH mühit dəyişəni tələb olunur.
   Windows CMD-də (hər dəfə serveri başladanda):
   set ADMIN_USERNAME=admin
   set ADMIN_PASSWORD_HASH=BURAYA_HASH
   set SECRET_KEY=uzun-tesadufi-gizli-acar
   py app.py
6. Brauzerdə http://127.0.0.1:5000 açın.
   Müştəri forması: /
   Admin: /admin/login

ONLAYN İSTİFADƏ
Bu lokal ünvan yalnız həmin kompüterdə açılır. Telefon və başqa cihazlardan ortaq istifadə üçün:
- tətbiq HTTPS ilə hostingə yerləşdirilməlidir;
- SQLite əvəzinə daimi PostgreSQL bazası qoşulmalıdır;
- SECRET_KEY və admin şifrəsi hostinqin gizli environment variables bölməsində saxlanmalıdır;
- real müştəri məlumatları ilə işləməzdən əvvəl backup, giriş qoruması və test edilməlidir.
Hosting hesabı və verilənlər bazası qurulmadan ictimai link hazır deyil.

TƏHLÜKƏSİZLİK
- .env və real parolları heç kimə göndərməyin.
- Bu demo ictimai istifadəyə hazır yekun məhsul deyil.
- Admin parolunu güclü edin; hostingdə HTTPS istifadə edin.

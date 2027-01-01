"""Texts of Pixel shift merge in every language of the Z8 menus.

MENU: the menu item and its help text.  SCREENS: the footer buttons "select all" and "merge" and the messages of the
dialogs.  Both are added strings.  LABELS: the short texts the merge screens put together with numbers and file names.

Each text uses only characters of the stock strings of its language, and the words of the stock menus (RAW recording:
Lossless compression).  languages.py checks the characters and the lengths.
"""
SCREEN_NAMES = ('all', 'merge', 'question', 'format', 'incomplete', 'failed')
LABEL_NAMES = ('scan', 'none', 'shots', 'duplicate', 'missing', 'merged', 'new')

MENU = {
    0: ('ピクセルシフト合成',
        '2枚のカードにある4/8/16/32コマの組\n'
        'を選び、カメラ内で合成します。RAW記録\n'
        'を「ロスレス圧縮」にしてFXで撮影した\n'
        '組だけを合成できます。元の画像は\n'
        '残ります。'),
    1: ('Pixel shift merge',
        'Select 4/8/16/32-shot groups on both\n'
        'cards and merge them in the camera.\n'
        'Only FX groups shot with RAW recording\n'
        'set to "Lossless compression" can be\n'
        'merged. Original files are kept.'),
    2: ('Pixelverlagerung vereinen',
        'Serien aus 4/8/16/32 Aufnahmen auf\n'
        'beiden Karten auswählen und in der\n'
        'Kamera zusammensetzen. Nur für FX und\n'
        'RAW-Aufzeichnung mit verlustfreier\n'
        'Komprimierung. Die Originale bleiben\n'
        'erhalten.'),
    3: ('Fusion du décalage pixels',
        'Choisissez des séries de 4/8/16/32\n'
        'vues sur les deux cartes et\n'
        "fusionnez-les dans l'appareil.\n"
        'Uniquement en FX et RAW avec\n'
        'compression sans perte. Les originaux\n'
        'sont conservés.'),
    4: ('Combinar desplazam. de píxel',
        'Elija series de 4/8/16/32 tomas en las\n'
        'dos tarjetas y combínelas en la\n'
        'cámara. Solo para FX y RAW con\n'
        'compresión sin pérdidas. Los\n'
        'originales se conservan.'),
    5: ('Unione decentramento pixel',
        'Scegliere serie di 4/8/16/32 scatti su\n'
        'entrambe le card e unirle nella\n'
        'fotocamera. Solo per FX e RAW con\n'
        'compressione senza perdita. Gli\n'
        'originali restano.'),
    6: ('Sammanfoga pixelförskjutning',
        'Välj serier med 4/8/16/32 bilder på\n'
        'båda korten och sammanfoga dem i\n'
        'kameran. Gäller bara FX och RAW med\n'
        'förlustfri komprimering. Originalen\n'
        'behålls.'),
    7: ('Pixelverschuiv. samenvoegen',
        'Kies series van 4/8/16/32 opnamen op\n'
        'beide kaarten en voeg ze samen in de\n'
        'camera. Alleen voor FX en RAW met\n'
        'compressie zonder verlies. De\n'
        'originelen blijven bewaard.'),
    8: ('像素变化合成',
        '选择两张卡的 4/8/16/32 张组，\n'
        '在照相机中合成。仅可合成以FX\n'
        '拍摄、RAW录制设为“无损压缩”\n'
        '的组。原有文件保留。'),
    9: ('像素位移合成',
        '選擇兩張卡的 4/8/16/32 張組，\n'
        '在相機中合成。僅可合成以FX\n'
        '拍攝、RAW 記錄設為「無損壓縮」\n'
        '的組。原有檔案保留。'),
    10: ('픽셀 시프트 합성',
        '두 카드의 4/8/16/32컷 그룹을\n'
        '선택해 카메라에서 합성합니다.\n'
        'FX와 무손실 압축 RAW로 촬영한\n'
        '그룹만 합성할 수 있습니다.\n'
        '원본 화상은 유지됩니다.'),
    11: ('Объединение сдвига пикселя',
        'Выберите серии из 4/8/16/32 снимков\n'
        'на обеих картах и объедините их в\n'
        'фотокамере. Только для FX и RAW со\n'
        'сжатием без потерь. Исходные файлы\n'
        'сохраняются.'),
    12: ('รวมภาพเลื่อนพิกเซล',
        'เลือกชุดภาพ 4/8/16/32 ภาพจากการ์ดทั้งสองใบ\n'
        'แล้วรวมภาพในกล้อง ใช้ได้เฉพาะ FX และ RAW\n'
        'ที่บีบอัดแบบไม่สูญเสียคุณภาพ ภาพต้นฉบับยังอยู่'),
    13: ('Gabung peralihan piksel',
        'Pilih seri 4/8/16/32 bidikan pada\n'
        'kedua kartu dan gabungkan di kamera.\n'
        'Hanya untuk FX dan RAW dengan\n'
        'kompresi utuh. File asli tetap ada.'),
    14: ('Fusão de deslocam. de pixel',
        'Escolha séries de 4/8/16/32 disparos\n'
        'nos dois cartões e combine-as na\n'
        'câmara. Apenas para FX e RAW com\n'
        'compressão sem perda. Os originais\n'
        'são mantidos.'),
    15: ('Łączenie przesun. piksela',
        'Wybierz serie 4/8/16/32 zdjęć na obu\n'
        'kartach i połącz je w aparacie. Tylko\n'
        'FX i RAW z kompresją bezstratną.\n'
        'Oryginały pozostają.'),
    16: ('Kuvapisteen siirtymän yhdistys',
        'Valitse 4/8/16/32 kuvan sarjoja\n'
        'kummaltakin kortilta ja yhdistä ne\n'
        'kamerassa. Vain FX-kuvat ja RAW, jossa\n'
        'on häviötön pakkaus. Alkuperäiset\n'
        'kuvat säilyvät.'),
    17: ('Sammensæt pixelskift',
        'Vælg serier med 4/8/16/32 billeder på\n'
        'begge kort, og sammensæt dem i\n'
        'kameraet. Kun til FX og RAW med\n'
        'komprimering uden tab. Originalerne\n'
        'bevares.'),
    18: ('Slå sammen pikselforskyvning',
        'Velg serier med 4/8/16/32 bilder på\n'
        'begge kortene og slå dem sammen i\n'
        'kameraet. Bare for FX og RAW med\n'
        'komprimering uten tap. Originalene\n'
        'beholdes.'),
    19: ('Sloučení posunu pixelů',
        'Vyberte série 4/8/16/32 snímků na obou\n'
        'kartách a slučte je ve fotoaparátu.\n'
        'Pouze pro FX a RAW s bezeztrátovou\n'
        'kompresí. Původní snímky zůstanou.'),
    20: ('Piksel kaydırma birleştirme',
        'Her iki karttaki 4/8/16/32 çekimlik\n'
        'serileri seçin ve fotoğraf makinesinde\n'
        'birleştirin. Yalnızca FX ve kayıpsız\n'
        'sıkıştırmalı RAW için. Asıl dosyalar\n'
        'korunur.'),
    21: ('Képponteltolás egyesítés',
        'Válasszon 4/8/16/32 képes sorozatokat\n'
        'a két kártyán, és egyesítse őket a\n'
        'fényképezőgépben. Csak FX és\n'
        'veszteségmentes RAW esetén. Az eredeti\n'
        'képek megmaradnak.'),
    22: ('Συγχών. μετατόπισης pixel',
        'Επιλέξτε σειρές 4/8/16/32 λήψεων και\n'
        'στις δύο κάρτες και συγχωνεύστε τις\n'
        'στη μηχανή. Μόνο για FX και RAW με\n'
        'συμπίεση χωρίς απώλειες. Τα αρχικά\n'
        'αρχεία διατηρούνται.'),
    23: ('Combinare comutare pixeli',
        'Selectaţi serii de 4/8/16/32\n'
        'fotografii de pe ambele carduri şi\n'
        'combinaţi-le în aparat. Numai pentru\n'
        'FX şi RAW cu compresie fără pierderi.\n'
        'Originalele se păstrează.'),
    24: ('Об’єднання зсуву пікселів',
        'Виберіть серії з 4/8/16/32 знімків на\n'
        'обох картах і об’єднайте їх у\n'
        'фотокамері. Лише для FX і RAW зі\n'
        'стисненням без втрат. Вихідні файли\n'
        'зберігаються.'),
    27: ('पिक्सेल शिफ़्ट संयोजन',
        'दोनों कार्ड पर 4/8/16/32 शॉट्स के समूह चुनें और\n'
        'उन्हें कैमरा में संयोजित करें। केवल FX और\n'
        'हानिरहित संपीड़न वाले RAW के लिए।\n'
        'मूल फ़ाइल बनी रहती हैं।'),
    32: ('Обедин. преместв. с пиксел',
        'Изберете серии от 4/8/16/32 снимки на\n'
        'двете карти и ги обединете във\n'
        'фотоапарата. Само за FX и RAW с\n'
        'компресиране без загуби. Оригиналите\n'
        'се запазват.'),
    33: ('Spajanje pomeranja piksela',
        'Izaberite serije od 4/8/16/32 snimka\n'
        'na obe kartice i spojite ih u\n'
        'fotoaparatu. Samo za FX i RAW sa\n'
        'kompresijom bez gubitka. Originali\n'
        'ostaju.'),
    34: ('دمج صور البكسل المتغير',
        'اختر مجموعات من 4/8/16/32 لقطة على البطاقتين وادمجها في\n'
        'الكاميرا. فقط للصور FX و RAW بضغط لا يمكن فقدانه.\n'
        'تبقى الصور الأصلية.'),
}

# (select all, merge, question, groups that cannot be merged: the format / missing pictures, failed)
SCREENS = {
    0: ('全て', '合成', '選択した組を合成しますか？',
        'FXのロスレス圧縮RAWで\n撮影した組だけを\n合成できます。', 'この組には画像の不足\nまたは重複があります。', '合成できませんでした。'),
    1: ('Select all', 'Merge', 'Merge the selected groups?',
        'Only FX groups shot in RAW\nwith lossless compression\ncan be merged.',
        'Pictures in this group are\nmissing or duplicated.', 'Merge failed.'),
    2: ('Alle', 'Vereinen', 'Ausgewählte Serien\nzusammensetzen?',
        'Nur FX-Serien in RAW mit\nverlustfreier Komprimierung\nsind möglich.',
        'In dieser Serie fehlen Bilder\noder sind doppelt.', 'Zusammensetzen\nfehlgeschlagen.'),
    3: ('Tout', 'Fusion', 'Fusionner les séries\nsélectionnées ?',
        'Seules les séries FX en RAW\navec compression sans perte\npeuvent être fusionnées.',
        'Des images de cette série\nsont absentes ou en double.', 'Échec de la fusion.'),
    4: ('Todas', 'Combinar', '¿Combinar las series\nseleccionadas?',
        'Solo se pueden combinar\nseries FX en RAW con\ncompresión sin pérdidas.',
        'Faltan imágenes en esta\nserie o están duplicadas.', 'Error al combinar.'),
    5: ('Tutte', 'Unisci', 'Unire le serie\nselezionate?',
        'Si possono unire solo serie\nFX in RAW con compressione\nsenza perdita.',
        'In questa serie mancano\nimmagini o sono doppie.', 'Unione non riuscita.'),
    6: ('Alla', 'Sammanfoga', 'Sammanfoga markerade\nserier?',
        'Bara FX-serier i RAW med\nförlustfri komprimering kan\nsammanfogas.',
        'Bilder i serien saknas\neller är dubbla.', 'Det gick inte att\nsammanfoga.'),
    7: ('Alle', 'Samenv.', 'Geselecteerde series\nsamenvoegen?',
        'Alleen FX-series in RAW met\ncompressie zonder verlies\nkunnen worden samengevoegd.',
        "In deze serie ontbreken\nfoto's of zijn ze dubbel.", 'Samenvoegen mislukt.'),
    8: ('全部', '合成', '是否合成所选组？',
        '仅可合成以FX和RAW无损\n压缩拍摄的组。', '此组的照片不全或重复。', '合成失败。'),
    9: ('全部', '合成', '合成所選的組？',
        '僅可合成以FX和RAW無損\n壓縮拍攝的組。', '此組的照片不全或重複。', '合成失敗。'),
    10: ('전체', '합성', '선택한 그룹을\n합성하시겠습니까?',
         'FX와 무손실 압축 RAW로\n촬영한 그룹만 합성할 수\n있습니다.', '이 그룹의 화상이 부족하거나\n중복되었습니다.', '합성할 수 없습니다.'),
    11: ('Все', 'Объед.', 'Объединить выбранные\nсерии?',
         'Можно объединять только\nсерии FX в RAW со сжатием\nбез потерь.',
         'В этой серии не хватает\nснимков или есть дубли.', 'Ошибка объединения.'),
    12: ('ทั้งหมด', 'รวม', 'รวมชุดภาพที่เลือกไว้?',
         'รวมได้เฉพาะชุดภาพ FX และ RAW\nที่บีบอัดแบบไม่สูญเสียคุณภาพ',
         'ชุดภาพนี้มีภาพไม่ครบหรือซ้ำ', 'ไม่สามารถรวมภาพได้'),
    13: ('Semua', 'Gabung', 'Gabungkan seri yang dipilih?',
         'Hanya seri FX dalam RAW\ndengan kompresi utuh yang\ndapat digabung.',
         'Gambar dalam seri ini kurang\natau ganda.', 'Penggabungan gagal.'),
    14: ('Todas', 'Combinar', 'Combinar as séries\nselecionadas?',
         'Só é possível combinar\nséries FX em RAW com\ncompressão sem perda.',
         'Faltam imagens nesta série\nou estão duplicadas.', 'Falha ao combinar.'),
    15: ('Wszystkie', 'Połącz', 'Połączyć wybrane serie?',
         'Można łączyć tylko serie FX\nw formacie RAW z kompresją\nbezstratną.',
         'W tej serii brakuje zdjęć\nlub są podwójne.', 'Nie można połączyć.'),
    16: ('Kaikki', 'Yhdistä', 'Yhdistetäänkö valitut\nsarjat?',
         'Vain FX-sarjat, joiden\nRAW-kuvissa on häviötön\npakkaus, voi yhdistää.',
         'Sarjasta puuttuu kuvia tai\nniitä on kahdesti.', 'Yhdistäminen epäonnistui.'),
    17: ('Alle', 'Sammensæt', 'Sammensæt de valgte serier?',
         'Kun FX-serier i RAW med\nkomprimering uden tab kan\nsammensættes.',
         'Billeder i serien mangler\neller er dobbelte.', 'Kan ikke sammensættes.'),
    18: ('Alle', 'Slå sammen', 'Slå sammen de valgte\nseriene?',
         'Bare FX-serier i RAW med\nkomprimering uten tap kan\nslås sammen.',
         'Bilder i serien mangler\neller er doble.', 'Kan ikke slå sammen.'),
    19: ('Všechny', 'Sloučit', 'Sloučit vybrané série?',
         'Sloučit lze pouze série FX\nve formátu RAW\ns bezeztrátovou kompresí.',
         'V této sérii snímky chybí\nnebo jsou dvakrát.', 'Sloučení se nezdařilo.'),
    20: ('Tümü', 'Birleştir', 'Seçilen seriler\nbirleştirilsin mi?',
         'Yalnızca kayıpsız sıkıştırmalı\nRAW ile çekilen FX serileri\nbirleştirilebilir.',
         'Bu seride resimler eksik\nveya çift.', 'Birleştirilemedi.'),
    21: ('Összes', 'Egyesítés', 'Egyesíti a kijelölt\nsorozatokat?',
         'Csak veszteségmentes RAW\nformátumú FX-sorozatok\negyesíthetők.',
         'A sorozatból képek hiányoznak\nvagy kétszer szerepelnek.', 'Az egyesítés sikertelen.'),
    22: ('Όλες', 'Συγχών.', 'Συγχώνευση των\nεπιλεγμένων σειρών;',
         'Μόνο σειρές FX σε RAW με\nσυμπίεση χωρίς απώλειες\nμπορούν να συγχωνευτούν.',
         'Λείπουν φωτογραφίες από τη\nσειρά ή είναι διπλές.', 'Αποτυχία συγχώνευσης.'),
    23: ('Toate', 'Combinare', 'Combinaţi seriile\nselectate?',
         'Se pot combina numai serii\nFX în RAW cu compresie fără\npierderi.',
         'Lipsesc imagini din această\nserie sau sunt duble.', 'Combinarea nu a reuşit.'),
    24: ('Усі', 'Об’єдн.', 'Об’єднати вибрані серії?',
         'Об’єднати можна лише серії\nFX у форматі RAW зі\nстисненням без втрат.',
         'У цій серії бракує знімків\nабо є дублі.', 'Не вдалося об’єднати.'),
    27: ('सभी', 'संयोजन', 'चयनित समूह संयोजित करें?',
         'केवल हानिरहित संपीड़न वाले RAW\nऔर FX के समूह संयोजित किए\nजा सकते हैं।',
         'इस समूह में चित्र कम या दोहरे हैं।', 'संयोजन नहीं किया जा सका।'),
    32: ('Всички', 'Обедин.', 'Да се обединят ли\nизбраните серии?',
         'Само серии FX в RAW с\nкомпресиране без загуби\nмогат да се обединят.',
         'В тази серия липсват снимки\nили има дублирани.', 'Неуспешно обединяване.'),
    33: ('Sve', 'Spoji', 'Spojiti izabrane serije?',
         'Mogu se spojiti samo FX\nserije u RAW formatu sa\nkompresijom bez gubitka.',
         'U ovoj seriji slike nedostaju\nili su duple.', 'Spajanje nije uspelo.'),
    34: ('الكل', 'دمج', 'هل تريد دمج المجموعات المحددة؟',
         'يمكن فقط دمج مجموعات FX بتنسيق RAW\nبضغط لا يمكن فقدانه.',
         'صور هذه المجموعة ناقصة أو مكررة.', 'فشل الدمج.'),
}

LABELS = {
    0: ('カード確認中', '合成できる組がありません', 'コマ ', '重複', '不足', '合成済', '未合成'),
    1: ('Reading cards', 'No pixel shift groups', ' shots ', 'duplicate', 'missing', 'merged', 'new'),
    2: ('Karten werden gelesen', 'Keine Serien gefunden', ' Bilder ', 'doppelt', 'unvollst.', 'fertig', 'neu'),
    3: ('Lecture des cartes', 'Aucune série trouvée', ' vues ', 'en double', 'incompl.', 'fusionnées', 'nouvelles'),
    4: ('Leyendo tarjetas', 'No hay series', ' tomas ', 'duplic.', 'incompl.', 'hechas', 'nuevas'),
    5: ('Lettura card', 'Nessuna serie trovata', ' scatti ', 'doppi', 'incompl.', 'uniti', 'nuovi'),
    6: ('Läser korten', 'Inga serier hittades', ' bilder ', 'dubblett', 'saknas', 'klara', 'nya'),
    7: ('Kaarten lezen', 'Geen series gevonden', " foto's ", 'dubbel', 'incompl.', 'klaar', 'nieuw'),
    8: ('正在读取存储卡', '没有可合成的组', '张 ', '重复', '不全', '已合成', '未合成'),
    9: ('正在讀取記憶卡', '沒有可合成的組', '張 ', '重複', '不全', '已合成', '未合成'),
    10: ('카드 확인 중', '합성할 그룹이 없습니다', '컷 ', '중복', '부족', '합성됨', '미합성'),
    11: ('Чтение карт', 'Серии не найдены', ' сним. ', 'дубль', 'неполн.', 'готово', 'новые'),
    12: ('กำลังอ่านการ์ด', 'ไม่พบชุดภาพ', ' ภาพ ', 'ซ้ำ', 'ไม่ครบ', 'รวมแล้ว', 'ใหม่'),
    13: ('Membaca kartu', 'Tidak ada seri', ' foto ', 'ganda', 'kurang', 'selesai', 'baru'),
    14: ('A ler os cartões', 'Nenhuma série', ' fotos ', 'duplic.', 'incompl.', 'prontas', 'novas'),
    15: ('Odczyt kart', 'Brak serii', ' zdjęć ', 'kopia', 'brak', 'gotowe', 'nowe'),
    16: ('Luetaan kortteja', 'Ei sarjoja', ' kuvaa ', 'kahdesti', 'puuttuu', 'valmis', 'uutta'),
    17: ('Læser kort', 'Ingen serier fundet', ' billeder ', 'dublet', 'mangler', 'færdige', 'nye'),
    18: ('Leser kort', 'Fant ingen serier', ' bilder ', 'dublett', 'mangler', 'ferdige', 'nye'),
    19: ('Čtení karet', 'Žádné série', ' sním. ', 'duplic.', 'chybí', 'hotovo', 'nové'),
    20: ('Kartlar okunuyor', 'Seri bulunamadı', ' çekim ', 'çift', 'eksik', 'tamam', 'yeni'),
    21: ('Kártyák olvasása', 'Nincs sorozat', ' kép ', 'dupla', 'hiányos', 'kész', 'új'),
    22: ('Ανάγνωση καρτών', 'Δεν βρέθηκαν σειρές', ' λήψ. ', 'διπλές', 'ελλιπείς', 'έτοιμες', 'νέες'),
    23: ('Se citesc cardurile', 'Nicio serie găsită', ' foto ', 'dublu', 'lipsă', 'gata', 'noi'),
    24: ('Читання карт', 'Серій не знайдено', ' знім. ', 'дубль', 'неповні', 'готово', 'нові'),
    27: ('कार्ड पढ़ रहा है', 'कोई समूह नहीं मिला', ' शॉट्स ', 'दोहरा', 'अधूरा', 'पूर्ण', 'नए'),
    32: ('Четене на картите', 'Няма намерени серии', ' сним. ', 'дубл.', 'липсва', 'готово', 'нови'),
    33: ('Čitanje kartica', 'Nema serija', ' snim. ', 'duplo', 'fali', 'gotovo', 'novi'),
    34: ('قراءة البطاقات', 'لا توجد مجموعات', ' صور ', 'مكررة', 'ناقصة', 'مدمجة', 'جديدة'),
}
